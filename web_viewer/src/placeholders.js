// Placeholder scenes for Option A (apartments) and Option B (townhomes), built in code.
// Real GLBs (Phase 5) replace these drop-in; the node-naming contract below is what the
// app's layer toggles, dollhouse cutaway and preset wiring key off of:
//
//   Roots:            OPT_A / OPT_B (group nodes in the scene graph)
//   Hero interiors:   HERO_A / HERO_B (groups; children may be collections/empties in a GLB)
//   Dollhouse-hide:   any node whose name contains ROOF / CEILING / SLAB_TOP
//   Layer tokens:     LAND_*  (landscape)   FURN_*  (furniture/staging)   LABEL_* (annotations)
//   Preset anchors:   PRESET_<Aerial|PoolRanchos|DogPark|Gym|Coworking|HeroInterior|ParkingFlow>
//
// Geometry is merged per material (BufferGeometryUtils) to keep draw calls well under 150.
import * as THREE from 'three';
import { mergeGeometries, mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { getTextures } from './textures.js';

/** Material library — procedural textures + PBR roughness per palette. userData.tile = metres per UV tile. */
export function makeMaterials() {
  const T = getTextures();
  const std = (color, roughness, metalness = 0, extra = {}, tile = 3) => {
    const m = new THREE.MeshStandardMaterial({ color, roughness, metalness, ...extra });
    m.userData.tile = tile;
    return m;
  };
  const mapped = (mapKey, tile, color, roughness, metalness = 0, extra = {}) =>
    std(color, roughness, metalness, { map: T[mapKey], ...extra }, tile);
  const waterNormalScale = new THREE.Vector2(0.6, 0.6);
  return {
    stucco: mapped('stucco', 2.6, '#F6F1E8', 0.92),
    concreteLight: mapped('concrete', 3.0, '#F3EFE6', 0.84),
    concreteBoard: mapped('concreteBoard', 2.8, '#FFFFFF', 0.86),
    teak: mapped('teakGrain', 1.2, '#FFFFFF', 0.6),
    ipe: mapped('ipeGrain', 1.2, '#FFFFFF', 0.6),
    glass: std('#D6E8E2', 0.05, 0.12, { transparent: true, opacity: 0.28, depthWrite: false }),
    water: std('#66CFC4', 0.06, 0.08, {
      transparent: true, opacity: 0.64, depthWrite: false, normalMap: T.waterNormal, normalScale: waterNormalScale,
    }, 5),
    poolFloor: mapped('poolTile', 3.0, '#FFFFFF', 0.45),
    terrazzo: mapped('terrazzo', 2.2, '#FFFFFF', 0.55),
    pavers: mapped('pavers', 2.2, '#FFFFFF', 0.86),
    asphalt: mapped('asphalt', 5.0, '#FFFFFF', 0.95),
    grass: mapped('grass', 5.0, '#FFFFFF', 0.95),
    soil: std('#6B5440', 1.0),
    foliageDeep: mapped('foliage', 2.0, '#CCD9BF', 0.85),
    foliageMid: mapped('foliage', 2.0, '#EFF4DF', 0.85),
    foliageLight: mapped('foliage', 2.0, '#F8F9DF', 0.85),
    bark: std('#6B4F3A', 0.95),
    sage: std('#93A877', 0.75),
    metalBronze: std('#3E3226', 0.35, 1.0),
    metalBlack: std('#26241F', 0.5, 0.1),
    oak: mapped('oak', 1.6, '#FFFFFF', 0.45),
    oakGrain: mapped('oakGrain', 1.2, '#FFFFFF', 0.5),
    quartz: std('#EDEAE3', 0.2),
    upholstery: std('#E2DACC', 0.95),
    cushion: std('#EFE6D6', 0.95),
    white: std('#F5F2EA', 0.6),
    carLight: std('#D8D4CA', 0.32, 0.45),
    carMid: std('#7E8A94', 0.32, 0.45),
    carDark: std('#2E3844', 0.32, 0.45),
    carGlass: std('#1C2A33', 0.08, 0.6),
    tire: std('#1B1B1C', 0.9),
    flower: std('#D5487F', 0.8),
    flowerLight: std('#F1E3D3', 0.85),
    umbrella: std('#EADFCB', 0.9),
    lamp: std('#FFE2B4', 0.5, 0.0, { emissive: new THREE.Color('#FFB45E'), emissiveIntensity: 2.2 }),
    // Pavilion interiors (gym + coworking), 28-Dec.
    rubber: std('#474D50', 0.95),
    steel: std('#5E686E', 0.42, 0.35),
    chrome: std('#D9DEE1', 0.16, 1.0),
    mirror: std('#D7E5E3', 0.06, 0.35),
    accentTeal: std('#147D6F', 0.55),
    accentAmber: std('#D9903F', 0.55),
    screen: std('#6FA6C4', 0.25, 0.05, { emissive: new THREE.Color('#3C7BA3'), emissiveIntensity: 0.75 }),
    rug: std('#B3A28B', 0.98),
  };
}

/** Box geometry translated (and optionally rotated) into place. */
function box(w, h, d, x, y, z, ry = 0) {
  const g = new THREE.BoxGeometry(w, h, d);
  if (ry) g.rotateY(ry);
  g.translate(x, y, z);
  return g;
}

/** Overwrite UVs with world-space planar projection in tile units (seamless, scale-correct). */
function worldUV(geo, tile) {
  const pos = geo.attributes.position, nrm = geo.attributes.normal;
  if (!pos || !nrm) return geo;
  const uv = new Float32Array(pos.count * 2);
  const inv = 1 / (tile || 3);
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    const ax = Math.abs(nrm.getX(i)), ay = Math.abs(nrm.getY(i)), az = Math.abs(nrm.getZ(i));
    if (ay >= ax && ay >= az) { uv[i * 2] = x * inv; uv[i * 2 + 1] = z * inv; }
    else if (ax >= az) { uv[i * 2] = z * inv; uv[i * 2 + 1] = y * inv; }
    else { uv[i * 2] = x * inv; uv[i * 2 + 1] = y * inv; }
  }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  return geo;
}

/** Merge geometries into one named mesh (single material → low draw calls). */
function merged(name, material, geos, { cast = true, receive = true } = {}) {
  const tile = material.userData.tile || 3;
  const norm = geos.map((g) => {
    worldUV(g, tile);
    const ng = g.index ? g.toNonIndexed() : g;
    for (const k of Object.keys(ng.attributes)) {
      if (k !== 'position' && k !== 'normal' && k !== 'uv') ng.deleteAttribute(k);
    }
    return ng;
  });
  const out = mergeGeometries(norm, false);
  norm.forEach((g) => g.dispose());
  geos.forEach((g) => g.dispose());
  const mesh = new THREE.Mesh(out, material);
  mesh.name = name;
  mesh.castShadow = cast;
  mesh.receiveShadow = receive;
  if (material.transparent) mesh.castShadow = false;
  return mesh;
}

/** Cylinder geometry translated/rotated (axis: 'x' | 'y' | 'z') — furniture building block. */
function cyl(r0, r1, h, x, y, z, seg = 12, axis = 'y') {
  const g = new THREE.CylinderGeometry(r0, r1, h, seg);
  if (axis === 'x') g.rotateZ(Math.PI / 2);
  else if (axis === 'z') g.rotateX(Math.PI / 2);
  g.translate(x, y, z);
  return g;
}

/** Potted plant (upright leaf blades) pushed into a bucket map { KEY: [geos] }. */
function potPlant(put, x, y, z, potR, potH, leafR, leafN, potKey = 'WHITE') {
  put(potKey, cyl(potR * 0.82, potR, potH, x, y + potH / 2, z, 12));
  const top = y + potH;
  for (let k = 0; k < leafN; k++) {
    const a = (k / leafN) * Math.PI * 2 + 0.4;
    const hh = leafR * (1.8 + (k % 3) * 0.55);
    const g = new THREE.SphereGeometry(leafR, 7, 5);
    g.scale(0.42, hh / leafR, 0.42);
    g.translate(x + Math.cos(a) * leafR * 0.55, top + hh * 0.75, z + Math.sin(a) * leafR * 0.55);
    put('PLANT', g);
  }
}

/** Egg-crate 2-tier hex-dumbbell pair (heads along x/u) pushed into buckets. */
function dumbbellPair(put, U, V, u, v, yShelf, r) {
  for (const dv of [-0.078, 0.078]) {
    const y = yShelf + r;
    put('CHROME', cyl(0.015, 0.015, 0.25, U(u), y, V(v + dv), 8, 'x'));
    for (const s of [-1, 1]) {
      const h = new THREE.CylinderGeometry(r, r, 0.075, 6);
      h.rotateZ(Math.PI / 2);
      h.translate(U(u + s * 0.118), y, V(v + dv));
      put('DARK', h);
    }
  }
}

/** Task chair; axis 'v' → backrest along z (bs = ±1), axis 'u' → along x. */
function taskChair(put, U, V, u, v, axis, bs, mat) {
  const x = U(u), z = V(v), bx = axis === 'u';
  for (let k = 0; k < 5; k++) {
    const a = (k / 5) * Math.PI * 2 + 0.3;
    const g = box(0.30, 0.035, 0.05, 0, 0, 0, a);
    g.translate(x + Math.cos(a) * 0.15, 0.205, z + Math.sin(a) * 0.15);
    put('DARK', g);
  }
  put('CHROME', cyl(0.026, 0.032, 0.36, x, 0.40, z, 10));
  put(mat, box(0.46, 0.075, 0.46, x - (bx ? bs * 0.02 : 0), 0.625, z - (bx ? 0 : bs * 0.02)));
  put('DARK', box(0.48, 0.03, 0.48, x - (bx ? bs * 0.02 : 0), 0.575, z - (bx ? 0 : bs * 0.02)));
  put('DARK', box(bx ? 0.045 : 0.06, 0.36, bx ? 0.06 : 0.045, x + (bx ? bs * 0.235 : 0), 0.77, z + (bx ? 0 : bs * 0.235)));
  put(mat, box(bx ? 0.055 : 0.44, 0.40, bx ? 0.44 : 0.055, x + (bx ? bs * 0.255 : 0), 0.90, z + (bx ? 0 : bs * 0.255)));
  put('DARK', box(bx ? 0.02 : 0.46, 0.42, bx ? 0.46 : 0.02, x + (bx ? bs * 0.295 : 0), 0.90, z + (bx ? 0 : bs * 0.295)));
}

/** Open laptop; face = +1 → sitter on the -v side (screen at the +v edge). */
function laptop(put, U, V, u, v, face, yTop) {
  put('CHROME', box(0.32, 0.014, 0.22, U(u), yTop + 0.007, V(v)));
  put('DARK', box(0.28, 0.004, 0.12, U(u), yTop + 0.016, V(v - face * 0.035)));
  put('DARK', box(0.32, 0.215, 0.012, U(u), yTop + 0.115, V(v + face * 0.105)));
  put('SCREEN', box(0.295, 0.18, 0.005, U(u), yTop + 0.118, V(v + face * 0.097)));
}

/** Desktop monitor; face = +1 → display faces the -v side. */
function monitor(put, U, V, u, v, face, yTop) {
  put('DARK', box(0.22, 0.012, 0.16, U(u), yTop + 0.006, V(v)));
  put('DARK', box(0.05, 0.26, 0.03, U(u), yTop + 0.14, V(v + face * 0.04)));
  put('DARK', box(0.58, 0.35, 0.028, U(u), yTop + 0.30, V(v + face * 0.05)));
  put('SCREEN', box(0.545, 0.315, 0.006, U(u), yTop + 0.30, V(v + face * 0.05 - face * 0.018)));
}

/* ── Gym interior (shared A/B, parametric on the pavilion rect) ──
   u = 0..IW along +x from the closed (mirror) wall, v = 0..ID along +z from the
   south wall. Rubber floor, oak lifting platform + power rack with a loaded
   barbell, teak slat feature wall, mirror wall, 3 treadmills facing the glass,
   2-tier hex dumbbell rack, kettlebells / medicine balls / rolled mats, towel
   bench, functional trainer, planters, linear LED ceiling bars.
   Emits 2 floor meshes + 10 FURN_GYM_* meshes (merged per material). */
