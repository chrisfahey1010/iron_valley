// Headless cathedral collision tests (pure math, node)
import * as THREE from 'three';
import { cathedralColliders, terrainHeight, pushOutOfBox } from './src/world.js';
import { predictPath } from './src/shells.js';

let failures = 0;
function check(label, cond) {
  console.log((cond ? 'PASS' : 'FAIL') + '  ' + label);
  if (!cond) failures++;
}

const cathedral = {
  x: 0, z: 0, rot: 0,
  halfW: 12.1, halfD: 6.2, h: 9.3,
  towers: [
    { lx: 9.575, lz: 3.55, r: 2.9, h: 17.4 },
    { lx: 9.575, lz: -3.55, r: 2.9, h: 17.4 },
  ],
};
cathedralColliders.length = 0;
cathedralColliders.push(cathedral);

// shell toward nave from 60m out -> cathedral (rock) hit
const cMuzzle = new THREE.Vector3(-60, terrainHeight(-60, 0) + 2, 0);
const cDir = new THREE.Vector3(1, 0.02, 0).normalize();
const cHit = predictPath({ muzzle: cMuzzle, dir: cDir, tanks: [] });
check('shell hits cathedral nave box -> rock', cHit && cHit.hitObstacle === 'rock');

// shell toward tower column from the side (above nave height) -> must hit tower
const towerMuzzle = new THREE.Vector3(-30, terrainHeight(-30, 3.55) + 12, 3.55);
const towerDir = new THREE.Vector3(1, 0, 0).normalize();
const towerHit = predictPath({ muzzle: towerMuzzle, dir: towerDir, tanks: [] });
check('shell hits tower column -> rock', towerHit && towerHit.hitObstacle === 'rock');

// spire region above tower (h > tower h) passes through (visual only)
const sMuzzle = new THREE.Vector3(-30, terrainHeight(-30, 3.55) + 20, 3.55);
const sDir = new THREE.Vector3(1, 0, 0).normalize();
const sHit = predictPath({ muzzle: sMuzzle, dir: sDir, tanks: [] });
check('shell aimed above tower columns passes (no spurious cathedral hit)', !sHit || !(sHit.hitObstacle === 'rock' && sHit.point.y > terrainHeight(sHit.point.x, sHit.point.z) + 18));

// tank push-out from nave box
const cPos = new THREE.Vector3(0, 0, 0);
pushOutOfBox(cPos, 2.5, cathedral);
check('tank pushed out of cathedral nave box', Math.hypot(cPos.x, cPos.z) > 0.1);

cathedralColliders.length = 0;

console.log(failures === 0 ? '\nALL CATHEDRAL TESTS PASSED' : `\n${failures} FAILURES`);
process.exit(failures === 0 ? 0 : 1);
