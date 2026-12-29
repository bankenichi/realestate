// Viewer-side GLB beautification + performance pass (no Blender rebuild needed):
//  - upgrades the shipped flat-colour GLB materials to textured PBR materials
//    (shared instances per material name, procedural textures from textures.js);
//  - merges the static non-hero site geometry into one mesh per material
//    (cuts ~1-2k draw calls per option down to a few dozen) while preserving
//    the layer/dollhouse name tokens (ROOF/CEILING/SLAB_TOP stay on roof merges,
//    AM_* / POOL_BASIN_* / LAND_* / FURN_* / LABEL_* meshes are left untouched);
//  - generates world-space planar UVs (GLB exports carry only POSITION+NORMAL).
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { getTextures } from './textures.js';

const TILE_RX = /ROOF|CEILING|SLAB_TOP/g;
const safeToken = (s) => s.replace(TILE_RX, 'RF').replace(/[^A-Za-z0-9_]/g, '_');

/** Non-hero GLB material table (names come from the master .blend export). */
const SITE_SPECS = {
  M_STUCCO: { map: 'stucco', tile: 2.6, color: '#ffffff', roughness: 0.92, metalness: 0.0 },
  M_CONCRETE: { map: 'concrete', tile: 3.2, color: '#ffffff', roughness: 0.86, metalness: 0.0 },
  M_CONC_DARK: { map: 'concrete', tile: 3.2, color: '#b9b2a6', roughness: 0.86, metalness: 0.0 },
  M_TEAK: { map: 'teakGrain', tile: 1.2, color: '#ffffff', roughness: 0.62, metalness: 0.0 },
  M_WOOD_DARK: { map: 'ipeGrain', tile: 1.2, color: '#ffffff', roughness: 0.62, metalness: 0.0 },
  M_IPE: { map: 'ipeGrain', tile: 1.2, color: '#ffffff', roughness: 0.62, metalness: 0.0 },
  M_GLASS: { color: '#d6e8e2', roughness: 0.05, metalness: 0.15, transparent: true, opacity: 0.3, depthWrite: false },
  M_WATER: {
    color: '#66cfc4', roughness: 0.06, metalness: 0.08, transparent: true, opacity: 0.64, depthWrite: false,
    normalMap: 'waterNormal', tile: 5, normalScale: 0.6,
  },
  M_POOL_BASIN: { map: 'poolTile', tile: 3.0, color: '#ffffff', roughness: 0.45, metalness: 0.0 },
  M_GRASS: { map: 'grass', tile: 5.0, color: '#ffffff', roughness: 0.95, metalness: 0.0 },
  M_FOLIAGE: { map: 'foliage', tile: 2.2, color: '#ffffff', roughness: 0.85, metalness: 0.0 },
  M_FOLIAGE2: { map: 'foliage', tile: 2.2, color: '#eef5d8', roughness: 0.85, metalness: 0.0 },
  M_HEDGE: { map: 'foliage', tile: 1.8, color: '#e4eed2', roughness: 0.9, metalness: 0.0 },
  M_PAVING: { map: 'pavers', tile: 3.0, color: '#ffffff', roughness: 0.88, metalness: 0.0 },
  M_ASPHALT: { map: 'asphalt', tile: 5.0, color: '#ffffff', roughness: 0.95, metalness: 0.0 },
  M_ROOF_GRAVEL: { map: 'roofGravel', tile: 2.4, color: '#ffffff', roughness: 0.95, metalness: 0.0 },
  M_METAL_DARK: { color: '#2b2b2e', roughness: 0.45, metalness: 0.65 },
  M_METAL_MID: { color: '#84888c', roughness: 0.38, metalness: 0.72 },
  M_REVEAL: { map: 'concrete', tile: 3.2, color: '#8f887c', roughness: 0.86, metalness: 0.0 },
  M_WHITE_LINE: { color: '#e9e4d8', roughness: 0.8, metalness: 0.0 },
  M_ACCENT_AMBER: { color: '#c75d1e', roughness: 0.55, metalness: 0.0 },
  M_ACCENT_TEAL: { color: '#1a8f80', roughness: 0.5, metalness: 0.0 },
  M_GARAGE_DOOR: { map: 'concrete', tile: 3.2, color: '#e8e2d6', roughness: 0.6, metalness: 0.2 },
  M_POOL_BASIN_FLOOR: { map: 'poolTile', tile: 3.0, color: '#ffffff', roughness: 0.45, metalness: 0.0 },
  M_POOL_BASIN_WALL: { map: 'poolTile', tile: 3.0, color: '#ffffff', roughness: 0.45, metalness: 0.0 },
  ContextGround: { map: 'grass', tile: 5.0, color: '#ffffff', roughness: 0.95, metalness: 0.0 },
};