function furnishGym(m, g, pf, rect) {
  const [qx0, qz0, qx1, qz1] = rect;
  const xIn0 = qx0 + 0.30, xIn1 = qx1 - 0.14, zIn0 = qz0 + 0.30, zIn1 = qz1 - 0.30;
  const IW = xIn1 - xIn0, ID = zIn1 - zIn0;
  const U = (u) => xIn0 + u, V = (v) => zIn0 + v;
  const yF = 0.168;
  const B = {};
  const put = (k, ...gs) => { (B[k] ||= []).push(...gs); };

  // Rubber floor inlay.
  put('FLOOR_RUBBER', box(IW, yF - 0.15, ID, U(IW / 2), (yF + 0.15) / 2, V(ID / 2)));

  // Oak lifting platform with a teak border, NW zone in front of the slat wall.
  const pU0 = 0.62, pU1 = 3.12, pV1 = ID - 0.42, pV0 = pV1 - 2.10, pY = 0.215;
  put('FLOOR_OAK', box(pU1 - pU0, pY - yF, pV1 - pV0, U((pU0 + pU1) / 2), (pY + yF) / 2, V((pV0 + pV1) / 2)));
  for (const s of [-1, 1]) {
    put('SLATS', box(0.09, 0.008, pV1 - pV0, U(pU0 + 0.045), pY + 0.004, V((pV0 + pV1) / 2)));
    put('SLATS', box(0.09, 0.008, pV1 - pV0, U(pU1 - 0.045), pY + 0.004, V((pV0 + pV1) / 2)));
    put('SLATS', box(pU1 - pU0 - 0.18, 0.008, 0.09, U((pU0 + pU1) / 2), pY + 0.004, V(s < 0 ? pV0 + 0.045 : pV1 - 0.045)));
  }

  // Power rack (dark steel) centred on the platform.
  const uc = (pU0 + pU1) / 2, vc = pV0 + 1.02;
  const uL = uc - 0.58, uR = uc + 0.58, vB = vc - 0.60, vF = vc + 0.60;
  const rTop = pY + 2.28;
  for (const u of [uL, uR]) for (const v of [vB, vF]) put('STEEL', box(0.075, 2.28, 0.075, U(u), pY + 1.14, V(v)));
  for (const u of [uL, uR]) put('STEEL', box(0.09, 0.075, 1.90, U(u), pY + 0.0375, V(vc)), box(0.06, 0.06, 1.36, U(u), pY + 2.18, V(vc)));
  for (const v of [vB, vF]) put('STEEL', box(1.235, 0.075, 0.075, U(uc), rTop - 0.0375, V(v)));
  put('CHROME', cyl(0.019, 0.019, 1.16, U(uc), rTop - 0.15, V(vc + 0.34), 10, 'x'));      // pull-up bar
  put('CHROME', cyl(0.019, 0.019, 1.16, U(uc), 2.32, V(vB + 0.02), 10, 'x'));             // rear grip bar
  const vBar = vc - 0.28, yBar = 1.31;
  for (const u of [uL + 0.06, uR - 0.06]) put('DARK', box(0.075, 0.10, 0.12, U(u), yBar - 0.075, V(vBar)));
  // Loaded barbell: chrome bar + sleeves, 2 teal + 1 amber bumper plate per side.
  put('CHROME', cyl(0.014, 0.014, 2.20, U(uc), yBar, V(vBar), 8, 'x'));
  for (const s of [-1, 1]) {
    put('CHROME', cyl(0.026, 0.026, 0.42, U(uc + s * 0.90), yBar, V(vBar), 10, 'x'));
    put('TEAL', cyl(0.22, 0.22, 0.056, U(uc + s * 0.745), yBar, V(vBar), 20, 'x'));
    put('TEAL', cyl(0.22, 0.22, 0.056, U(uc + s * 0.805), yBar, V(vBar), 20, 'x'));
    put('AMBER', cyl(0.22, 0.22, 0.056, U(uc + s * 0.865), yBar, V(vBar), 20, 'x'));
  }
  // Stored plate stack on the platform's NE corner.
  put('TEAL', cyl(0.20, 0.20, 0.05, U(uc + 0.88), pY + 0.025, V(pV1 - 0.36), 20, 'y'));
  put('AMBER', cyl(0.20, 0.20, 0.05, U(uc + 0.88), pY + 0.08, V(pV1 - 0.36), 20, 'y'));
  put('TEAL', cyl(0.20, 0.20, 0.05, U(uc + 0.88), pY + 0.135, V(pV1 - 0.36), 20, 'y'));

  // Teak slat feature wall on the north wall behind the platform.
  for (let u = 0.30; u <= pU1 + 0.40; u += 0.105) put('SLATS', box(0.05, 3.10, 0.035, U(u), yF + 1.55, V(ID - 0.035)));

  // Mirror wall on the closed side (3 panels + teak rails).
  const mY0 = 0.32, mY1 = 2.98, mV0 = 0.30, mV1 = ID - 0.30, nP = 3, gap = 0.022;
  const span = (mV1 - mV0 - gap * (nP - 1)) / nP;
  for (let i = 0; i < nP; i++) {
    const v0 = mV0 + i * (span + gap);
    put('MIRROR', box(0.024, mY1 - mY0, span, U(0.016), (mY0 + mY1) / 2, V(v0 + span / 2)));
  }
  put('SLATS', box(0.035, mY0 - yF, mV1 - mV0, U(0.02), (yF + mY0) / 2, V((mV0 + mV1) / 2)));
  put('SLATS', box(0.035, 0.07, mV1 - mV0, U(0.02), mY1 + 0.035, V((mV0 + mV1) / 2)));

  // Three treadmills on the glass (east) side, consoles toward the glass.
  const uE = IW - 0.22;
  for (let i = 0; i < 3; i++) {
    const vt = ID / 2 + (i - 1) * 0.95;
    for (const s of [-1, 1]) {
      put('STEEL', box(2.0, 0.13, 0.10, U(uE - 1.0), 0.405, V(vt + s * 0.35)));
      put('STEEL', box(0.07, 1.02, 0.07, U(uE - 0.22), 0.97, V(vt + s * 0.36)));
      put('CHROME', cyl(0.022, 0.022, 0.72, U(uE - 0.52), 1.42, V(vt + s * 0.37), 8, 'x'));
    }
    put('DARK', box(1.56, 0.02, 0.56, U(uE - 1.05), 0.482, V(vt)));                       // running belt
    put('STEEL', box(0.42, 0.11, 0.80, U(uE - 1.80), 0.405, V(vt)));                       // rear end cap
    put('STEEL', box(0.34, 0.22, 0.80, U(uE - 0.17), 0.44, V(vt)));                        // motor hood
    put('STEEL', box(0.16, 0.18, 0.72, U(uE - 1.25), 0.255, V(vt)), box(0.16, 0.18, 0.72, U(uE - 0.45), 0.255, V(vt)));
    put('STEEL', box(0.05, 0.36, 0.72, U(uE - 0.19), 1.60, V(vt)));                        // console shell
    put('SCREEN', box(0.012, 0.27, 0.58, U(uE - 0.222), 1.60, V(vt)));                     // console display
  }

  // Two-tier hex dumbbell rack along the south wall (west end).
  const rU0 = 1.05, rU1 = 3.25, rV0 = 0.06, rD = 0.54;
  for (const u of [rU0, rU1 - 0.05]) put('STEEL', box(0.05, 0.88, rD, U(u + 0.025), yF + 0.44, V(rV0 + rD / 2)));
  put('STEEL', box(rU1 - rU0 - 0.10, 0.045, 0.46, U((rU0 + rU1) / 2), 0.5225, V(rV0 + 0.30)));   // lower shelf top 0.545
  put('STEEL', box(rU1 - rU0 - 0.10, 0.045, 0.40, U((rU0 + rU1) / 2), 0.8625, V(rV0 + 0.31)));   // upper shelf top 0.885
  const upR = [0.075, 0.085, 0.095, 0.105, 0.115], loR = [0.10, 0.115, 0.125, 0.14, 0.15];
  for (let i = 0; i < 5; i++) {
    const du = 1.32 + i * 0.39;
    dumbbellPair(put, U, V, du, rV0 + 0.36, 0.885, upR[i]);
    dumbbellPair(put, U, V, du, rV0 + 0.36, 0.545, loR[i]);
  }

  // Rolled yoga mats in a caddy, kettlebells, medicine balls along the south wall.
  put('STEEL', box(0.50, 0.04, 0.34, U(3.68), yF + 0.02, V(0.42)));
  put('STEEL', box(0.04, 0.34, 0.34, U(3.45), yF + 0.17, V(0.42)), box(0.04, 0.34, 0.34, U(3.91), yF + 0.17, V(0.42)));
  put('TEAL', cyl(0.07, 0.07, 0.66, U(3.57), yF + 0.37, V(0.42), 12));
  put('AMBER', cyl(0.07, 0.07, 0.66, U(3.69), yF + 0.37, V(0.42), 12));
  put('WHITE', cyl(0.07, 0.07, 0.60, U(3.81), yF + 0.34, V(0.42), 12));
  [[3.98, 'TEAL', 0.135], [4.33, 'AMBER', 0.15], [4.68, 'STEEL', 0.16], [5.03, 'TEAL', 0.175]].forEach(([u, k, rb]) => {
    const h = rb * 1.3;
    put(k, cyl(rb * 0.62, rb, h, U(u), yF + h / 2, V(0.46), 14));
    const tor = new THREE.TorusGeometry(rb * 0.42, 0.024, 6, 12, Math.PI);
    tor.translate(U(u), yF + h + 0.005, V(0.46));
    put('DARK', tor);
  });
  put('TEAL', new THREE.SphereGeometry(0.145, 13, 10).translate(U(5.58), yF + 0.145, V(0.44)));
  put('AMBER', new THREE.SphereGeometry(0.125, 13, 10).translate(U(5.90), yF + 0.125, V(0.52)));

  // Towel + water bench against the north wall between platform and trainer.
  const bnU = 4.05, bnV = ID - 0.27;
  put('SLATS', box(0.94, 0.04, 0.44, U(bnU), 0.56, V(bnV)));
  for (const u of [bnU - 0.40, bnU + 0.40]) for (const v of [bnV - 0.17, bnV + 0.17]) put('STEEL', box(0.045, 0.372, 0.045, U(u), yF + 0.186, V(v)));
  for (const v of [bnV - 0.17, bnV + 0.17]) put('STEEL', box(0.80, 0.035, 0.035, U(bnU), 0.30, V(v)));
  for (const dv of [-0.125, 0, 0.125]) put('WHITE', cyl(0.056, 0.056, 0.32, U(bnU + 0.04), 0.638, V(bnV + dv), 10, 'x'));
  for (const dv of [-0.06, 0.06]) put('WHITE', cyl(0.056, 0.056, 0.32, U(bnU + 0.04), 0.744, V(bnV + dv), 10, 'x'));
  put('WHITE', cyl(0.035, 0.035, 0.20, U(bnU - 0.32), 0.68, V(bnV + 0.06), 10), cyl(0.035, 0.035, 0.20, U(bnU - 0.24), 0.68, V(bnV - 0.06), 10));

  // Functional trainer / cable machine against the north wall.
  const tU0 = 4.95, tU1 = 6.35, tV0 = ID - 0.62;
  for (const u of [tU0, tU1 - 0.20]) {
    put('STEEL', box(0.20, 2.30, 0.30, U(u + 0.10), yF + 1.15, V(tV0 + 0.20)));
    put('STEEL', box(0.24, 0.06, 0.46, U(u + 0.10), yF + 0.03, V(tV0 + 0.20)));
    for (const du of [0.06, 0.14]) put('CHROME', cyl(0.012, 0.012, 1.95, U(u + du), yF + 1.12, V(tV0 + 0.05), 8));
    const w = new THREE.TorusGeometry(0.065, 0.022, 6, 12);
    w.rotateY(Math.PI / 2);
    w.translate(U(u + 0.10), yF + 2.21, V(tV0 + 0.02));
    put('DARK', w);
    for (let k = 0; k < 6; k++) put('STEEL', box(0.16, 0.045, 0.16, U(u + 0.10), yF + 0.22 + k * 0.062, V(tV0 + 0.25)));
    put('CHROME', cyl(0.006, 0.006, 0.86, U(u + 0.10), yF + 1.61, V(tV0 - 0.02), 6));
    put('CHROME', box(0.11, 0.035, 0.035, U(u + 0.10), yF + 1.17, V(tV0 - 0.02)));
  }
  put('STEEL', box(tU1 - tU0, 0.10, 0.26, U((tU0 + tU1) / 2), yF + 2.25, V(tV0 + 0.20)));
  put('SCREEN', box(0.42, 0.26, 0.02, U((tU0 + tU1) / 2), yF + 1.78, V(tV0 + 0.34)));

  // Planters: SE entry corner + NE corner beside the glass.
  potPlant(put, U(IW - 0.42), yF, V(0.42), 0.20, 0.46, 0.27, 8);
  potPlant(put, U(IW - 0.40), yF, V(ID - 0.44), 0.18, 0.40, 0.24, 7);

  // Linear LED ceiling bars (3 rows) — visible through the glazing + dollhouse.
  for (const f of [0.2, 0.5, 0.8]) put('LED', box(6.6, 0.05, 0.14, U(4.85), 3.93, V(ID * f)));

  const MAT = {
    MIRROR: m.mirror, SLATS: m.teak, DARK: m.metalBlack, STEEL: m.steel, CHROME: m.chrome,
    TEAL: m.accentTeal, AMBER: m.accentAmber, SCREEN: m.screen, LED: m.lamp,
    WHITE: m.white, PLANT: m.foliageMid,
  };
  const FLOORS = { FLOOR_RUBBER: m.rubber, FLOOR_OAK: m.oakGrain };
  const NOCAST = new Set(['MIRROR', 'LED', 'SCREEN']);
  for (const [k, geos] of Object.entries(B)) {
    if (!geos.length) continue;
    if (FLOORS[k]) g.add(merged(`${pf}_${k}`, FLOORS[k], geos, { cast: false }));
    else g.add(merged(`FURN_${pf}_${k}`, MAT[k], geos, { cast: !NOCAST.has(k) }));
  }
}

