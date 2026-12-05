// Render level.json objects (trees, farmhouses, ...) into the scene and
// register colliders in world.js's collider arrays.
import * as THREE from 'three';
import { ASSETS } from './scale.js';
import { terrainHeight, treeColliders, farmhouseColliders, cathedralColliders, objectColliders, artilleryColliders, rebuildTreeGrid } from './world.js';
import { loadTreeModel } from './tree.js';
import { loadFarmhouseModel } from './farmhouse.js';
import { loadMgEmplacementModel } from './mg_emplacement.js';
import { loadArtilleryEmplacementModel, ARTILLERY_TUNING } from './artillery_emplacement.js';
import { loadFlagpoleModel } from './flagpole.js';
import { loadCathedralModel } from './cathedral.js';
import { loadTractorModel } from './tractor.js';

export const occluderMeshes = []; // solid world occluders (farmhouses), for camera/barrel raycasts

const loaders = {
  tree: loadTreeModel,
  farmhouse: loadFarmhouseModel,
  mg_emplacement: loadMgEmplacementModel,
  artillery_emplacement: loadArtilleryEmplacementModel,
  flagpole: loadFlagpoleModel,
  cathedral: loadCathedralModel,
  tractor: loadTractorModel,
};

function rootedBase(x, z, baseRadius) {
  let h = terrainHeight(x, z);
  for (const dx of [-baseRadius, baseRadius]) for (const dz of [-baseRadius, baseRadius]) {
    h = Math.max(h, terrainHeight(x + dx, z + dz));
  }
  return h;
}

export async function loadObjectSources(level) {
  const sources = {};
  const needed = new Set(level.objects.map(o => o.type));
  for (const type of needed) {
    const loader = loaders[type];
    if (!loader) { console.warn('[objects] no loader for type', type); continue; }
    try { sources[type] = await loader(); }
    catch (err) { console.error('[objects] failed to load', type, err); }
  }
  return sources;
}

export function placeObjects(scene, level, sources) {
  treeColliders.length = 0;
  farmhouseColliders.length = 0;
  cathedralColliders.length = 0;
  objectColliders.length = 0;
  artilleryColliders.length = 0;
  const placed = [];
  const instances = [];
  for (const o of level.objects) {
    const source = sources[o.type];
    const meta = ASSETS[o.type];
    if (!source || !meta) { console.warn('[objects] skipping unknown object', o.id, o.type); continue; }
    const inst = source.clone(true);
    const editorMeta = meta.editor || {};
    const r = editorMeta.footprintR ?? 1;
    const scale = o.scale ?? 1;
    inst.scale.multiplyScalar(scale);
    inst.rotation.y = o.rotation || 0;
    const baseRadius = Math.max(1, r * scale);
    const base = rootedBase(o.x, o.z, baseRadius);
    inst.position.set(o.x, base - (o.type === 'tree' ? 0.35 : 0.15), o.z);
    inst.traverse(n => { if (n.isMesh) { n.castShadow = true; n.receiveShadow = true; } });
    scene.add(inst);
    if (o.type === 'farmhouse' || o.type === 'cathedral') occluderMeshes.push(inst);
    placed.push(o);
    instances.push({ def: o, instance: inst });
    if (editorMeta.collidable !== false) {
      if (o.type === 'tree') {
        // trunk-only circle; canopy is passable
        treeColliders.push({ x: o.x, z: o.z, r: 0.65 * scale, base: base });
      } else if (o.type === 'farmhouse') {
        // oriented box (local X = model length axis), slightly trimmed to its edges
        farmhouseColliders.push({ x: o.x, z: o.z, rot: o.rotation || 0, halfW: 6.7 * scale, halfD: 3.7 * scale });
      } else if (o.type === 'cathedral') {
        // nave footprint box + twin tower cylinders (local X = model length axis)
        cathedralColliders.push({
          x: o.x, z: o.z, rot: o.rotation || 0,
          halfW: 12.1 * scale, halfD: 6.2 * scale, h: 9.3 * scale,
          towers: [
            { lx: 9.575 * scale, lz: 3.55 * scale, r: 2.9 * scale, h: 17.4 * scale },
            { lx: 9.575 * scale, lz: -3.55 * scale, r: 2.9 * scale, h: 17.4 * scale },
          ],
        });
      } else if (o.type === 'artillery_emplacement') {
        // oriented box for the trail/gun footprint; length is trimmed/offset so the
        // centre of the box sits near the model's centre of mass, not the origin.
        artilleryColliders.push({
          id: o.id,
          x: o.x, z: o.z, rot: o.rotation || 0,
          halfW: ARTILLERY_TUNING.halfWidth * scale,
          halfD: ARTILLERY_TUNING.halfLength * scale,
          offsetZ: ARTILLERY_TUNING.offsetZ * scale,
          base: inst.position.y,
          maxHeight: ARTILLERY_TUNING.maxHeight * scale,
        });
      } else {
        // MG emplacements keep movement collision but are skipped by shells in
        // shells.js (they have their own turret/sandbag hit logic there).
        const entry = { x: o.x, z: o.z, r: r * scale };
        if (o.type === 'mg_emplacement') entry.kind = 'mg';
        else if (o.type === 'tractor') entry.kind = 'tractor';
        objectColliders.push(entry);
      }
    }
  }
  rebuildTreeGrid();
  console.log(`placed ${placed.length} objects from level`);
  return instances;
}
