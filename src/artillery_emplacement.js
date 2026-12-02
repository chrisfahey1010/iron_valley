// 10.5 cm leFH emplacement loading + in-engine destroyed state + visual firing.
// Shells are purely cosmetic (visual: true) — they fly, puff on terrain hits,
// and are never aimed/damage anything. They fire every 7.5 s (8 rpm) at 500 m/s.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { ASSETS, measureRootBbox } from './scale.js';

export const ARTILLERY_TUNING = {
  fireInterval: 7.5,     // s between shots (8 rounds per minute)
  shellSpeed: 500,       // m/s — real-world shell speed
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
  constructor(scene, def, instance, onFire) {
    this.def = def;
    this.group = instance;
    this.gun = instance.getObjectByName('Artillery_GunPivot');
    this.muzzleNode = instance.getObjectByName('Artillery_Muzzle');
    this.onFire = onFire;

    // Per-instance material clones (the source GLB is shared across instances).
    this._clonedMats = new Map();
    instance.traverse(o => {
      if (!o.isMesh || !o.material) return;
      o.material = Array.isArray(o.material) ? o.material.map(m => m.clone()) : o.material.clone();
      const mats = Array.isArray(o.material) ? o.material : [o.material];
      for (const m of mats) if (m.color && !this._clonedMats.has(m)) this._clonedMats.set(m, m.color.clone());
    });

    if (this.gun) this.gun.userData._basePos = this.gun.position.clone();

    // Muzzle flash: hot core + halo parented to the muzzle, hidden until fire.
    this.flash = new THREE.Group();
    const core = new THREE.Mesh(
      new THREE.SphereGeometry(0.4, 8, 6),
      new THREE.MeshBasicMaterial({ color: 0xfff2b0, transparent: true, opacity: 0.95, depthWrite: false })
    );
    const halo = new THREE.Mesh(
      new THREE.SphereGeometry(0.85, 8, 6),
      new THREE.MeshBasicMaterial({ color: 0xffa640, transparent: true, opacity: 0.45, depthWrite: false })
    );
    this.flash.add(core);
    this.flash.add(halo);
    this.flash.visible = false;
    this.flashCore = core; this.flashHalo = halo;
    if (this.muzzleNode) this.muzzleNode.add(this.flash);
    else if (this.gun) this.gun.add(this.flash);
    else this.group.add(this.flash);
    this.flashSize = 0.55 / Math.max(this.group.scale.x || 1, 1e-6);

    this.worldScale = this.group.scale.x;
    this.hits = 0;
    this.armed = true;
    this.destroyed = false;

    // First shot is staggered by def.firstDelay (seconds), then fires every fireInterval.
    this._firstDelay = Number(def?.firstDelay) > 0 ? Number(def.firstDelay) : 0;
    this.nextShotIn = this._firstDelay;
    this.flashTime = 0;
    this.flashTimeMax = 0.12;
    this.recoilTime = 0;
    this.recoilTimeMax = 0.22;

    // Keeping the same collider is intentional: a dead emplacement still blocks tanks.
    this.maxHeight = ARTILLERY_TUNING.maxHeight * this.worldScale;
  }

  reset() {
    this.hits = 0;
    this.armed = true;
    this.nextShotIn = this._firstDelay;
    this.flashTime = 0;
    this.recoilTime = 0;
    if (this.flash) this.flash.visible = false;
    if (this.destroyed) {
      this.destroyed = false;
      for (const [m, base] of this._clonedMats) if (base && m.color) m.color.copy(base);
    }
    this.group.rotation.z = 0;
    if (this.gun) {
      this.gun.rotation.set(0, 0, 0);
      if (this.gun.userData._basePos) this.gun.position.copy(this.gun.userData._basePos);
    }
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
    this.nextShotIn = Infinity;
    if (this.flash) this.flash.visible = false;
    this.flashTime = 0;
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
    if (this.muzzleNode) return this.muzzleNode.getWorldPosition(out);
    return this.gun ? this.gun.getWorldPosition(out) : out.copy(this.group.position);
  }

  barrelWorldDir(out) {
    out = out || new THREE.Vector3();
    // The muzzle node's cylinder axis (local +Y) is the barrel — a rotation about X
    // tilts a cylinder mesh axis (not +Z) into the firing direction.
    out.set(0, 1, 0);
    const node = this.muzzleNode || this.gun;
    if (!node) return out.normalize();
    out.applyQuaternion(node.getWorldQuaternion(new THREE.Quaternion()));
    return out.normalize();
  }

  // Fire one shell: flash + recoil + callback (shell spawn + SFX).
  _fire() {
    if (!this.armed) return;
    const muzzle = this.muzzleWorldPos(new THREE.Vector3());
    const dir = this.barrelWorldDir(new THREE.Vector3());
    if (this.flash) { this.flash.visible = true; this.flash.scale.setScalar(this.flashSize); this.flashCore.material.opacity = 0.95; this.flashHalo.material.opacity = 0.45; }
    this.flashTime = this.flashTimeMax;
    this.recoilTime = this.recoilTimeMax;
    if (this.onFire) { try { this.onFire(this, muzzle, dir); } catch (e) { console.warn('[artillery] onFire failed', e); } }
  }

  update(dt) {
    if (this.flash && this.flash.visible) {
      this.flashTime -= dt;
      const t = Math.max(0, this.flashTime / this.flashTimeMax);
      this.flash.scale.setScalar(this.flashSize * (0.7 + t * 0.6));
      this.flashCore.material.opacity = 0.95 * t;
      this.flashHalo.material.opacity = 0.45 * t;
      if (this.flashTime <= 0) this.flash.visible = false;
    }
    if (this.recoilTime > 0 && this.gun) {
      this.recoilTime -= dt;
      const t = Math.max(0, this.recoilTime / this.recoilTimeMax);
      const base = this.gun.userData._basePos;
      const back = Math.sin((1 - t) * Math.PI) * 0.35; // local units, model scale
      if (base) this.gun.position.z = base.z - back;
      else this.gun.position.z = -back;
      if (this.recoilTime <= 0 && base) this.gun.position.copy(base);
    }
    if (!this.armed || this.destroyed) return;
    this.nextShotIn -= dt;
    if (this.nextShotIn <= 0) {
      this._fire();
      this.nextShotIn = ARTILLERY_TUNING.fireInterval;
    }
  }
}