/* ── Coworking interior (shared A/B, parametric on the pavilion rect) ──
   u = 0..IW along +x from the glass (west) wall, v = 0..ID along +z from the
   south wall. Kitchenette on the closed east wall (ipe cabinets, quartz top
   + waterfall, terrazzo backsplash, sink, coffee machine, open shelves, tall
   fridge column), 2.8 m shared table with 8 task chairs, laptops/monitors/
   mugs/plant, lounge sofa + rug + coffee table along the glass, low credenza
   + wall display on the north wall, pendants, LED strips, planters. */
function furnishCowork(m, g, pf, rect) {
  const [qx0, qz0, qx1, qz1] = rect;
  const xIn0 = qx0 + 0.12, xIn1 = qx1 - 0.30, zIn0 = qz0 + 0.30, zIn1 = qz1 - 0.30;
  const IW = xIn1 - xIn0, ID = zIn1 - zIn0;
  const U = (u) => xIn0 + u, V = (v) => zIn0 + v;
  const yF = 0.168;
  const B = {};
  const put = (k, ...gs) => { (B[k] ||= []).push(...gs); };

  // Oak plank floor.
  put('FLOOR', box(IW, yF - 0.15, ID, U(IW / 2), (yF + 0.15) / 2, V(ID / 2)));

  // ---- Kitchenette run on the closed (east) wall ----
  const frV0 = ID - 0.76, frV1 = ID - 0.02;          // tall fridge column, flush N
  const kb0 = 0.60, kb1 = ID - 0.80;                 // base cabinet run
  const kLen = kb1 - kb0, kMid = (kb0 + kb1) / 2, cabU = IW - 0.32, faceU = IW - 0.62;
  put('IPE', box(0.64, 2.26, frV1 - frV0, U(IW - 0.34), yF + 1.13, V((frV0 + frV1) / 2)));          // fridge column
  put('DARK', box(0.02, 2.20, 0.012, U(IW - 0.665), yF + 1.12, V(frV0 + 0.36)));
  put('CHROME', cyl(0.016, 0.016, 0.62, U(IW - 0.70), 1.16, V(frV0 + 0.10), 10));                   // fridge handle
  put('DARK', box(0.03, 0.34, 0.50, U(IW - 0.665), 1.78, V((frV0 + frV1) / 2)));
  put('SCREEN', box(0.014, 0.28, 0.44, U(IW - 0.686), 1.78, V((frV0 + frV1) / 2)));
  put('IPE', box(0.60, 0.732, kLen, U(cabU), (yF + 0.90) / 2, V(kMid)));                            // base cabinets
  const nDoors = Math.max(3, Math.round(kLen / 0.62));
  for (let i = 1; i < nDoors; i++) put('DARK', box(0.012, 0.70, 0.010, U(faceU - 0.004), 0.535, V(kb0 + (i * kLen) / nDoors)));
  for (let i = 0; i < nDoors; i++) put('CHROME', box(0.022, 0.022, 0.24, U(faceU - 0.012), 0.80, V(kb0 + ((i + 0.5) * kLen) / nDoors)));
  put('QUARTZ', box(0.655, 0.04, kLen + 0.04, U(IW - 0.3275), 0.92, V(kMid)));                      // countertop
  put('QUARTZ', box(0.655, 0.94 - yF, 0.04, U(IW - 0.3275), (0.94 + yF) / 2, V(kb0 - 0.0)));        // waterfall S end
  put('TERRAZZO', box(0.03, 0.54, kLen, U(IW - 0.015), 1.21, V(kMid)));                             // backsplash
  // sink + gooseneck faucet
  const vs = kb0 + kLen * 0.60;
  put('CHROME', box(0.47, 0.006, 0.57, U(IW - 0.36), 0.942, V(vs)));
  put('DARK', box(0.40, 0.008, 0.50, U(IW - 0.36), 0.945, V(vs)));
  put('CHROME', cyl(0.016, 0.016, 0.34, U(IW - 0.09), 1.11, V(vs), 10));
  put('CHROME', box(0.26, 0.028, 0.028, U(IW - 0.215), 1.28, V(vs)));
  put('CHROME', cyl(0.013, 0.013, 0.085, U(IW - 0.335), 1.238, V(vs), 10));
  put('CHROME', cyl(0.010, 0.010, 0.09, U(IW - 0.085), 1.18, V(vs + 0.07), 8, 'x'));
  // coffee machine near the fridge
  const vcm = kb1 - 0.50;
  put('DARK', box(0.32, 0.40, 0.40, U(IW - 0.38), 1.14, V(vcm)));
  put('CHROME', box(0.12, 0.07, 0.18, U(IW - 0.48), 1.17, V(vcm)));
  put('CHROME', box(0.20, 0.012, 0.34, U(IW - 0.50), 0.946, V(vcm)));
  put('CHROME', cyl(0.008, 0.008, 0.18, U(IW - 0.50), 1.06, V(vcm + 0.14), 8));
  put('SCREEN', box(0.012, 0.10, 0.22, U(IW - 0.545), 1.30, V(vcm)));
  put('WHITE', cyl(0.035, 0.028, 0.08, U(IW - 0.34), 1.38, V(vcm - 0.09), 10), cyl(0.035, 0.028, 0.08, U(IW - 0.34), 1.38, V(vcm + 0.09), 10));
  // two teak open shelves + jars / mugs / bowls / plant + under-shelf LED
  const shD = kLen - 0.30, shV = kMid - 0.12;
  put('TEAK', box(0.26, 0.045, shD, U(IW - 0.14), 1.66, V(shV)), box(0.26, 0.045, shD, U(IW - 0.14), 2.06, V(shV)));
  put('LED', box(0.03, 0.02, shD - 0.2, U(IW - 0.06), 1.625, V(shV)));
  for (let i = 0; i < 4; i++) put('WHITE', cyl(0.042, 0.038, 0.095, U(IW - 0.15), 1.73, V(kb0 + 0.62 + i * 0.42), 10));
  put('TEAL', cyl(0.07, 0.07, 0.24, U(IW - 0.15), 1.80, V(kb1 - 0.72), 12), cyl(0.06, 0.06, 0.20, U(IW - 0.15), 1.78, V(kb1 - 0.50), 12));
  potPlant(put, U(IW - 0.15), 1.6825, V(kb0 + 0.22), 0.065, 0.11, 0.07, 5);
  put('AMBER', cyl(0.075, 0.075, 0.26, U(IW - 0.15), 2.215, V(kb0 + 0.55), 12), cyl(0.075, 0.075, 0.26, U(IW - 0.15), 2.215, V(kb0 + 0.80), 12));
  put('TEAL', cyl(0.065, 0.065, 0.20, U(IW - 0.15), 2.185, V(kb0 + 1.03), 12));
  for (const dv of [0.0, 0.30, 0.60]) put('WHITE', cyl(0.10, 0.06, 0.07, U(IW - 0.15), 2.118, V(kb1 - 0.75 - dv), 12));
  potPlant(put, U(IW - 0.15), 2.0825, V(kb1 - 1.35), 0.06, 0.10, 0.075, 5);

  // ---- Shared table (2.8 × 1.1) + 8 task chairs ----
  const ut = 4.75, vt = ID * 0.5, yT = 0.765;        // table top surface
  put('TEAK', box(2.80, 0.045, 1.10, U(ut), yT - 0.0225, V(vt)));
  for (const s of [-1, 1]) {
    const lu = ut + s * 0.95;
    for (const dv of [-0.42, 0.42]) put('DARK', box(0.06, 0.52, 0.06, U(lu), yF + 0.26, V(vt + dv)));
    put('DARK', box(0.08, 0.05, 0.90, U(lu), yF + 0.025, V(vt)), box(0.08, 0.05, 0.90, U(lu), 0.697, V(vt)));
  }
  for (const du of [-0.95, 0, 0.95]) {
    taskChair(put, U, V, ut + du, vt + 0.67, 'v', 1, du === 0 ? 'AMBER' : 'SOFT');
    taskChair(put, U, V, ut + du, vt - 0.67, 'v', -1, 'SOFT');
  }
  taskChair(put, U, V, ut - 1.52, vt, 'u', -1, 'TEAL');
  taskChair(put, U, V, ut + 1.52, vt, 'u', 1, 'TEAL');
  laptop(put, U, V, ut - 0.95, vt + 0.30, -1, yT);
  laptop(put, U, V, ut - 0.95, vt - 0.30, 1, yT);
  laptop(put, U, V, ut + 0.95, vt - 0.30, 1, yT);
  monitor(put, U, V, ut, vt + 0.34, -1, yT);
  monitor(put, U, V, ut, vt - 0.34, 1, yT);
  monitor(put, U, V, ut + 0.95, vt + 0.30, -1, yT);
  put('WHITE', cyl(0.05, 0.055, 0.26, U(ut - 1.15), yT + 0.13, V(vt), 12));                         // carafe
  put('CHROME', cyl(0.056, 0.06, 0.03, U(ut - 1.15), yT + 0.275, V(vt), 12));
  for (const [du, dv] of [[-0.65, -0.14], [-0.25, 0.12], [0.15, -0.10], [0.85, 0.13], [1.20, -0.08]]) {
    put('WHITE', cyl(0.04, 0.035, 0.095, U(ut + du), yT + 0.0475, V(vt + dv), 10));
  }
  put('AMBER', box(0.22, 0.016, 0.30, U(ut + 0.55), yT + 0.008, V(vt - 0.12)));
  potPlant(put, U(ut + 0.45), yT, V(vt + 0.0), 0.06, 0.10, 0.06, 6);

  // ---- Lounge along the west glass: sofa, rug, coffee table ----
  put('RUG', box(2.90, 0.012, 3.20, U(1.55), yF + 0.006, V(vt)));
  put('DARK', box(0.72, 0.07, 2.34, U(0.69), yF + 0.035, V(vt)));
  put('SOFT', box(0.78, 0.26, 2.40, U(0.69), yF + 0.20, V(vt)));                                     // plinth body
  for (const dv of [-0.79, 0, 0.79]) {
    put('SOFT', box(0.62, 0.13, 0.76, U(0.74), 0.495, V(vt + dv)));                                 // seat cushions
    put('SOFT', box(0.14, 0.36, 0.76, U(0.45), 0.70, V(vt + dv)));                                  // back cushions
  }
  put('SOFT', box(0.18, 0.52, 2.40, U(0.29), 0.70, V(vt)));                                         // back frame
  for (const s of [-1, 1]) put('SOFT', box(0.80, 0.56, 0.14, U(0.68), 0.54, V(vt + s * 1.27)));       // arms
  put('TEAL', box(0.12, 0.34, 0.34, U(0.52), 0.72, V(vt - 0.98)));                                  // throw pillows
  put('AMBER', box(0.12, 0.34, 0.34, U(0.52), 0.72, V(vt + 0.98)));
  // coffee table
  put('TEAK', box(0.62, 0.045, 1.05, U(1.74), 0.531, V(vt)));
  for (const du of [-0.25, 0.25]) for (const dv of [-0.46, 0.46]) put('DARK', box(0.04, 0.34, 0.04, U(1.74 + du), yF + 0.17, V(vt + dv)));
  put('DARK', box(0.24, 0.028, 0.32, U(1.74), 0.568, V(vt - 0.28)), box(0.22, 0.024, 0.30, U(1.74), 0.594, V(vt - 0.28)));
  put('AMBER', box(0.20, 0.02, 0.28, U(1.74), 0.616, V(vt - 0.28)));
  put('WHITE', cyl(0.04, 0.035, 0.09, U(1.66), 0.598, V(vt + 0.20), 10));
  potPlant(put, U(1.80), 0.553, V(vt + 0.28), 0.07, 0.11, 0.075, 6);

  // ---- North wall: low ipe credenza + wall display (smart board) ----
  put('DARK', box(4.00, 0.05, 0.36, U(4.80), yF + 0.025, V(ID - 0.25)));
  put('IPE', box(4.20, 0.58, 0.42, U(4.80), yF + 0.36, V(ID - 0.25)));
  put('TEAK', box(4.24, 0.04, 0.46, U(4.80), 0.808, V(ID - 0.25)));
  for (const du of [-1.4, -0.7, 0, 0.7, 1.4]) put('DARK', box(0.010, 0.56, 0.012, U(4.80 + du), yF + 0.36, V(ID - 0.465)));
  for (const du of [-1.05, -0.35, 0.35, 1.05]) put('CHROME', box(0.24, 0.022, 0.022, U(4.80 + du), yF + 0.52, V(ID - 0.475)));
  put('DARK', box(3.32, 1.18, 0.06, U(4.80), 1.98, V(ID - 0.035)));
  put('SCREEN', box(3.20, 1.06, 0.014, U(4.80), 1.98, V(ID - 0.072)));
  put('TEAK', box(3.32, 0.03, 0.11, U(4.80), 1.36, V(ID - 0.08)));
  put('TEAL', box(0.12, 0.025, 0.025, U(4.50), 1.39, V(ID - 0.12)), box(0.11, 0.025, 0.025, U(5.05), 1.39, V(ID - 0.12)));
  // credenza styling: books, bowl, plant
  put('TEAL', box(0.22, 0.035, 0.30, U(3.12), 0.8455, V(ID - 0.26)));
  put('WHITE', box(0.20, 0.030, 0.28, U(3.13), 0.8785, V(ID - 0.26)));
  put('AMBER', box(0.18, 0.028, 0.26, U(3.14), 0.9075, V(ID - 0.26)));
  put('DARK', box(0.24, 0.032, 0.30, U(6.32), 0.844, V(ID - 0.26)));
  put('TEAL', box(0.22, 0.027, 0.28, U(6.32), 0.8735, V(ID - 0.26)));
  put('WHITE', cyl(0.11, 0.06, 0.08, U(5.95), 0.868, V(ID - 0.26), 14));
  potPlant(put, U(6.55), 0.828, V(ID - 0.26), 0.07, 0.11, 0.08, 5);

  // ---- Pendants over the table + LED ceiling strips ----
  for (const du of [-0.90, 0, 0.90]) {
    put('DARK', cyl(0.012, 0.012, 1.58, U(ut + du), 3.21, V(vt), 8));
    put('DARK', cyl(0.05, 0.17, 0.20, U(ut + du), 2.34, V(vt), 16));
    put('LED', cyl(0.135, 0.135, 0.03, U(ut + du), 2.235, V(vt), 16));
  }
  for (const dv of [-1.85, 1.85]) put('LED', box(6.5, 0.05, 0.12, U(4.05), 3.93, V(vt + dv)));

  // ---- Planters: kitchen south end + SW glass corner ----
  potPlant(put, U(IW - 0.98), yF, V(0.32), 0.20, 0.46, 0.27, 8);
  potPlant(put, U(0.42), yF, V(0.40), 0.18, 0.40, 0.24, 7);

  const MAT = {
    IPE: m.ipe, QUARTZ: m.quartz, TERRAZZO: m.terrazzo, TEAK: m.teak, DARK: m.metalBlack,
    CHROME: m.chrome, SOFT: m.upholstery, TEAL: m.accentTeal, AMBER: m.accentAmber,
    WHITE: m.white, SCREEN: m.screen, LED: m.lamp, PLANT: m.foliageMid, RUG: m.rug,
  };
  const NOCAST = new Set(['SCREEN', 'LED']);
  for (const [k, geos] of Object.entries(B)) {
    if (!geos.length) continue;
    if (k === 'FLOOR') g.add(merged(`${pf}_FLOOR_OAK`, m.oak, geos, { cast: false }));
    else g.add(merged(`FURN_${pf}_${k}`, MAT[k], geos, { cast: !NOCAST.has(k) }));
  }
}