/** Hero-unit interior material table (upgraded in place; UVs attached where mapped). */
const HERO_SPECS = {
  'Interior Oak Floor': { map: 'oak', tile: 1.8, color: '#ffffff', roughness: 0.5, metalness: 0.0 },
  'Wood Teak Warm': { map: 'teakGrain', tile: 1.1, color: '#ffffff', roughness: 0.55, metalness: 0.0 },
  'Wood Ipe Dark Accent': { map: 'ipeGrain', tile: 1.1, color: '#ffffff', roughness: 0.55, metalness: 0.0 },
  'Stucco Warm White': { map: 'stucco', tile: 2.6, color: '#ffffff', roughness: 0.92, metalness: 0.0 },
  'Stucco Interior Greige': { map: 'stucco', tile: 2.6, color: '#e2d8c8', roughness: 0.92, metalness: 0.0 },
  'Stucco Interior Warm Greige': { map: 'stucco', tile: 2.6, color: '#ddd0bd', roughness: 0.92, metalness: 0.0 },
  'Concrete Light': { map: 'concrete', tile: 3.0, color: '#f1ede4', roughness: 0.82, metalness: 0.0 },
  'Concrete Board-Formed': { map: 'concreteBoard', tile: 2.8, color: '#ffffff', roughness: 0.85, metalness: 0.0 },
  'Terrazzo Deck': { map: 'terrazzo', tile: 2.2, color: '#ffffff', roughness: 0.5, metalness: 0.0 },
  Pavers: { map: 'pavers', tile: 2.0, color: '#ffffff', roughness: 0.86, metalness: 0.0 },
  'Pavers Sand Grey': { map: 'pavers', tile: 2.0, color: '#f0e8dc', roughness: 0.86, metalness: 0.0 },
  'Grass Lawn': { map: 'grass', tile: 4.0, color: '#ffffff', roughness: 0.95, metalness: 0.0 },
  'Glass Clear Green': { color: '#d6e9e3', roughness: 0.05, metalness: 0.12, transparent: true, opacity: 0.26, depthWrite: false },
  'Glass Bronze Tint': { color: '#9b7651', roughness: 0.06, metalness: 0.25, transparent: true, opacity: 0.42, depthWrite: false },
  'Dark Glass Cooktop': { color: '#15181b', roughness: 0.12, metalness: 0.35 },
  Mirror: { color: '#dfe9ec', roughness: 0.04, metalness: 1.0 },
  'Mirror Silver': { color: '#dfe9ec', roughness: 0.04, metalness: 1.0 },
  'Appliance Steel': { color: '#c8ccd0', roughness: 0.28, metalness: 0.85 },
  'Metal Dark Bronze': { color: '#3a2f26', roughness: 0.42, metalness: 0.78 },
  'Metal Matte Black': { color: '#232323', roughness: 0.5, metalness: 0.5 },
  'Lamp Emit Warm': { color: '#ffe2b4', roughness: 0.5, metalness: 0.0, emissive: '#ffc27a', emissiveIntensity: 2.4 },
  'Car Body Silver': { color: '#c3c8cc', roughness: 0.3, metalness: 0.55 },
  'Car Body Deep Blue': { color: '#24406e', roughness: 0.3, metalness: 0.55 },
  'TV Screen Off': { color: '#0d1012', roughness: 0.15, metalness: 0.2 },
  'Screen Black': { color: '#0d1012', roughness: 0.15, metalness: 0.2 },
};

const matCache = new Map();

