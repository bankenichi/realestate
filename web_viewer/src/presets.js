// Camera preset definitions, per-option placeholder anchors, and shared tween helpers.
//
// CONTRACT (Phase 5): a real GLB may contain empty nodes named
//   PRESET_<Aerial|PoolRanchos|DogPark|Gym|Coworking|HeroInterior|ParkingFlow>
// Their world position becomes the camera position; an optional child empty
// PRESET_<id>_TARGET becomes the look-at target. Anchors found in a loaded GLB
// take precedence over the placeholder coordinates in PRESET_COORDS below.
import * as THREE from 'three';

/** The 7 mandated camera presets (specs/comparison_shot_list.md). */
export const PRESET_DEFS = [
  { id: 'AerialMasterplan', label: 'Aerial Masterplan' },
  { id: 'PoolRanchos', label: 'Pool & Ranchos' },
  { id: 'DogPark', label: 'Dog Park' },
  { id: 'Gym', label: 'Gym' },
  { id: 'Coworking', label: 'Coworking' },
  { id: 'HeroInterior', label: 'Hero Unit Interior' },
  { id: 'ParkingFlow', label: 'Parking Flow' },
];

/**
 * Placeholder camera anchors per option: { position:[x,y,z], target:[x,y,z] }.
 * Shared amenity shots use identical camera logic relative to each option's locked
 * amenity zone (pairing rule; SA-09 resolution 27-Dec);
 * Option B's aerial steps the camera back along the same axis to capture the
 * longer row field (documented deviation per shot-list pairing rule 4).
 */
export const PRESET_COORDS = {
  // Same viewer-space [x, y, z] tuples as the GLB PRESET_* anchors
  // (blender/work/export_viewport_glb.py -> _ANCH_VIEWER); keep both in sync.
  A: {
    AerialMasterplan: { position: [84, 122, 98], target: [76, 2, -38] },
    PoolRanchos: { position: [88, 9.5, 12], target: [109.5, 1, -14] },
    DogPark: { position: [-9, 6.5, -56], target: [15.5, 1, -46] },
    Gym: { position: [150, 14, -48], target: [133, 1.5, -30] },
    Coworking: { position: [116, 14, -58], target: [133, 1.5, -42] },
    HeroInterior: { position: [53.6, 13.8, -15.6], target: [56.0, 13.0, -12.0] },
    ParkingFlow: { position: [100, 4.8, -53.5], target: [40, 2.3, -54.2] },
  },
  B: {
    // R54: anchors follow the 28-Dec re-lay + rear-strip amenity relayout
    // (rear strip = scene z -10..0, bands x 1..191, hero unit x 117.6..126.8 / z -20..-34.4)
    AerialMasterplan: { position: [98, 145, 112], target: [98, 15, -42] },
    PoolRanchos: { position: [72, 10, 22], target: [49, 1, -4.5] },
    DogPark: { position: [94, 6.5, 15], target: [84, 1, -0.4] },
    Gym: { position: [104, 13, -24], target: [97, 1, -5] },
    Coworking: { position: [110, 13, -24], target: [109, 1, -5] },
    HeroInterior: { position: [119.2, 1.71, -33.5], target: [121.2, 1.35, -31.6] },
    // Attached-garage flow variant: garage row along lane2, facing the hero garage door.
    ParkingFlow: { position: [110, 2.0, -13.5], target: [122, 1.4, -20] },
  },
};

/** First-person spawn points per option (x, z, optional yaw rad; 0 = north).
 *  R51 ruling: A starts just inside D1 on the penthouse corridor; B starts right
 *  OUTSIDE the garage sectional (street face, local x 3.80 = door centre, y -1.2,
 *  facing south at the door - user: "right outside the garage door"). GLB
 *  FPSpawn anchors ignored. */
export const FP_SPAWN = {
  // A: penthouse corridor just inside D1 (corridor x 49.0..57.4), facing west (-x).
  A: { x: 56.5, z: -16.85, yaw: Math.PI / 2 },
  B: { x: 121.375, z: -18.8, yaw: 0 },
};

/** R51: hero A penthouse deck (BLK1 SW top-floor cell). Walk clamp returns this
 *  height inside the cell when the camera arrives there via a preset (y > 6), and
 *  enterFP spawns inside the cell instead of the ground FPSpawn when the user taps
 *  Walk from the HeroInterior preset (user: "transported to ground, no way back").
 *  R52: cell covers the terrace too (local y -3.40..-0.20 = scene z -8.6..-11.8,
 *  slab x 44.3..57.5) - the old z1 -11.8 dropped walkers off the terrace edge
 *  (user: "missing wall collision, you can fall out of the unit"). */
export const HERO_A_CELL = { x0: 44.3, x1: 57.6, z0: -20.8, z1: -8.5, y: 12.06 };

/** Cubic ease-in-out, used by camera and lighting tweens. */
export function easeInOutCubic(t) {
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}

/**
 * Minimal rAF tween. Call .cancel() to abort (e.g. when the user grabs the camera).
 * @param {{duration:number, onUpdate:(k:number)=>void, onComplete?:()=>void}} spec
 */
export function createTween({ duration, onUpdate, onComplete }) {
  const t0 = performance.now();
  let raf = 0;
  let cancelled = false;
  const step = (now) => {
    if (cancelled) return;
    const k = Math.min(1, (now - t0) / duration);
    onUpdate(easeInOutCubic(k));
    if (k < 1) raf = requestAnimationFrame(step);
    else onComplete?.();
  };
  raf = requestAnimationFrame(step);
  return { cancel() { cancelled = true; cancelAnimationFrame(raf); } };
}

/**
 * Resolve a preset for an option, preferring GLB PRESET_* anchors when present.
 * @param {'A'|'B'} optionKey
 * @param {string} presetId
 * @param {Object} [glbAnchors] map of presetId -> {position:Vector3, target:Vector3}
 * @returns {{position:THREE.Vector3, target:THREE.Vector3, source:'glb'|'placeholder'}}
 */
export function resolvePreset(optionKey, presetId, glbAnchors = {}) {
  const anchor = glbAnchors[presetId];
  const fallback = PRESET_COORDS[optionKey][presetId];
  return {
    position: anchor ? anchor.position.clone() : new THREE.Vector3().fromArray(fallback.position),
    target: anchor ? anchor.target.clone() : new THREE.Vector3().fromArray(fallback.target),
    source: anchor ? 'glb' : 'placeholder',
  };
}