/** Smooth-shaded, optionally squashed icosahedron blob (canopy / shrub building block). */
function blob(r, detail, sx = 1, sy = 1, sz = 1) {
  const g = new THREE.IcosahedronGeometry(r, detail);
  g.deleteAttribute('uv');
  g.deleteAttribute('normal');
  const m = mergeVertices(g, 1e-4);
  g.dispose();
  m.computeVertexNormals();
  m.scale(sx, sy, sz);
  return m;
}

/** Low-poly→mid-poly tree: tapered trunk + 3 smooth canopy blobs (varies by variant). */
function addTree(trunks, canopies, x, z, s, variant) {
  const trunk = new THREE.CylinderGeometry(0.13 * s, 0.22 * s, 3.1 * s, 8);
  trunk.rotateZ(((variant % 5) - 2) * 0.025);
  trunk.translate(x, 1.55 * s, z);
  trunks.push(trunk);
  const r = (1.65 + (variant % 3) * 0.25) * s;
  const cy = 3.05 * s + r * 0.8;
  const main = blob(r, 1, 1, 1.18, 0.95);
  main.translate(x, cy, z);
  canopies.push(main);
  const side = blob(r * 0.68, 1, 1.05, 0.9, 1);
  side.translate(x + (variant % 2 ? 0.6 : -0.62) * r, cy - r * 0.22, z + (variant % 3 === 0 ? 0.35 : -0.4) * r);
  canopies.push(side);
  const top = blob(r * 0.6, 1, 1, 0.95, 1);
  top.translate(x - (variant % 2 ? 0.3 : -0.28) * r, cy + r * 0.62, z + (variant % 3 === 0 ? -0.4 : 0.32) * r);
  canopies.push(top);
}

/** Palm: curved segmented trunk + flattened frond blobs radiating from the crown. */
function addPalm(trunks, fronds, x, z, s, variant) {
  const segs = 4, h = 5.6 * s;
  const lean = ((variant % 3) - 1) * 0.045;
  for (let i = 0; i < segs; i++) {
    const t = (i + 0.5) / segs;
    const r0 = (0.2 - 0.06 * t) * s;
    const seg = new THREE.CylinderGeometry(r0 * 0.9, r0, (h / segs) * 1.04, 8);
    seg.rotateZ(-lean * (i + 1) * 0.5);
    seg.translate(x + lean * t * t * h * 2.2, t * h, z);
    trunks.push(seg);
  }
  const cx = x + lean * h * 2.2, cy = h;
  const n = 9;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2 + variant * 0.7;
    const tilt = i % 2 === 0 ? 0.42 : 0.72;
    const fr = blob(1, 1, 1.9 * s, 0.1 * s, 0.42 * s);
    fr.translate(1.55 * s, 0, 0);
    fr.rotateZ(-tilt);
    fr.rotateY(a);
    fr.translate(cx, cy + 0.12, z);
    fronds.push(fr);
  }
  const crown = blob(0.42 * s, 1, 1, 0.8, 1);
  crown.translate(cx, cy, z);
  fronds.push(crown);
}

/** Bougainvillea / flowering accent shrub: short trunk + leaf blobs + small blossom clusters. */
function addFloweringShrub(trunks, leaves, flowers, x, z, s, variant, lightFlowers = false) {
  const trunk = new THREE.CylinderGeometry(0.07 * s, 0.11 * s, 1.5 * s, 6);
  trunk.translate(x, 0.75 * s, z);
  trunks.push(trunk);
  const r = 0.95 * s;
  for (let i = 0; i < 3; i++) {
    const a = (i / 3) * Math.PI * 2 + variant;
    const leaf = blob(r * (i === 0 ? 1 : 0.74), 1, 1.1, 0.82, 1);
    leaf.translate(x + (i === 0 ? 0 : Math.cos(a) * r * 0.72), 1.55 * s + (i === 0 ? 0.15 : -0.1) * s, z + (i === 0 ? 0 : Math.sin(a) * r * 0.72));
    leaves.push(leaf);
  }
  const nf = 7;
  for (let i = 0; i < nf; i++) {
    const a = (i / nf) * Math.PI * 2 + variant * 1.7;
    const rr = 0.25 * s * (0.85 + ((i * 7 + variant) % 4) * 0.12);
    const fl = blob(rr, 0, 1, 0.8, 1);
    const el = (i % 3) - 0.7;
    fl.translate(
      x + Math.cos(a) * r * 0.92,
      1.62 * s + Math.sin(el) * r * 0.55,
      z + Math.sin(a) * r * 0.92,
    );
    flowers.push(fl);
  }
}

/** Round shrub blob for garden beds. */
function addShrub(geos, x, z, s, variant, baseY = 0) {
  const b = blob(0.52 * s, 1, 1.15 + (variant % 3) * 0.08, 0.82, 1.05);
  b.rotateY(variant * 1.3);
  b.translate(x, baseY + 0.42 * s, z);
  geos.push(b);
}

/** Sun lounger (teak frame + tilted backrest cushion). Returns { wood:[], soft:[] }. */
function loungerGeos(x, z, ry = 0, backSign = 1) {
  const wood = [], soft = [];
  const th = 0.62, hz = -0.435 * backSign, hy = 0.37;
  const place = (g) => { if (ry) g.rotateY(ry); g.translate(x, 0, z); return g; };
  wood.push(place(box(0.72, 0.07, 1.35, 0, 0.34, 0.24 * backSign)));
  for (const [lx, lz] of [[-0.35, 0.24], [0.35, 0.24], [-0.35, 0.86], [0.35, 0.86]]) {
    wood.push(place(box(0.06, 0.31, 0.06, lx, 0.155, lz * backSign)));
  }
  const backBoard = box(0.72, 0.07, 0.78, 0, 0, -0.39);
  backBoard.rotateX(backSign * th);
  backBoard.translate(0, hy, hz);
  wood.push(place(backBoard));
  wood.push(place(box(0.06, 0.46, 0.06, 0, 0.34, -0.62 * backSign)));
  soft.push(place(box(0.64, 0.09, 1.28, 0, 0.425, 0.24 * backSign)));
  const backC = box(0.64, 0.09, 0.76, 0, 0.085, -0.39);
  backC.rotateX(backSign * th);
  backC.translate(0, hy, hz);
  soft.push(place(backC));
  return { wood, soft };
}

/** Pool umbrella: pole + faceted canopy. */
function umbrellaGeos(pole, canopy, x, z, s = 1) {
  const p = new THREE.CylinderGeometry(0.045, 0.055, 2.45 * s, 8);
  p.translate(x, 1.225 * s, z);
  pole.push(p);
  const c = new THREE.ConeGeometry(1.55 * s, 0.5 * s, 10, 1, true);
  c.translate(x, 2.52 * s, z);
  canopy.push(c);
  const tip = blob(0.09 * s, 0, 1, 1, 1);
  tip.translate(x, 2.8 * s, z);
  pole.push(tip);
}