function buildMaterial(name, spec) {
  const tex = getTextures();
  const params = {
    color: spec.color || '#ffffff',
    roughness: spec.roughness ?? 0.8,
    metalness: spec.metalness ?? 0.0,
    side: THREE.DoubleSide,
  };
  if (spec.map) {
    params.map = tex[spec.map];
    if (spec.color && spec.color !== '#ffffff') params.color = spec.color;
  }
  if (spec.normalMap) {
    params.normalMap = tex[spec.normalMap];
    params.normalScale = new THREE.Vector2(spec.normalScale ?? 0.5, spec.normalScale ?? 0.5);
  }
  if (spec.transparent) {
    params.transparent = true;
    params.opacity = spec.opacity ?? 0.3;
    params.depthWrite = spec.depthWrite !== false;
  }
  if (spec.emissive) {
    params.emissive = new THREE.Color(spec.emissive);
    params.emissiveIntensity = spec.emissiveIntensity ?? 1;
  }
  const mat = new THREE.MeshStandardMaterial(params);
  mat.name = name;
  return mat;
}

/** Shared upgraded material for a GLB material name, or null when no spec exists. */
function upgradedMaterial(name, orig) {
  const key = name || (orig && orig.name) || '';
  const spec = SITE_SPECS[key] || HERO_SPECS[key];
  if (!spec) return null;
  let m = matCache.get(key);
  if (!m) {
    m = buildMaterial(key, spec);
    m.userData.tile = spec.tile || 3.0;
    m.userData.hasUV = !!spec.map || !!spec.normalMap;
    matCache.set(key, m);
  }
  return m;
}

/** Planar world-space UVs from vertex positions + normals (in tile units). */
function writePlanarUV(pos, nrm, uv, tile, count) {
  const inv = 1 / tile;
  for (let i = 0; i < count; i++) {
    const x = pos[i * 3], y = pos[i * 3 + 1], z = pos[i * 3 + 2];
    const ax = Math.abs(nrm[i * 3]), ay = Math.abs(nrm[i * 3 + 1]), az = Math.abs(nrm[i * 3 + 2]);
    if (ay >= ax && ay >= az) { uv[i * 2] = x * inv; uv[i * 2 + 1] = z * inv; }
    else if (ax >= az) { uv[i * 2] = z * inv; uv[i * 2 + 1] = y * inv; }
    else { uv[i * 2] = x * inv; uv[i * 2 + 1] = y * inv; }
  }
}

/** Add planar UVs to an untextured geometry (hero meshes): clones & returns it. */
function withPlanarUV(geo, tile) {
  if (geo.attributes.uv) return geo;
  const g = geo.clone();
  const pos = g.attributes.position, nrm = g.attributes.normal;
  if (!pos || !nrm) return geo;
  const uv = new Float32Array(pos.count * 2);
  writePlanarUV(pos.array, nrm.array, uv, tile, pos.count);
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  return g;
}

/**
 * Upgrade materials and merge static site geometry of a loaded GLB scene.
 * Must run before the root is added to the option root (root world = identity).
 * @param {THREE.Object3D} root gltf.scene
 * @param {'A'|'B'} key
 * @returns {{merged:number, mergedFrom:number, kept:number}}
 */
