// 1930s-40s European farm tractor: loading + in-engine destroyed state.
// Static decorative prop — destroyed by tank munitions like an artillery piece,
// but without firing logic. The killable body renders as the same GLB in-engine
// (darkened + slumped, no second mesh). The radial movement collider is kept
// after destruction — the wreck still blocks tanks.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { ASSETS, measureRootBbox } from './scale.js';

// Splash-kill radius (m) mirroring the artillery splash rule.
export const TRACTOR_TUNING = {
  splashRadius: 2.6,
  maxHeight: 2.3,   // shells above this fly over the low cab
};

const loader = new GLTFLoader();

export async function loadTractorModel() {
  const asset = ASSETS.tractor;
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

export class Tractor {
  constructor(scene, def, instance) {
    this.def = def;
    this.group = instance;
    const editorMeta = ASSETS.tractor?.editor || {};
    const scale = instance.scale.x;
    this.worldScale = scale;
    this.radius = (editorMeta.footprintR ?? 2.0) * scale;
    this.maxHeight = TRACTOR_TUNING.maxHeight * scale;
    this.base = instance.position.y;
    this.x = instance.position.x;
    this.z = instance.position.z;

    // Per-instance material clones (the source GLB is shared across instances).
    this._clonedMats = new Map();
    instance.traverse(o => {
      if (!o.isMesh || !o.material) return;
      o.material = Array.isArray(o.material) ? o.material.map(m => m.clone()) : o.material.clone();
      const mats = Array.isArray(o.material) ? o.material : [o.material];
      for (const m of mats) if (m.color && !this._clonedMats.has(m)) this._clonedMats.set(m, m.color.clone());
    });

    this.armed = true;
    this.destroyed = false;
  }

  reset() {
    this.armed = true;
    if (this.destroyed) {
      this.destroyed = false;
      for (const [m, base] of this._clonedMats) if (base && m.color) m.color.copy(base);
    }
    this.group.rotation.z = 0;
    this.group.rotation.x = 0;
  }

  destroy() {
    if (this.destroyed) return false;
    this.destroyed = true;
    this.armed = false;
    // Same GLB — darkened and slumped in-engine.
    this.group.traverse(o => {
      if (!o.isMesh || !o.material) return;
      const mats = Array.isArray(o.material) ? o.material : [o.material];
      for (const m of mats) if (m.color) m.color.set(0x1e1e1e);
    });
    this.group.rotation.z = 0.16;
    this.group.rotation.x = -0.05;
    return true;
  }
}