/** Car: body, dark glass cabin, roof, 4 wheels, bumpers. bucket = { body:[], glass:[], dark:[] }. */
function addCar(bucket, x, z, ry, length = 4.3, width = 1.8, tall = false) {
  const body = [], glass = [], dark = [];
  const place = (g) => { g.rotateY(ry); g.translate(x, 0, z); return g; };
  const h = tall ? 0.78 : 0.62;
  body.push(place(box(width, h, length, 0, 0.42 + h / 2, 0)));
  // hood/trunk shoulder taper + bumpers
  body.push(place(box(width * 0.94, 0.18, length * 0.98, 0, 0.42 + h + 0.06, 0)));
  const cabL = length * (tall ? 0.62 : 0.5), cabH = tall ? 0.72 : 0.56, cabZ = tall ? 0.15 : -0.15;
  glass.push(place(box(width * 0.86, cabH, cabL, 0, 0.42 + h + 0.12 + cabH / 2, cabZ)));
  body.push(place(box(width * 0.88, 0.08, cabL * 0.86, 0, 0.42 + h + 0.16 + cabH, cabZ)));
  body.push(place(box(width * 0.9, 0.05, 0.34, 0, 0.42 + h + 0.24 + cabH * 0.42, cabZ + cabL * 0.42)));
  for (const sx of [-1, 1]) {
    for (const sz of [-1, 1]) {
      const w = new THREE.CylinderGeometry(0.34, 0.34, 0.24, 14);
      w.rotateZ(Math.PI / 2);
      w.translate(sx * (width / 2 - 0.08), 0.34, sz * length * 0.31);
      dark.push(place(w));
    }
  }
  dark.push(place(box(width * 0.98, 0.16, 0.12, 0, 0.5, length / 2 + 0.02)));
  dark.push(place(box(width * 0.98, 0.16, 0.12, 0, 0.5, -length / 2 - 0.02)));
  bucket.body.push(...body); bucket.glass.push(...glass); bucket.dark.push(...dark);
}

/** All annotation sprites, so the render loop (main.js) can clamp their on-screen size. */
export const LABEL_SPRITES = [];

/** Annotation sprite (canvas texture, screen-legible, always on top). */
function makeLabel(text, name, x, y, z) {
  const fontPx = 46;
  const canvas = document.createElement('canvas');
  const ctx = canvas.getContext('2d');
  const font = `600 ${fontPx}px 'Inter','Segoe UI',system-ui,sans-serif`;
  ctx.font = font;
  const w = Math.ceil(ctx.measureText(text).width) + 96;
  canvas.width = w;
  canvas.height = 128;
  ctx.font = font;
  ctx.fillStyle = 'rgba(255,255,255,0.92)';
  ctx.strokeStyle = '#E3DCCE';
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.roundRect(4, 22, w - 8, 84, 20);
  ctx.fill();
  ctx.stroke();
  ctx.fillStyle = '#147D6F';
  ctx.beginPath();
  ctx.arc(34, 64, 10, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = '#2A2620';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 56, 66);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  const spr = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: false }));
  spr.name = name;
  spr.renderOrder = 20;
  const h = 2.4;
  spr.scale.set((h * w) / 128, h, 1);
  spr.position.set(x, y, z);
  spr.userData.baseScale = spr.scale.clone();
  LABEL_SPRITES.push(spr);
  return spr;
}

/* ═══════════════════════ Shared amenity core ═══════════════════════
   28-Dec ruling: ONE shared amenity set, positions changed to fit each layout.
   Single construction code below; every dimension/position derives from the
   per-option layout rects (scene coords, z = -master y). GLB-baked amenity
   meshes are hidden in glb mode (main.js applyLayers) so only this set shows. */
export const AMENITY_LAYOUTS = {
  // B: rear strip y -4..10 (builder site_b_build rects, z = -y); R58 expanded strip
  B: {
    pool: [41, -5.65, 61, 1.35], deck: [38, -8.1, 64, 3.6],
    ranchos: [[27.5, -5.5], [34.5, -5.5], [67.5, -5.5], [74.5, -5.5]],
    east: [[38.85, -0.75], [38.85, -3.75], [62.65, -0.75], [62.65, -3.75]],   // W+E chair strips (S row = builder main row)
    gym: [92, -7.9, 102, -2.1], cow: [105, -7.9, 115, -2.1],
    dog: [79, -3.9, 89, 3.2],
  },
  // A: pool/ranchos east of the bars, pavilions SE (builder site_a_build rects).
  // 28-Dec: shifted N 3 m (master +y = scene -z) so the deck clears the south
  // sidewalk (z -5.5..-4) with a lawn strip for the planter border; deck W edge
  // x=92 clears the PTAR east fence (x<=91.5). Keep in sync with site_a_build.py.
  A: {
    pool: [95, -16.5, 120, -8.5], deck: [92, -18.5, 124, -7.5],
    ranchos: [[97.5, -21], [107.5, -21], [117.5, -21], [128, -13]],
    east: [[121.5, -9.5], [121.5, -12.0], [121.5, -14.5]],   // R48: pool chairs on the E deck strip (user)
    gym: [128, -33, 138, -26], cow: [128, -46, 138, -38],
    dog: [10, -52, 20, -40],
  },
};