export function enhanceGLB(root, key) {
  // Hero subtree: interiors keep individual meshes (doors/leaves/handles animate,
  // floor cut classifies per mesh).
  const heroSet = new Set();
  let heroObj = null;
  root.traverse((o) => { if (o.name === `HERO_${key}`) heroObj = o; });
  if (heroObj) heroObj.traverse((o) => heroSet.add(o));
  root.updateMatrixWorld(true);

  const buckets = new Map();
  const consumed = new Set(); // source meshes actually baked into a merged bucket
  let kept = 0;
  const meshes = [];
  root.traverse((o) => { if (o.isMesh) meshes.push(o); });

  for (const mesh of meshes) {
    const matName = Array.isArray(mesh.material) ? '' : (mesh.material?.name || '');
    const up = upgradedMaterial(matName, mesh.material);
    const inHero = heroSet.has(mesh);
    if (inHero) {
      if (up) {
        mesh.material = up;
        if (up.userData.hasUV && mesh.geometry && !mesh.geometry.attributes.uv) {
          mesh.geometry = withPlanarUV(mesh.geometry, up.userData.tile);
        }
        if (up.transparent) mesh.castShadow = false;
      }
      kept++;
      continue;
    }
    const n = mesh.name || '';
    const excluded = /^AM_/.test(n) || /^POOL_BASIN_(FLOOR|WALL)/.test(n)
      || n.includes('LAND_') || n.includes('FURN_') || n.includes('LABEL_') || n.startsWith('PLACEHOLDER_')
      || Array.isArray(mesh.material) || !up || !mesh.geometry;
    if (excluded) {
      if (up) {
        mesh.material = up;
        if (up.userData.hasUV && mesh.geometry && !mesh.geometry.attributes.uv) {
          mesh.geometry = withPlanarUV(mesh.geometry, up.userData.tile);
        }
        if (up.transparent) mesh.castShadow = false;
      }
      kept++;
      continue;
    }
    // Bucket: material + roof token bucket. Layer tokens on the source name are
    // preserved by routing roof-token meshes into a dedicated ROOF_MERGED_* mesh.
    const isRoof = /ROOF|CEILING|SLAB_TOP/.test(n);
    const bkey = `${isRoof ? 'ROOF' : 'SOLID'}|${matName}`;
    let b = buckets.get(bkey);
    if (!b) { b = { isRoof, matName, mat: up, geos: [] }; buckets.set(bkey, b); }
    const g = new THREE.BufferGeometry();
    const pos = mesh.geometry.attributes.position, nrm = mesh.geometry.attributes.normal;
    if (!pos || !nrm) { kept++; continue; }
    const P = new Float32Array(pos.count * 3), N = new Float32Array(nrm.count * 3), U = new Float32Array(pos.count * 2);
    const v = new THREE.Vector3();
    for (let i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i).applyMatrix4(mesh.matrixWorld);
      P[i * 3] = v.x; P[i * 3 + 1] = v.y; P[i * 3 + 2] = v.z;
    }
    // normals: rotation part only (normalise the upper 3x3)
    const nm = new THREE.Matrix3().getNormalMatrix(mesh.matrixWorld);
    for (let i = 0; i < nrm.count; i++) {
      v.fromBufferAttribute(nrm, i).applyMatrix3(nm).normalize();
      N[i * 3] = v.x; N[i * 3 + 1] = v.y; N[i * 3 + 2] = v.z;
    }
    writePlanarUV(P, N, U, b.mat.userData.tile, pos.count);
    g.setAttribute('position', new THREE.BufferAttribute(P, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(N, 3));
    g.setAttribute('uv', new THREE.BufferAttribute(U, 2));
    if (mesh.geometry.index) {
      g.setIndex(new THREE.BufferAttribute(mesh.geometry.index.array.slice(), 1));
    } else {
      const idx = pos.count > 65535 ? new Uint32Array(pos.count) : new Uint16Array(pos.count);
      for (let i = 0; i < pos.count; i++) idx[i] = i;
      g.setIndex(new THREE.BufferAttribute(idx, 1));
    }
    b.geos.push(g);
    consumed.add(mesh);
  }

  // Merge + swap into the scene graph.
  const mergedGroup = new THREE.Group();
  mergedGroup.name = `STATIC_MERGED_${key}`;
  let mergedCount = 0, mergedFrom = 0;
  for (const b of buckets.values()) {
    if (b.geos.length < 2) {
      // Single mesh bucket: rebuild it as a plain mesh (keeps the upgraded material / UVs).
      const g = b.geos[0];
      if (!g) continue;
      const m = new THREE.Mesh(g, b.mat);
      m.name = `${b.isRoof ? 'ROOF_MERGED' : 'MERGED'}_${key}_${safeToken(b.matName)}_0`;
      m.castShadow = !b.mat.transparent; m.receiveShadow = true;
      mergedGroup.add(m); mergedCount++; mergedFrom++;
      continue;
    }
    const geo = mergeGeometries(b.geos, false);
    if (!geo) { // extremely defensive fallback: keep meshes unmerged
      kept += b.geos.length;
      b.geos.forEach((g) => g.dispose());
      continue;
    }
    const m = new THREE.Mesh(geo, b.mat);
    m.name = `${b.isRoof ? 'ROOF_MERGED' : 'MERGED'}_${key}_${safeToken(b.matName)}`;
    m.castShadow = !b.mat.transparent; m.receiveShadow = true;
    mergedGroup.add(m);
    mergedCount++; mergedFrom += b.geos.length;
    b.geos.forEach((g) => g.dispose());
  }
  // Remove only the source meshes that were actually baked into merged buckets
  // (excluded / ungradeable / degenerate meshes stay where they are).
  for (const mesh of consumed) {
    if (mesh.parent) mesh.parent.remove(mesh);
    mesh.geometry?.dispose();
  }
  root.add(mergedGroup);
  return { merged: mergedCount, mergedFrom, kept };
}
