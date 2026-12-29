// Interior legibility treatment for the hero units (R55, user: "walls blend into
// each other, corners invisible, hallway almost invisible on B's second floor").
// The sun never reaches interiors in the viewer, so rooms render ambient-only:
// every off-white albedo converges to one mud tone. Two fixes, both viewer-side
// (no GLB rebuild): per-room warm practicals (point lights, no shadows) placed
// from the room rects, and a deeper interior tone on partition walls so wall-to-
// wall corners read by albedo as well as by light falloff.
import * as THREE from 'three';

/** Hero-unit local plan coords [bx, by] + local height -> scene.
 *  B: (117.575+bx, bz, -20-by); A: (44.8+bx, 12.06+bz, -12-by). */
const HERO_ORIGINS = { A: [44.8, 12.06, -12.0], B: [117.575, 0.0, -20.0] };

// Practical lights per option: [bx, by, localY]. Closets/baths share a light with
// their neighbour room; corridors always get one (they are the complaint).
const LIGHTS = {
  // B ground: garage, stair band, great room, entry+bath+laundry strip
  B: [
    [3.93, 4.75, 2.45], [0.80, 11.80, 2.45], [3.45, 11.80, 2.45], [6.62, 12.00, 2.45],
    // B upper: hall EW, hall stem, master+wic+mbath, bed3+closet+office, bed2 strip
    [4.48, 9.15, 5.50], [4.35, 4.25, 5.50], [3.50, 12.00, 5.50], [1.95, 4.50, 5.50], [6.32, 4.00, 5.50],
  ],
  // A penthouse: corridor (the spine), living, kitchen+laundry, bed2, bed3+bath2,
  // master, wic+mbath
  A: [
    [4.20, 4.95, 2.45], [2.05, 2.10, 2.45], [6.50, 2.10, 2.45], [1.63, 7.15, 2.45],
    [5.60, 7.15, 2.45], [10.35, 2.80, 2.45], [10.30, 7.15, 2.45],
  ],
};

const TINT = 0xCDBBA6;          // partition walls: deeper warm grey-beige
const BULB = 0xFFE2BC;          // warm practical
const INTENSITY = 6.0;
const DISTANCE = 9.0;
const DECAY = 1.7;

let tintMat = null;
function partitionMaterial() {
  if (!tintMat) {
    tintMat = new THREE.MeshStandardMaterial({ color: TINT, roughness: 0.9, metalness: 0.0 });
  }
  return tintMat;
}

/**
 * Attach hero interiors to a loaded option root: practicals + partition tint.
 * Idempotent per root (marks userData.interiorDone).
 * @param {'A'|'B'} key @param {THREE.Object3D} root
 */
export function applyInteriorTreatment(key, root) {
  if (!root || root.userData.interiorDone) return;
  root.userData.interiorDone = true;
  const [ox, oy, oz] = HERO_ORIGINS[key];
  for (const [bx, by, ly] of LIGHTS[key]) {
    const p = new THREE.PointLight(BULB, INTENSITY, DISTANCE, DECAY);
    p.position.set(ox + bx, oy + ly, oz - by);
    p.name = `INT_LIGHT_${key}_${bx}_${by}`;
    root.add(p);
  }
  root.traverse((o) => {
    if (o.type !== 'Mesh') return;
    if (/PARTITION/.test(o.name) && o.material && o.material.name !== 'interior-partition') {
      o.material = partitionMaterial();
    }
  });
}