export function buildAmenities(m, L) {
  const g = new THREE.Group();
  g.name = 'AMENITIES_SHARED';
  const [px0, pz0, px1, pz1] = L.pool;
  const pw = px1 - px0, pd = pz1 - pz0, pcx = (px0 + px1) / 2, pcz = (pz0 + pz1) / 2;
  const [dx0, dz0, dx1, dz1] = L.deck;
  const dw = dx1 - dx0, dd = dz1 - dz0, dcx = (dx0 + dx1) / 2, dcz = (dz0 + dz1) / 2;

  // Pool terrace: deck slab, raised coping strips, basin floor, water surface.
  g.add(merged('DECK_POOL', m.terrazzo, [box(dw, 0.12, dd, dcx, 0.06, dcz)], { cast: false }));
  g.add(merged('POOL_COPING', m.concreteLight, [
    box(pw + 2, 0.32, 1, pcx, 0.16, pz0 - 0.5),
    box(pw + 2, 0.32, 1, pcx, 0.16, pz1 + 0.5),
    box(1, 0.32, pd, px0 - 0.5, 0.16, pcz),
    box(1, 0.32, pd, px1 + 0.5, 0.16, pcz),
  ], { cast: false }));
  // Tiled basin (floor + inner walls) with a shallow tanning ledge and corner steps.
  g.add(merged('POOL_BASIN_WALLS', m.poolFloor, [
    box(pw, 0.26, 0.12, pcx, 0.19, pz0 + 0.06), box(pw, 0.26, 0.12, pcx, 0.19, pz1 - 0.06),
    box(0.12, 0.26, pd, px0 + 0.06, 0.19, pcz), box(0.12, 0.26, pd, px1 - 0.06, 0.19, pcz),
  ], { cast: false }));
  g.add(merged('POOL_BASIN', m.poolFloor, [box(pw - 0.2, 0.07, pd - 0.2, pcx, 0.115, pcz)], { cast: false }));
  g.add(merged('POOL_STEPS', m.concreteLight, [
    box(1.5, 0.11, pd - 0.3, px0 + 0.85, 0.18, pcz),            // tanning ledge (just under water)
    box(1.7, 0.16, 1.9, px0 + 0.95, 0.23, pz1 - 1.05),          // top entry step
    box(1.7, 0.16, 1.1, px0 + 0.95, 0.16, pz1 - 1.55),          // lower step
  ], { cast: false }));
  g.add(merged('POOL_WATER', m.water, [box(pw, 0.09, pd, pcx, 0.195, pcz)], { cast: false, receive: false }));

  // Loungers + umbrellas on the wider deck margin (max two per rancho, per shot list);
  // skipped where no margin fits a 1.9 m lounger (B rear strip is tight).
  const mS = pz0 - dz0, mN = dz1 - pz1;     // mS = margin on the -z side, mN = margin on +z
  const lgWood = [], lgSoft = [];
  if (Math.max(mS, mN) >= 1.9) {
    const sideA = mS >= mN;
    const lz = sideA ? (dz0 + pz0) / 2 : (pz1 + dz1) / 2;
    const back = sideA ? 1 : -1;            // backrests away from the water, feet toward it
    for (const x of [pcx - 6, pcx - 3.6, pcx + 3.6, pcx + 6]) {
      const l = loungerGeos(x, lz, 0, back);
      lgWood.push(...l.wood); lgSoft.push(...l.soft);
    }
    const poles = [], canopies = [];
    for (const x of [pcx - 4.8, pcx + 4.8]) umbrellaGeos(poles, canopies, x, lz + (sideA ? 0.15 : -0.15), 1);
    g.add(merged('FURN_POOL_UMBRELLA_POLES', m.metalBronze, poles));
    g.add(merged('FURN_POOL_UMBRELLAS', m.umbrella, canopies));
  }
  // R48: optional extra lounger set on a side deck strip (A: east of the pool)
  if (L.east) {
    for (const [x, z] of L.east) {
      const l = loungerGeos(x, z, -Math.PI / 2, 1);   // backrest east, feet toward the pool (west)
      lgWood.push(...l.wood); lgSoft.push(...l.soft);
    }
  }
  if (lgWood.length) {
    g.add(merged('FURN_POOL_LOUNGERS_WOOD', m.teak, lgWood));
    g.add(merged('FURN_POOL_LOUNGERS_SOFT', m.cushion, lgSoft));
  }

  // Potted flowering shrubs at the four deck corners.
  const pots = [], potLeaves = [], potFlowers = [], potStems = [];
  [[dx0 + 0.75, dz0 + 0.75], [dx1 - 0.75, dz0 + 0.75], [dx0 + 0.75, dz1 - 0.75], [dx1 - 0.75, dz1 - 0.75]].forEach(([x, z], i) => {
    const pot = new THREE.CylinderGeometry(0.44, 0.32, 0.56, 10);
    pot.translate(x, 0.4, z);
    pots.push(pot);
    addFloweringShrub(potStems, potLeaves, potFlowers, x, z, 0.66, 3 + i);
  });
  g.add(merged('FURN_POOL_PLANTERS', m.concreteLight, pots));
  g.add(merged('FURN_POOL_PLANTER_LEAVES', m.foliageMid, potLeaves));
  g.add(merged('FURN_POOL_PLANTER_FLOWERS', m.flower, potFlowers));

  // Open-air ranchos / gazebos at layout centers: stepped plinth, round bronze
  // columns, exposed rafters, pyramid teak roof and a warm pendant lantern.
  const roofs = [], soffits = [], posts = [], rafters = [], lamps = [];
  L.ranchos.forEach(([cx, cz], i) => {
    g.add(merged(`RANCHO_${i + 1}_PLINTH`, m.concreteBoard, [
      box(6, 0.15, 6, cx, 0.195, cz),
      box(2.4, 0.11, 0.75, cx, 0.125, cz + 3.35),
    ], { cast: false }));
    for (const [px, pz] of [[-2.6, -2.6], [2.6, -2.6], [-2.6, 2.6], [2.6, 2.6]]) {
      const post = new THREE.CylinderGeometry(0.09, 0.105, 2.55, 12);
      post.translate(cx + px, 1.56, cz + pz);
      posts.push(post);
      const base = new THREE.CylinderGeometry(0.16, 0.19, 0.09, 12);
      base.translate(cx + px, 0.31, cz + pz);
      posts.push(base);
      const cap = new THREE.CylinderGeometry(0.17, 0.1, 0.1, 12);
      cap.translate(cx + px, 2.79, cz + pz);
      posts.push(cap);
    }
    for (const off of [-2.6, 2.6]) {
      rafters.push(box(5.5, 0.16, 0.16, cx, 2.77, cz + off));
      rafters.push(box(0.16, 0.16, 5.5, cx + off, 2.77, cz));
    }
    g.add(merged('FURN_RANCHO_TABLES', m.teak, [box(1.8, 0.72, 0.9, cx, 0.63, cz)]));
    g.add(merged('FURN_RANCHO_BENCHES', m.ipe, [
      box(1.8, 0.42, 0.35, cx, 0.48, cz - 0.9), box(1.8, 0.42, 0.35, cx, 0.48, cz + 0.9),
    ]));
    const cone = new THREE.ConeGeometry(4.72, 1.12, 4, 1);
    cone.rotateY(Math.PI / 4);
    cone.translate(cx, 2.88 + 0.56, cz);
    roofs.push(cone);
    const soffit = new THREE.BoxGeometry(6.25, 0.08, 6.25);
    soffit.translate(cx, 2.85, cz);
    soffits.push(soffit);
    const globe = new THREE.SphereGeometry(0.16, 12, 10);
    globe.translate(cx, 2.44, cz);
    lamps.push(globe);
  });
  g.add(merged('RANCHO_POSTS', m.metalBronze, posts));
  g.add(merged('RANCHO_RAFTERS', m.ipe, rafters));
  g.add(merged('RANCHO_SOFFITS', m.ipe, soffits));
  g.add(merged('RANCHO_LAMPS', m.lamp, lamps, { cast: false }));
  // Rancho roofs carry the ROOF token → dollhouse cutaway hides them.
  g.add(merged('ROOF_RANCHOS', m.teak, roofs));

  // Pavilion builder (gym = glass east; coworking = mirror, glass west).
  function pavilionCore(prefix, rect, mirror) {
    const [qx0, qz0, qx1, qz1] = rect;
    const qw = qx1 - qx0, qd = qz1 - qz0, qcx = (qx0 + qx1) / 2, qcz = (qz0 + qz1) / 2;
    const e = mirror ? 1 : -1;   // glass side sign
    const wx = mirror ? qx1 - 0.15 : qx0 + 0.15;
    g.add(merged(`${prefix}_FLOOR`, m.concreteLight, [box(qw + 0.4, 0.15, qd + 0.4, qcx, 0.075, qcz)], { cast: false }));
    g.add(merged(`${prefix}_WALLS`, m.stucco, [
      box(qw, 4, 0.3, qcx, 2, qz1 - 0.15),                    // north
      box(0.3, 4, qd, wx, 2, qcz),                            // closed side
      box(6, 4, 0.3, qcx + e * (qw / 2 - 3), 2, qz0 + 0.15),   // south (partial)
    ]));
    g.add(merged(`ROOF_${prefix.toUpperCase()}`, m.concreteBoard, [
      box(qw + 0.8, 0.3, qd + 0.8, qcx, 4.15, qcz),
      box(qw + 1.04, 0.12, qd + 1.04, qcx, 4.36, qcz),
    ]));
    g.add(merged(`${prefix}_FASCIA`, m.ipe, [
      box(qw + 0.86, 0.22, 0.14, qcx, 3.97, qz0 - 0.39), box(qw + 0.86, 0.22, 0.14, qcx, 3.97, qz1 + 0.39),
      box(0.14, 0.22, qd + 0.86, qx0 - 0.39, 3.97, qcz), box(0.14, 0.22, qd + 0.86, qx1 + 0.39, 3.97, qcz),
    ]));
    const globe = new THREE.SphereGeometry(0.17, 12, 10);
    globe.translate(qcx, 3.55, qcz);
    g.add(merged(`${prefix}_LAMP`, m.lamp, [globe], { cast: false }));
    return [qw, qd, qcx, qcz, qx0, qz0, qx1, qz1];
  }
  function glazingStrip(rect, mirror) {
    const [qx0, qz0, qx1, qz1] = rect;
    const qd = qz1 - qz0, qcz = (qz0 + qz1) / 2;
    const gx = mirror ? qx0 + 0.06 : qx1 - 0.06;
    return box(0.12, 3.4, qd - 0.6, gx, 1.85, qcz);
  }
  for (const key of ['gym', 'cow']) {
    const rect = L[key];
    const mirror = key === 'cow';
    const [qw, qd, qcx, qcz, qx0, qz0, qx1, qz1] = pavilionCore(key === 'gym' ? 'GYM' : 'COWORK', rect, mirror);
    const pf = key === 'gym' ? 'GYM' : 'COWORK';
    g.add(merged(`${pf}_GLAZING`, m.glass, [
      glazingStrip(rect, mirror),
      box(qw - 1, 1, 0.08, qcx, 3.2, qz1 + 0.19),
    ], { cast: false }));
    const mull = [];
    const mullX = mirror ? qx0 + 0.02 : qx1 - 0.02;
    for (let k = -2; k <= 2; k++) mull.push(box(0.12, 3.5, 0.08, mullX, 1.85, qcz + (k * (qd - 0.6)) / 4));
    mull.push(box(0.14, 0.12, qd - 0.5, mullX, 3.55, qcz), box(0.14, 0.1, qd - 0.5, mullX, 0.2, qcz));
    for (let k = -2; k <= 2; k++) mull.push(box(0.08, 1.05, 0.1, qcx + (k * (qw - 1)) / 4, 3.2, qz1 + 0.11));
    g.add(merged(`${pf}_MULLIONS`, m.metalBlack, mull));
    // 28-Dec: real interiors (were plain boxes) — parametric on the pavilion rect.
    if (key === 'gym') furnishGym(m, g, pf, rect);
    else furnishCowork(m, g, pf, rect);
  }

  // Dog park: turf (LAND_ token), fence, shade sail (ROOF token), agility (FURN_ token).
  const [fx0, fz0, fx1, fz1] = L.dog;
  const fw = fx1 - fx0, fd = fz1 - fz0, fcx = (fx0 + fx1) / 2, fcz = (fz0 + fz1) / 2;
  g.add(merged('LAND_DOG_TURF', m.foliageMid, [box(fw, 0.08, fd, fcx, 0.04, fcz)], { cast: false }));
  const fence = [];
  for (let x = fx0; x <= fx1 + 1e-6; x += 3) {
    fence.push(box(0.08, 1.2, 0.08, x, 0.6, fz0), box(0.08, 1.2, 0.08, x, 0.6, fz1));
  }
  for (let z = fz0 + 3.5; z <= fz1 - 3.5 + 1e-6; z += 3.5) {
    fence.push(box(0.08, 1.2, 0.08, fx0, 0.6, z), box(0.08, 1.2, 0.08, fx1, 0.6, z));
  }
  for (const y of [1.1, 0.6]) {
    fence.push(box(fw, 0.05, 0.05, fcx, y, fz0), box(fw, 0.05, 0.05, fcx, y, fz1));
    fence.push(box(0.05, 0.05, fd, fx0, y, fcz), box(0.05, 0.05, fd, fx1, y, fcz));
  }
  g.add(merged('FENCE_DOG_PARK', m.metalBlack, fence));
  g.add(merged('ROOF_DOG_SAIL', m.ipe, [box(5, 0.12, 4, fx0 + 6, 2.6, fz1 - 3)]));
  g.add(merged('DOG_SAIL_POSTS', m.metalBlack, [
    box(0.1, 2.6, 0.1, fx0 + 3.7, 1.3, fz1 - 4.8), box(0.1, 2.6, 0.1, fx0 + 8.3, 1.3, fz1 - 4.8),
    box(0.1, 2.6, 0.1, fx0 + 3.7, 1.3, fz1 - 1.2), box(0.1, 2.6, 0.1, fx0 + 8.3, 1.3, fz1 - 1.2),
  ]));
  g.add(merged('FURN_DOG_AGILITY_WOOD', m.ipe, [
    box(0.1, 0.7, 0.1, fx0 + 3.5, 0.43, fz0 + 8.4), box(0.1, 0.7, 0.1, fx0 + 4.9, 0.43, fz0 + 8.4), box(1.5, 0.08, 0.08, fx0 + 4.2, 0.75, fz0 + 8.4),
  ]));
  const tunnel = new THREE.CylinderGeometry(0.5, 0.5, 2.4, 10, 1, true);
  tunnel.rotateZ(Math.PI / 2);
  tunnel.translate(fx0 + 14, 0.58, fz0 + 4);
  g.add(merged('FURN_DOG_AGILITY_TUNNEL', m.sage, [tunnel]));
  g.add(merged('DOG_WATER_POINT', m.concreteLight, [box(0.5, 0.4, 0.5, fx1 - 1.5, 0.28, fz1 - 1.5)]));

  // Amenity annotations (LABEL_ token → "Labels/Annotations" toggle).
  g.add(makeLabel('Pool & Ranchos', 'LABEL_POOL_RANCHOS', pcx, 5.2, pcz));
  g.add(makeLabel('Gym', 'LABEL_GYM', (L.gym[0] + L.gym[2]) / 2, 6.2, (L.gym[1] + L.gym[3]) / 2));
  g.add(makeLabel('Coworking', 'LABEL_COWORKING', (L.cow[0] + L.cow[2]) / 2, 6.2, (L.cow[1] + L.cow[3]) / 2));
  g.add(makeLabel('Dog Park', 'LABEL_DOG_PARK', fcx, 4.4, fcz));

  return g;
}

