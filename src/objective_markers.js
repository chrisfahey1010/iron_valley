// Objective markers — floating chevrons over the current objective targets.
// Plain DOM overlay (always above the canvas): a bouncing chevron over each
// remaining target; when the target is behind the camera or off-screen it
// clamps to the screen edge with the arrow rotated toward the target.
import * as THREE from 'three';

const LIFT = 14;           // m above the anchor point
const EDGE_MARGIN = 56;    // px from screen edge for the clamped arrow

export class ObjectiveMarkers {
  constructor(container) {
    this.container = container;
    this.free = new Set();  // recycled (hidden) marker elements
    this._v = new THREE.Vector3();
    this._world = new THREE.Vector3();
    this._camDir = new THREE.Vector3();
    this._toTarget = new THREE.Vector3();
  }

  _makeEl() {
    const el = document.createElement('div');
    el.className = 'obj-marker';
    el.innerHTML = '<div class="obj-chev"></div>';
    this.container.appendChild(el);
    return el;
  }

  _checkout() {
    const el = this.free.values().next().value;
    this.free.delete(el);
    if (el) {
      el.style.display = 'block';
      return el;
    }
    return this._makeEl();
  }

  update(tracker, flagpoles, artillery, camera, time) {
    // Gather remaining targets of the ACTIVE objective only.
    const targets = [];
    if (tracker && !tracker.done) {
      const obj = tracker.currentObjective();
      if (obj) {
        if (obj.kind === 'flagpole') {
          const fp = flagpoles.find(f => f.def && f.def.id === obj.targetId);
          if (fp && fp.state !== 'done') targets.push(fp.group);
        } else if (obj.kind === 'artillery') {
          for (const id of obj.targetIds) {
            const a = artillery.find(x => x.def && x.def.id === id);
            if (a && !a.destroyed) targets.push(a.group);
          }
        }
      }
    }

    camera.updateMatrixWorld();
    camera.getWorldDirection(this._camDir);
    const w = window.innerWidth, h = window.innerHeight;
    const now = time ?? performance.now() / 1000;
    const used = new Set();

    for (const group of targets) {
      const el = this._checkout();
      used.add(el);

      group.updateWorldMatrix(true, false);
      this._world.setFromMatrixPosition(group.matrixWorld);
      this._world.y += LIFT;

      this._toTarget.copy(this._world).sub(camera.position);
      const behind = this._camDir.dot(this._toTarget) <= 0;

      this._v.copy(this._world).project(camera);
      let x = (this._v.x * 0.5 + 0.5) * w;
      let y = (-this._v.y * 0.5 + 0.5) * h;

      const inView = !behind && x >= 0 && x <= w && y >= 0 && y <= h;
      const chev = el.querySelector('.obj-chev');

      if (inView) {
        el.classList.remove('edge');
        const bob = Math.sin(now * 3.2) * 6;
        el.style.transform = `translate(-50%, -50%) translate(${x}px, ${y + bob}px)`;
        chev.style.transform = 'rotate(0deg)';
        chev.style.animation = 'objChevBounce 1.1s ease-in-out infinite';
      } else {
        el.classList.add('edge');
        // For off-screen/behind-camera targets, direction comes from the
        // target's azimuthal/elevation angle relative to the camera.
        const horDist = Math.hypot(this._toTarget.x, this._toTarget.z);
        const camYaw = Math.atan2(this._camDir.x, this._camDir.z);
        const toYaw = Math.atan2(this._toTarget.x, this._toTarget.z);
        let relYaw = Math.atan2(Math.sin(toYaw - camYaw), Math.cos(toYaw - camYaw));
        const relPitch = Math.atan2(this._toTarget.y, Math.max(1e-3, horDist));
        let dx, dy;
        if (behind) {
          dx = Math.sin(relYaw);
          dy = -Math.sin(relPitch) * 0.5;
        } else {
          dx = x - w / 2; dy = y - h / 2;
        }
        if (dx === 0 && dy === 0) { dx = 0; dy = -1; }
        const ang = Math.atan2(dy, dx);
        const hw = w / 2 - EDGE_MARGIN, hh = h / 2 - EDGE_MARGIN;
        const c = Math.cos(ang), s = Math.sin(ang);
        const scale = Math.min(hw / Math.max(Math.abs(c), 1e-4), hh / Math.max(Math.abs(s), 1e-4));
        const ex = w / 2 + c * scale, ey = h / 2 + s * scale;
        el.style.transform = `translate(-50%, -50%) translate(${ex}px, ${ey}px)`;
        // chevron default tip points down (90deg); rotate so tip faces the target
        chev.style.transform = `rotate(${(ang * 180 / Math.PI - 90).toFixed(1)}deg)`;
        chev.style.animation = 'none';
      }
    }

    // Release unused markers (hide + return to pool)
    for (const child of [...this.container.children]) {
      if (!used.has(child) && !this.free.has(child)) {
        child.style.display = 'none';
        child.style.transform = '';
        this.free.add(child);
      }
    }
  }

  hideAll() {
    for (const child of [...this.container.children]) {
      if (this.free.has(child)) continue;
      child.style.display = 'none';
      child.style.transform = '';
      this.free.add(child);
    }
  }
}
