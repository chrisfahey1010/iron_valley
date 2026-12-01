// 10.5 cm leFH emplacement loading + in-engine destroyed state.
// No forward firing logic yet (deliberately): reuses the placement/collision/impact
// hooks and just darkens/slumps the same GLB when damaged.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { ASSETS, measureRootBbox } from './scale.js';

export const ARTILLERY_TUNING = {
  hitsToDestroy: 2,
  splashRadius: 4.0,
  maxHeight: 4.0,
  halfWidth: 1.65,
  halfLength: 2.60,
  offsetZ: -0.99,
};

const loader = new GLTFLoader();

export async function loadArtilleryEmplacementModel() {
  const asset = ASSETS.artillery_emplacement;
  const gltf = await new Promise((res, rej) => loader.load(asset.url, res, undefined, rej));
  const source = new THREE.Group();
  source.add(gltf.scene);
  source.updateWorldMatrix(true, true);
  const bb = measureRootBbox(source);
  const size = bb.getSize(new THREE.Vector3());
  const s = asset.lengthM / Math.max(size.x, size.z);
  source.scale.setScalar(s);
  source.updateMatrixWorld(true);
  return source;
}

export class ArtilleryEmplacement {
  constructor(scene, def, instance) {
    this.def = def;
    this.group = instance;
    this.gun = instance.getObjectByName('Artillery_GunPivot');

    // Per-instance material clones (the source GLB is shared across instances).
    this._clonedMats = new Map();
    instance.traverse(o => {
      if (!o.isMesh || !o.material) return;
      o.material = Array.isArray(o.material) ? o.material.map(m => m.clone()) : o.material.clone();
      const mats = Array.isArray(o.material) ? o.material : [o.material];
      for (const m of mats) if (m.color && !this._clonedMats.has(m)) this._clonedMats.set(m, m.color.clone());
    });

    this.worldScale = this.group.scale.x;
    this.hits = 0;
    this.armed = true;
    this.destroyed = false;

    // Keeping the same collider is intentional: a dead emplacement still blocks tanks.
    this.maxHeight = ARTILLERY_TUNING.maxHeight * this.worldScale;
  }

  reset() {
    this.hits = 0;
    this.armed = true;
    if (this.destroyed) {
      this.destroyed = false;
      for (const [m, base] of this._clonedMats) if (base && m.color) m.color.copy(base);
    }
    this.group.rotation.z = 0;
    if (this.gun) this.gun.rotation.set(0, 0, 0);
  }

  hit() {
    if (!this.armed) return false;
    this.hits += 1;
    if (this.hits >= ARTILLERY_TUNING.hitsToDestroy) this.destroy();
    return true;
  }

  destroy() {
    if (this.destroyed) return false;
    this.destroyed = true;
    this.armed = false;
    const dark = node => {
      node.traverse(o => {
        if (!o.isMesh || !o.material) return;
        const mats = Array.isArray(o.material) ? o.material : [o.material];
        for (const m of mats) if (m.color) m.color.set(0x1c1c1c);
      });
    };
    dark(this.group);
    // Same GLB, slumped/darkened in-engine: topple the gun cradle and lean the whole rig.
    if (this.gun) this.gun.rotation.x = 0.58;
    this.group.rotation.z = -0.07;
    return true;
  }

  muzzleWorldPos(out = new THREE.Vector3()) {
    // No firing logic wired yet; keep a stable anchor for future reuse.
    return this.gun ? this.gun.getWorldPosition(out) : out.copy(this.group.position);
  }
}