/* ═══════════════════════ Option A — apartments ═══════════════════════ */
export function buildOptionA(m) {
  const g = new THREE.Group();
  g.name = 'PLACEHOLDER_A';

  // Roads (asphalt): entry drive, amenity loop, parking drives, shared-parking band.
  g.add(merged('ROADS_A', m.asphalt, [
    box(8, 0.05, 48, 0, 0.025, 30),        // entry drive z 6..54
    box(112, 0.06, 6, 0, 0.03, 24),        // amenity loop z 21..27
    box(6, 0.05, 55, 50, 0.025, -6.5),     // parking drive z -34..21
    box(6, 0.05, 19, -50, 0.025, 11.5),    // dog-park drive
    box(16, 0.055, 28, 50, 0.0275, -20),   // shared parking band x 42..58, z -34..-6
  ], { cast: false }));

  // Stall striping + a few neutral parked cars for scale.
  const lines = [];
  for (let z = -8; z >= -33; z -= 2.5) {
    lines.push(box(5, 0.025, 0.12, 45, 0.0675, z), box(5, 0.025, 0.12, 55, 0.0675, z));
  }
  lines.push(box(0.12, 0.025, 26, 47.6, 0.0675, -20), box(0.12, 0.025, 26, 52.4, 0.0675, -20));
  g.add(merged('STALL_LINES_A', m.white, lines, { cast: false }));
  const carSpots = [[45, -10.5], [45, -18], [45, -25.5], [55, -12], [55, -21], [55, -28.5]];
  const carBuckets = { light: { body: [], glass: [], dark: [] }, mid: { body: [], glass: [], dark: [] }, dark: { body: [], glass: [], dark: [] } };
  carSpots.forEach(([x, z], i) => {
    const b = i % 3 === 0 ? carBuckets.light : i % 3 === 1 ? carBuckets.mid : carBuckets.dark;
    addCar(b, x, z, i % 2 ? Math.PI : 0, 4.2 + (i % 2) * 0.3, 1.8, i % 3 === 2);
  });
  g.add(merged('CARS_A_LIGHT', m.carLight, carBuckets.light.body));
  g.add(merged('CARS_A_MID', m.carMid, carBuckets.mid.body));
  g.add(merged('CARS_A_DARK', m.carDark, [...carBuckets.dark.body, ...carBuckets.light.dark, ...carBuckets.mid.dark, ...carBuckets.dark.dark]));
  g.add(merged('CARS_A_GLASS', m.carGlass, [...carBuckets.light.glass, ...carBuckets.mid.glass, ...carBuckets.dark.glass]));

  // Board-formed concrete core on the parking flank (shot list SH-PARK-A-01).
  g.add(merged('CORE_A_STAIR', m.concreteBoard, [box(7, 8, 12, 61.5, 4, -20)]));

  // Podium (structured parking base) + two slab-block massings on it.
  g.add(merged('PODIUM_A', m.concreteLight, [box(76, 3.4, 30, 0, 1.7, -22)]));
  const stucco = [
    // Block 1 ground floor (west/east solid bays + north strip; hero room cut out south-middle)
    box(12, 3.2, 13, -28, 5.0, -22), box(12, 3.2, 13, -6, 5.0, -22), box(10, 3.2, 7, -17, 5.0, -25),
    // Block 1 upper floors
    box(12, 11.8, 13, -28, 12.5, -22), box(12, 11.8, 13, -6, 12.5, -22), box(10, 11.8, 7, -17, 12.5, -25),
    // Block 2 (solid ground + upper)
    box(34, 3.2, 13, 17, 5.0, -22), box(34, 11.8, 13, 17, 12.5, -22),
  ];
  g.add(merged('BLOCKS_A', m.stucco, stucco));
  g.add(merged('ROOF_A_BLOCKS', m.concreteBoard, [
    box(12.6, 0.3, 13.6, -28, 18.55, -22), box(12.6, 0.3, 13.6, -6, 18.55, -22),
    box(10.6, 0.3, 7.6, -17, 18.55, -25), box(34.6, 0.3, 13.6, 17, 18.55, -22),
  ]));
  const balky = [], glz = [];
  for (const y of [7.0, 10.9, 14.8]) {
    balky.push(box(11.6, 0.15, 1.3, -28, y, -14.85), box(11.6, 0.15, 1.3, -6, y, -14.85), box(33.6, 0.15, 1.3, 17, y, -14.85));
    glz.push(box(11.4, 2.4, 0.12, -28, y + 1.35, -15.44), box(11.4, 2.4, 0.12, -6, y + 1.35, -15.44), box(33.4, 2.4, 0.12, 17, y + 1.35, -15.44));
  }
  g.add(merged('BALKONIES_A', m.terrazzo, balky));
  g.add(merged('GLAZING_A', m.glass, glz, { cast: false }));

  // ── HERO_A: 100 m² apartment, podium level, glazing wall to the pool view ──
  const hero = new THREE.Group();
  hero.name = 'HERO_A';
  hero.add(merged('HERO_A_WALLS', m.stucco, [
    box(0.25, 3, 6, -21.875, 4.9, -18.5), box(0.25, 3, 6, -12.125, 4.9, -18.5), box(9.5, 3, 0.25, -17, 4.9, -21.375),
  ]));
  hero.add(merged('HERO_A_GLASS_SOUTH', m.glass, [box(9.5, 2.7, 0.12, -17, 4.85, -15.56)], { cast: false }));
  hero.add(merged('HERO_A_FRAME', m.metalBlack, [box(9.7, 0.15, 0.2, -17, 6.3, -15.56)]));
  hero.add(merged('HERO_A_FLOOR', m.oak, [box(9, 0.06, 5.5, -17, 3.43, -18.5)], { cast: false }));
  // Ceiling slab carries the SLAB_TOP token → dollhouse cutaway opens the hero unit from above.
  hero.add(merged('SLAB_TOP_HERO_A', m.concreteLight, [box(9.9, 0.2, 6.4, -17, 6.5, -18.5)]));
  hero.add(merged('FURN_A_SOFT', m.upholstery, [box(2.2, 0.4, 0.85, -19.6, 3.66, -19.3), box(2.2, 0.5, 0.2, -19.6, 4.11, -19.65)]));
  hero.add(merged('FURN_A_WOOD', m.teak, [box(1.1, 0.32, 0.6, -19.6, 3.62, -17.9), box(1.5, 0.06, 0.85, -15.3, 4.21, -16.9)]));
  hero.add(merged('FURN_A_DARKWOOD', m.ipe, [
    box(0.3, 0.75, 0.3, -15.3, 3.835, -16.9),
    box(0.4, 0.42, 0.4, -16.2, 3.67, -16.4), box(0.4, 0.42, 0.4, -14.4, 3.67, -16.4),
    box(0.42, 0.45, 0.42, -21, 3.685, -16.2),
  ]));
  hero.add(merged('FURN_A_QUARTZ', m.quartz, [
    box(2.3, 0.8, 0.9, -14.2, 3.86, -19.6), box(2.5, 0.08, 1.1, -14.2, 4.3, -19.6),
  ]));
  hero.add(merged('FURN_A_METAL', m.metalBlack, [box(0.36, 0.6, 0.36, -14.8, 3.76, -18.7), box(0.36, 0.6, 0.36, -13.6, 3.76, -18.7)]));
  hero.add(merged('FURN_A_PLANT', m.sage, [new THREE.IcosahedronGeometry(0.5, 0).translate(-21, 4.35, -16.2)]));
  g.add(hero);

  // Landscape: trees, hedges, entry beds.
  const trunks = [], deep = [], mid = [], light = [];
  const treeSpots = [
    [-7.5, 14], [7.5, 14], [-7.5, 26], [7.5, 26], [-7.5, 38], [7.5, 38], [-7.5, 50], [7.5, 50],
    [-40, 17.5], [-30, 17.5], [-20, 17.5], [-10, 17.5], [10, 17.5], [20, 17.5], [30, 17.5], [40, 17.5],
    [-40, -44], [-27, -44], [-14, -44], [-1, -44], [12, -44], [25, -44],
    [-62, -30], [-62, -20], [-62, -10], [64, -42], [64, 0], [64, 12],
    [-56, 44], [58, 44],
  ];
  treeSpots.forEach(([x, z], i) => addTree(trunks, [mid, deep, light][i % 3], x, z, 0.85 + (i % 4) * 0.12, i));
  g.add(merged('LAND_TREES_TRUNKS', m.bark, trunks));
  if (deep.length) g.add(merged('LAND_TREES_CANOPY', m.foliageDeep, deep));
  if (mid.length) g.add(merged('LAND_TREES_CANOPY_MID', m.foliageMid, mid));
  if (light.length) g.add(merged('LAND_TREES_CANOPY_LIGHT', m.foliageLight, light));
  g.add(merged('LAND_HEDGES', m.foliageDeep, [
    box(28, 1.1, 0.8, -18, 0.55, -5.6), box(28, 1.1, 0.8, 18, 0.55, -5.6),
    box(0.8, 1.2, 28, 41.3, 0.6, -20),
    box(20.5, 1.2, 0.8, -14.75, 0.6, 55), box(20.5, 1.2, 0.8, 14.75, 0.6, 55),
  ]));
  g.add(merged('LAND_BEDS', m.soil, [box(6, 0.06, 3, -8, 0.03, 44), box(6, 0.06, 3, 8, 0.03, 44)], { cast: false }));

  // Option-specific annotations.
  g.add(makeLabel('Hero Unit A · Penthouse', 'LABEL_HERO_A', 51.1, 16.5, -16.5));
  g.add(makeLabel('Shared Parking · 96 stalls', 'LABEL_SHARED_PARKING', 58, 6.5, -54));
  g.add(makeLabel('Parking Deck Core', 'LABEL_PARK_CORE', 21, 8.2, -56));
  g.add(makeLabel('Water Treatment PTAR', 'LABEL_PTAR', 132, 4.4, -20.5));
  g.add(makeLabel('Arrival', 'LABEL_ARRIVAL', 0, 3.6, 50));

  return g;
}

/* ═══════════════════════ Option B — townhomes ═══════════════════════ */
export function buildOptionB(m) {
  const g = new THREE.Group();
  g.name = 'PLACEHOLDER_B';

  // Row geometry: 4 rows × 10 units (5 per half-row, central drive at x=0).
  // Unit body 7.0×7.0 m, 2 storeys (6.2 m), attached 2-car garage stub to the south.
  const rowZ = [-56.5, -35, -13.5, 8];           // unit-body centers (z)
  const halfXs = [-36.4, -29.2, -22, -14.8, -7.6, 7.6, 14.8, 22, 29.2, 36.4];
  const heroRow = 2, heroX = 14.8;               // R3 (z -17..-10), right half
  const isHero = (ri, cx) => ri === heroRow && cx === heroX;

  const bodies = [], roofs = [], garages = [], garageDoors = [], soffits = [], unitDoors = [], glz = [], pavers = [];
  rowZ.forEach((rz, ri) => {
    const garageZ = rz + 6.0;                    // garage stub center (5 m deep, south of body: rz+3.5..rz+8.5)
    const apronZ = rz + 9.75;                    // private apron center (2.5 m deep: rz+8.5..rz+11)
    for (const cx of halfXs) {
      if (isHero(ri, cx)) continue;              // hero unit built separately in HERO_B
      bodies.push(box(7, 6.2, 7, cx, 3.1, rz));
      roofs.push(box(7.2, 0.25, 7.2, cx, 6.325, rz));
      garages.push(box(5.6, 3, 5, cx, 1.5, garageZ), box(5.8, 0.2, 5.2, cx, 3.1, garageZ));
      garageDoors.push(box(4.6, 2.4, 0.12, cx, 1.2, garageZ + 2.56));
      soffits.push(box(5.8, 0.25, 0.7, cx, 2.95, garageZ + 2.75));
      unitDoors.push(box(0.95, 2.2, 0.1, cx + 3.05, 1.1, rz + 3.55));
      glz.push(
        box(2.4, 1.4, 0.1, cx, 4.6, rz + 3.55),        // upper south
        box(1.8, 1.5, 0.1, cx - 2.2, 1.6, rz + 3.55),  // ground south
        box(3, 1.7, 0.1, cx, 1.55, rz - 3.55),         // ground north → private patio
        box(1.8, 1.3, 0.1, cx, 4.6, rz - 3.55),        // upper north
      );
      pavers.push(box(4.4, 0.05, 2.5, cx, 0.025, apronZ), box(0.8, 0.05, 5, cx + 3.15, 0.025, rz + 6));
    }
  });
  g.add(merged('ROWS_B', m.stucco, bodies));
  g.add(merged('ROOF_B_ROWS', m.concreteBoard, roofs));
  g.add(merged('GARAGES_B', m.concreteBoard, garages));
  g.add(merged('DOORS_B_GARAGE', m.metalBlack, garageDoors));
  g.add(merged('SOFFITS_B_GARAGE', m.teak, soffits));
  g.add(merged('DOORS_B_UNIT', m.ipe, unitDoors));
  g.add(merged('GLAZING_B', m.glass, glz, { cast: false }));
  g.add(merged('PAVERS_B', m.pavers, pavers, { cast: false }));

  // Roads: central drive (x=0, continuous), three east-west rows roads, amenity loop.
  g.add(merged('ROADS_B', m.asphalt, [
    box(8, 0.05, 136, 0, 0.025, -14),
    box(35.5, 0.05, 6, -22.25, 0.025, -42.5), box(35.5, 0.05, 6, 22.25, 0.025, -42.5),
    box(35.5, 0.05, 6, -22.25, 0.025, -21), box(35.5, 0.05, 6, 22.25, 0.025, -21),
    box(35.5, 0.05, 6, -22.25, 0.025, 0.5), box(35.5, 0.05, 6, 22.25, 0.025, 0.5),
    box(112, 0.06, 6, 0, 0.03, 24),
  ], { cast: false }));

  // A few cars on the aprons for scale.
  const carSpots = [[-29.2, -46.25], [22, -24.75], [-14.8, -3.25], [29.2, 18.25], [14.8, 12.5]];
  const carBuckets = { light: { body: [], glass: [], dark: [] }, mid: { body: [], glass: [], dark: [] } };
  carSpots.forEach(([x, z], i) => {
    const b = i % 2 === 0 ? carBuckets.light : carBuckets.mid;
    addCar(b, x, z, 0, 4.2, 1.8, false);
  });
  g.add(merged('CARS_B_LIGHT', m.carLight, carBuckets.light.body));
  g.add(merged('CARS_B_MID', m.carMid, carBuckets.mid.body));
  g.add(merged('CARS_B_DARK', m.tire, [...carBuckets.light.dark, ...carBuckets.mid.dark]));
  g.add(merged('CARS_B_GLASS', m.carGlass, [...carBuckets.light.glass, ...carBuckets.mid.glass]));

  // ── HERO_B: 100 m² townhome, ground floor open-plan, garage core joined south,
  //    rear glazing to the private patio. ──
  const hero = new THREE.Group();
  hero.name = 'HERO_B';
  const hz = -13.5; // unit body center z (row 3)
  hero.add(merged('HERO_B_FLOOR', m.oak, [box(6.6, 0.1, 6.6, 14.8, 0.05, hz)], { cast: false }));
  hero.add(merged('HERO_B_WALLS', m.stucco, [
    box(0.2, 3, 7, 11.4, 1.5, hz), box(0.2, 3, 7, 18.2, 1.5, hz),          // west / east
    box(2.7, 3, 0.2, 12.65, 1.5, hz + 3.4), box(2.8, 3, 0.2, 17, 1.5, hz + 3.4), // south, 1.6 m garage-passage opening between
  ]));
  hero.add(merged('HERO_B_GLASS_REAR', m.glass, [box(5.6, 2.6, 0.1, 14.8, 1.4, hz - 3.55)], { cast: false }));
  hero.add(merged('HERO_B_UPPER_FLOOR', m.concreteLight, [box(7, 0.2, 7, 14.8, 3.1, hz)]));
  hero.add(merged('HERO_B_UPPER', m.stucco, [box(7, 3, 7, 14.8, 4.7, hz)]));
  hero.add(merged('HERO_B_GLASS_UPPER', m.glass, [box(5.6, 1.4, 0.1, 14.8, 4.6, hz - 3.55)], { cast: false }));
  hero.add(merged('ROOF_HERO_B', m.concreteBoard, [box(7.4, 0.25, 7.4, 14.8, 6.325, hz)]));
  hero.add(merged('HERO_B_GARAGE', m.concreteBoard, [box(5.6, 3, 5, 14.8, 1.5, hz + 6)]));
  hero.add(merged('ROOF_HERO_B_GARAGE', m.concreteBoard, [box(5.8, 0.2, 5.2, 14.8, 3.1, hz + 6)]));
  hero.add(merged('HERO_B_GARAGE_DOOR', m.metalBlack, [box(4.6, 2.4, 0.12, 14.8, 1.2, hz + 8.56)]));
  hero.add(merged('HERO_B_GARAGE_SOFFIT', m.teak, [box(5.8, 0.25, 0.7, 14.8, 2.95, hz + 8.75)]));
  hero.add(merged('HERO_B_APRON', m.pavers, [box(4.4, 0.05, 2.5, 14.8, 0.025, hz + 9.75)], { cast: false }));
  hero.add(merged('FURN_B_QUARTZ', m.quartz, [box(2.2, 0.8, 1, 13, 0.5, hz + 0.7), box(2.4, 0.08, 1.2, 13, 0.94, hz + 0.7)]));
  hero.add(merged('FURN_B_METAL', m.metalBlack, [box(0.36, 0.6, 0.36, 12.5, 0.4, hz + 1.6), box(0.36, 0.6, 0.36, 13.5, 0.4, hz + 1.6)]));
  hero.add(merged('FURN_B_SOFT', m.upholstery, [box(2, 0.7, 0.9, 16.6, 0.45, hz - 2), box(2, 0.5, 0.2, 16.6, 0.9, hz - 2.35)]));
  hero.add(merged('FURN_B_WOOD', m.teak, [box(1, 0.32, 0.55, 15.4, 0.26, hz - 2)]));
  hero.add(merged('FURN_B_PLANT', m.sage, [new THREE.IcosahedronGeometry(0.45, 0).translate(17.6, 0.6, hz - 2.8)]));
  g.add(hero);

  // Landscape.
  const trunks = [], deep = [], mid = [], light = [];
  const treeSpots = [
    [-44, -42.5], [44, -42.5], [-44, -21], [44, -21], [-44, 0.5], [44, 0.5],
    [-30, -64], [-18, -64], [-6, -64], [6, -64], [18, -64], [30, -64],
    [-40, 17.5], [-30, 17.5], [-20, 17.5], [-10, 17.5], [10, 17.5], [20, 17.5], [30, 17.5], [40, 17.5],
    [-62, -40], [-62, -20], [-62, 0], [62, -40], [62, -20], [62, 0],
    [-56, 44], [58, 44],
  ];
  treeSpots.forEach(([x, z], i) => addTree(trunks, [mid, deep, light][i % 3], x, z, 0.85 + (i % 4) * 0.12, i));
  g.add(merged('LAND_TREES_TRUNKS', m.bark, trunks));
  if (deep.length) g.add(merged('LAND_TREES_CANOPY', m.foliageDeep, deep));
  if (mid.length) g.add(merged('LAND_TREES_CANOPY_MID', m.foliageMid, mid));
  if (light.length) g.add(merged('LAND_TREES_CANOPY_LIGHT', m.foliageLight, light));
  g.add(merged('LAND_HEDGES', m.foliageDeep, [
    ...rowZ.flatMap((rz) => [box(0.8, 1.1, 8, -40.9, 0.55, rz), box(0.8, 1.1, 8, 40.9, 0.55, rz)]),
    box(20.5, 1.2, 0.8, -14.75, 0.6, 55), box(20.5, 1.2, 0.8, 14.75, 0.6, 55),
  ]));

  // Option-specific annotations.
  g.add(makeLabel('Townhome Rows · 40 Units', 'LABEL_ROWS', 0, 9, -35));
  g.add(makeLabel('Attached 2-Car Garages', 'LABEL_GARAGES', 26, 5.5, -7.5));
  g.add(makeLabel('Hero Unit B', 'LABEL_HERO_B', 14.8, 8.4, -13.5));
  g.add(makeLabel('Water Treatment PTAR', 'LABEL_PTAR', 36, 4.4, -44.5));
  g.add(makeLabel('Arrival', 'LABEL_ARRIVAL', 0, 3.6, 50));

  return g;
}

/* ═══════════════════════ Shared landscape detail layer ═══════════════════════
   Palms, flowering accents, a raised shrub border on the pool terrace and
   pavilion foundation planting. Positions derive from AMENITY_LAYOUTS so the
   layer sits on clear ground in both GLB and placeholder modes. Every node name
   carries LAND_DETAIL_ → hidden by the Landscape layer toggle. */
export function buildLandscapeDetail(key, m) {
  const L = AMENITY_LAYOUTS[key];
  const g = new THREE.Group();
  g.name = `LAND_DETAIL_${key}`;
  const [px0, pz0, px1, pz1] = L.pool;
  const [dx0, dz0, dx1, dz1] = L.deck;
  const pcx = (px0 + px1) / 2;
  const trunks = [], fronds = [];
  const leafDeep = [], leafMid = [], flowerPink = [], flowerLight = [];
  const shrubsDeep = [], shrubsMid = [], kerbs = [], soils = [];

  // Palms flanking the pool terrace + pavilion forecourt. A uses an explicit
  // list so every trunk stands on lawn (never on the south sidewalk/lane, the
  // PTAR yard, or a rancho roof).
  let palms;
  let accents;
  if (key === 'A') {
    palms = [
      [89.5, -6.45], [125.8, -6.45],       // street lawn flanking the planter border
      [126.8, -19.2],                       // N of rancho 4
      [90.5, -23.0], [131.8, -21.2],        // NW / NE lawn corners
    ];
    accents = [
      [86.8, -6.4], [129.0, -6.4],          // street lawn ends
      [102.5, -21.2], [112.5, -21.2],       // gaps between ranchos 1-2 / 2-3
      [92.8, -19.7], [122.75, -19.6],       // deck N shoulders
      [134.2, -13.2],                       // E lawn beside rancho 4
    ];
  } else {
    palms = [
      [dx0 - 2.3, dz1 + 2.3], [dx1 + 2.3, dz1 + 2.3],
      [dx0 - 3.7, dz1 - 0.2], [dx1 + 3.9, dz1 - 0.6],
      [33.2, 1.6], [70.5, 0.9], [77.6, 5.2], [90.4, 5.0],
      [94.5, 0.5], [100.5, 0.6], [107.5, 0.6], [113.5, 0.6],
    ];
    accents = [
      [dx0 - 1.7, dz1 + 0.9], [dx1 + 1.7, dz1 + 0.9],
      [dx0 - 1.5, dz0 - 1.0], [dx1 + 1.5, dz0 - 1.0],
      [38.0, -5.6], [64.4, -5.4], [69.8, -1.5], [91.0, -3.2], [102.9, -1.0], [115.9, -1.0],
    ];
  }
  palms.forEach(([x, z], i) => addPalm(trunks, fronds, x, z, 0.88 + (i % 4) * 0.08, i));

  // Bougainvillea accents: pool deck shoulders, rancho gaps, pavilion fronts.
  accents.forEach(([x, z], i) => {
    addFloweringShrub(trunks, i % 3 === 0 ? leafMid : leafDeep, i % 2 ? flowerPink : flowerLight, x, z, 0.92 + (i % 3) * 0.14, i + 1);
  });

  // Raised planter border along the +z (foreground) deck edge with mixed shrubs.
  // A: deck edge -7.5, sidewalk ends -5.5 -> border centred -6.4 sits on the
  // 2 m lawn strip between them (was 1.35 in the street when the deck met the kerb).
  const bedW = (dx1 - dx0) - 3.0, bedD = 1.5, bedZ = dz1 + (key === 'A' ? 1.10 : 1.35);
  kerbs.push(box(bedW, 0.24, bedD, pcx, 0.12, bedZ));
  soils.push(box(bedW - 0.3, 0.06, bedD - 0.3, pcx, 0.25, bedZ));
  const nShrubs = Math.max(6, Math.round(bedW / 1.35));
  for (let i = 0; i < nShrubs; i++) {
    const x = pcx - bedW / 2 + ((i + 0.5) * bedW) / nShrubs;
    const s = 0.78 + ((i * 5) % 4) * 0.11;
    const z = bedZ + (((i % 3) - 1) * 0.28);
    addShrub(i % 3 === 1 ? shrubsMid : shrubsDeep, x, z, s, i, 0.26);
    if (i % 4 === 1) {
      const fl = blob(0.2, 0, 1, 0.8, 1);
      fl.translate(x + 0.3, 0.26 + 0.42 * s + 0.32, z + 0.2);
      (i % 8 === 1 ? flowerPink : flowerLight).push(fl);
    }
  }

  // Foundation shrubs along the +z pavilion walls.
  for (const rk of ['gym', 'cow']) {
    const [qx0, qz0, qx1, qz1] = L[rk];
    const n = Math.max(3, Math.round((qx1 - qx0) / 2.4));
    for (let i = 0; i < n; i++) {
      const x = qx0 + ((i + 0.5) * (qx1 - qx0)) / n;
      addShrub(i % 2 ? shrubsMid : shrubsDeep, x, qz1 + 0.85, 0.68 + (i % 3) * 0.1, i + 3);
    }
  }

  const add = (name, mat, geos, opts) => { if (geos.length) g.add(merged(name, mat, geos, opts)); };
  add('LAND_DETAIL_TRUNKS', m.bark, trunks);
  add('LAND_DETAIL_PALMS', m.foliageMid, fronds);
  add('LAND_DETAIL_LEAVES_DEEP', m.foliageDeep, leafDeep);
  add('LAND_DETAIL_LEAVES_MID', m.foliageMid, leafMid);
  add('LAND_DETAIL_FLOWERS_PINK', m.flower, flowerPink);
  add('LAND_DETAIL_FLOWERS_LIGHT', m.flowerLight, flowerLight);
  add('LAND_DETAIL_SHRUBS_DEEP', m.foliageDeep, shrubsDeep);
  add('LAND_DETAIL_SHRUBS_MID', m.foliageMid, shrubsMid);
  add('LAND_DETAIL_BED_KERB', m.concreteLight, kerbs, { cast: false });
  add('LAND_DETAIL_BED_SOIL', m.soil, soils, { cast: false });
  return g;
}

/**
 * Walkable ground heights for first-person mode (terrace/podium presets).
 * Returns the floor height at (x, z) for the given option; eye height is added
 * by the controls (1.65 m). Waypoint-snap style: discrete rectangles, no ramps.
 * @param {'A'|'B'} optionKey
 * @param {number} x
 * @param {number} z
 * @returns {number} ground height in meters
 */
export function groundHeightAt(optionKey, x, z, floor = 0) {
  if (optionKey === 'A' && x >= -38 && x <= 38 && z >= -37 && z <= -7) return 3.4; // podium deck
  if (optionKey === 'B') {
    // Hero B walk map, scene coords. GLB frame: hero empty at master (117.575, 20, 0)
    // (east band R2 bay2 @ 9.2 m pitch, 28-Dec re-lay); glTF mapping (bx, by, bz) ->
    // scene (117.575 + bx, bz, -20 - by). Stair band local x[0.20,1.20], run y[9.40,12.90]
    // climbs -Y: 14 treads x 0.25, tread-14 top 2.80, last riser to UF FFL 3.00.
    // Void local x[0.20,1.20] y[9.40,12.90].
    // R18: floors overlap in plan - the height map is 2D, so the FLOOR STATE lives in
    // controls (set by ramp hysteresis) and is passed in; GF rooms return 0, UF 3.0.
    if (x >= 117.775 && x <= 118.775 && z >= -32.90 && z <= -29.40) {
      return 2.80 * Math.min(1, Math.max(0, (32.90 + z) / 3.50));   // stair ramp
    }
    if (z >= -34.40 && z <= -20.00 && x >= 117.575 && x <= 126.775) {
      return floor === 1 ? 3.0 : 0;
    }
  }
  // pool terrace walk height, per-layout deck rects (AMENITY_LAYOUTS)
  const deck = AMENITY_LAYOUTS[optionKey]?.deck;
  if (deck && x >= deck[0] && x <= deck[2] && z >= deck[1] && z <= deck[3]) return 0.12;
  return 0;
}
