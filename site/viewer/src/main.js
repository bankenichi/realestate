// Application entry: builds the scene graph (option roots per the node-naming
// contract), wires UI ↔ controls ↔ lighting ↔ drawers, runs the render loop, and
// handles Phase 5 GLB drop-in (HEAD-check /models/opt_*.glb → load, else placeholder).
import * as THREE from 'three';
import { createViewer, checkModelAvailability, loadGLB, extractPresetAnchors, SITE_BOUNDS } from './scene.js';
import { makeMaterials, buildOptionA, buildOptionB, buildAmenities, buildLandscapeDetail, AMENITY_LAYOUTS, LABEL_SPRITES } from './placeholders.js';
import { enhanceGLB } from './enhance.js';
import { ControlsManager } from './controls.js';
import { resolvePreset } from './presets.js';
import { LightingRig } from './lighting.js';
import { applyInteriorTreatment } from './interior.js';
import * as UI from './ui.js';
import { renderBlueprints } from './blueprints.js';
import { renderCosts, initCostControls } from './costs.js';

const state = {
  option: 'A',
  lighting: 'daylight',
  layers: { roofs: true, landscape: true, furniture: true, labels: true },
  glbAnchors: { A: {}, B: {} },
  contentMode: { A: 'placeholder', B: 'placeholder' },
  glbObjects: { A: null, B: null },
  booted: false,
};

const canvas = document.getElementById('viewport');
const { renderer, scene, camera } = createViewer(canvas);
const SITE_BOUNDS_PH = { ...SITE_BOUNDS }; // placeholder-frame bounds (restored on 404 fallback)
const materials = makeMaterials();

// ── Scene graph: OPT_A / OPT_B roots (naming contract) ─────────────────────
// 28-Dec ruling: ONE shared amenity construction, per-layout positions (AMENITY_LAYOUTS).
// The GLB-baked amenity meshes are hidden in glb mode (applyLayers), so the viewer
// shows exactly one amenity set, seated on each site's layout rects.
const roots = {};
const placeholderNodes = {};
for (const key of ['A', 'B']) {
  const root = new THREE.Group();
  root.name = `OPT_${key}`;
  const ph = key === 'A' ? buildOptionA(materials) : buildOptionB(materials);
  placeholderNodes[key] = ph;
  root.add(ph);
  root.add(buildAmenities(materials, AMENITY_LAYOUTS[key]));
  root.add(buildLandscapeDetail(key, materials));
  // Annotation sprites are shared module singletons; tag each with its option root
  // so the render loop only sizes/draws the active option's pills.
  root.traverse((o) => { if (o.isSprite) o.userData._opt = key; });
  roots[key] = root;
  root.visible = key === 'A';
  scene.add(root);
}

const lighting = new LightingRig(scene, renderer);
lighting.setPreset('daylight', { instant: true });

const controls = new ControlsManager(camera, canvas, {
  onModeChange: (mode) => UI.setModeActive(mode),
  onToast: (msg) => UI.toast(msg),
});

// User grabbing the camera cancels a preset flight (not mode-transition flights).
canvas.addEventListener('pointerdown', () => controls.cancelFlight('preset'));
canvas.addEventListener('wheel', () => controls.cancelFlight('preset'), { passive: true });

// ── Layer visibility (name-token contract) ─────────────────────────────────
const DOLLHOUSE_TOKENS = ['ROOF', 'CEILING', 'SLAB_TOP'];

function applyLayers() {
  const L = state.layers;
  const root = roots[state.option];
  // WV-01: in GLB mode the placeholder group must stay hidden. ensureContent()
  // hides it on a successful load, but this traverse would otherwise re-show it
  // on any layer toggle or option switch — drawing the placeholder scene over
  // the loaded model. Gate re-show on the active content mode.
  const glbMode = state.contentMode[state.option] === 'glb';
  root.traverse((node) => {
    if (node === root) return; // option root visibility is owned by setOption
    const n = node.name;
    let v = true;
    if (glbMode && n.startsWith('PLACEHOLDER_')) v = false;
    // 28-Dec: in glb mode the GLB's baked amenity meshes are hidden — the shared
    // core (per-layout rects) is the single amenity set on screen.
    else if (glbMode && (/^AM_/.test(n) || /^POOL_BASIN_(FLOOR|WALL)/.test(n))) v = false;
    else {
      if (!L.roofs && DOLLHOUSE_TOKENS.some((t) => n.includes(t))) v = false;
      if (v && !L.landscape && n.includes('LAND_')) v = false;
      if (v && !L.furniture && n.includes('FURN_')) v = false;
      if (v && !L.labels && n.includes('LABEL_')) v = false;
    }
    // Layer state is stored, and also written to .visible for non-hero nodes
    // (amenities, landscape detail, merged static meshes, sprites). The floor
    // cut (applyFloorVis) recomputes hero meshes and roof lids from _layerVis,
    // so neither toggle can undo the other.
    node.userData._layerVis = v;
    node.visible = v;
  });
  applyFloorVis(floorMode);
}

// ── Option switching + Phase 5 GLB drop-in ─────────────────────────────────
const SUBTITLES = {
  A: 'Option A · Apartments — 40 × 139.3 m² total private (100.3 interior + 39.0 terrace), 4–5 storeys, shared podium parking',
  B: 'Option B · Condo Townhomes — 40 × 252.8 m² total private (128.7 interior + 67.8 garage + 56.2 exterior), 2 storeys, 2-car garages',
};

// Monotonic request token: every option switch bumps it, so a slow GLB load or
// 404 probe from a previous switch can never apply its UI, camera flight, badge
// or loading-bar teardown on top of the option the user is actually looking at.
let contentSeq = 0;
const glbLoads = { A: null, B: null };

async function ensureContent(key, seq) {
  const url = `./models/opt_${key}.glb`; // contract: opt_A.glb / opt_B.glb (case matters)
  const current = () => seq === contentSeq;
  const hasModel = await checkModelAvailability(url);
  if (!current()) return false;
  if (!hasModel) {
    state.contentMode[key] = 'placeholder';
    if (state.glbObjects[key]) state.glbObjects[key].visible = false;
    Object.assign(SITE_BOUNDS, SITE_BOUNDS_PH);
    controls.setSpawn(null);
    placeholderNodes[key].visible = true;
    UI.setPlaceholderBadge(true);
    UI.setModelBadge(null);
    console.info(`[showcase] Option ${key}: PLACEHOLDER mode — ${url} not found (404). Drop the Phase 5 GLB there to swap in.`);
    return true;
  }
  UI.setLoading(null, 'Loading 3D model…');
  try {
    // One in-flight load per option: switching A→B→A while A is still downloading
    // must join the running load, never start a second copy of the model.
    let obj = state.glbObjects[key];
    if (!obj) {
      if (!glbLoads[key]) {
        glbLoads[key] = loadGLB(url, (pct, note) => {
          if (key === state.option) UI.setLoading(pct, note ?? 'Loading 3D model…');
        });
      }
      const loaded = await glbLoads[key];
      if (!state.glbObjects[key]) {
        // Beautification: PBR/texture upgrade of the flat GLB materials, planar
        // world UVs, and merging of static non-hero meshes (draw-call reduction).
        // Hero meshes, doors/handles and anchors are left untouched.
        try {
          enhanceGLB(loaded, key);
        } catch (e) {
          console.warn(`[showcase] Option ${key}: GLB enhancement skipped —`, e);
        }
        state.glbObjects[key] = loaded;
        controls.collectHeroInteraction(key, loaded); // R18: walls collide, doors animate
        applyInteriorTreatment(key, loaded);          // R55: interior practicals + partition tint
        roots[key].add(loaded);
      }
      obj = state.glbObjects[key];
    }
    if (!current()) {
      // Cache the finished model on its own root without touching the active view.
      // (If this stale request still targets the active option — re-click during
      // boot — keep the model visible for the newer request that follows.)
      obj.visible = state.option === key;
      placeholderNodes[key].visible = false;
      state.contentMode[key] = 'glb';
      state.glbAnchors[key] = extractPresetAnchors(obj);
      return false;
    }
    obj.visible = true;
    placeholderNodes[key].visible = false;
    state.contentMode[key] = 'glb';
    state.glbAnchors[key] = extractPresetAnchors(obj);
    // GLB content lives in master-site coords: refit FP bounds + spawn to the model.
    const box = new THREE.Box3().setFromObject(obj);
    SITE_BOUNDS.minX = box.min.x - 2; SITE_BOUNDS.maxX = box.max.x + 2;
    SITE_BOUNDS.minZ = box.min.z - 2; SITE_BOUNDS.maxZ = box.max.z + 2;
    // R51 ruling: walk spawn = FP_SPAWN table (inside the unit front door); the GLB
    // FPSpawn anchor (street-side) dropped the user outside / in the great room.
    controls.setSpawn(null);
    UI.setPlaceholderBadge(false);
    UI.setModelBadge(`GLB · OPT_${key}`);
    console.info(`[showcase] Option ${key}: GLB mode — ${url}; ${Object.keys(state.glbAnchors[key]).length} PRESET_* anchor(s) found.`);
    return true;
  } catch (err) {
    glbLoads[key] = null; // allow a later retry
    console.warn(`[showcase] Option ${key}: GLB load failed — falling back to placeholder.`, err);
    if (current()) {
      state.contentMode[key] = 'placeholder';
      placeholderNodes[key].visible = true;
      UI.setPlaceholderBadge(true);
      UI.toast('Model load failed — showing the placeholder scene.');
    }
    return current();
  } finally {
    if (current()) UI.setLoading(null, '');
  }
}

async function setOption(key, { instant = false } = {}) {
  if (state.booted && key === state.option) return;
  const seq = ++contentSeq;
  state.option = key;
  // 28-Dec: center the context plane on the active plot (B 0..196 x -96.6..0,
  // A 0..150 x -80..0) - one origin-centered plane stranded both blocks in a corner.
  const gr = scene.getObjectByName('GROUND');
  if (gr) gr.position.set(key === 'B' ? 98 : 75, -0.08, key === 'B' ? -48.3 : -40);
  roots.A.visible = key === 'A';
  roots.B.visible = key === 'B';
  controls.setOption(key);
  lighting.setOption(key);
  UI.setOptionActive(key);
  UI.setSubtitle(SUBTITLES[key]);
  const ok = await ensureContent(key, seq);
  if (!ok || seq !== contentSeq) return; // superseded by a newer option switch
  UI.setLoading(null, ''); // cached / placeholder paths never show the bar
  applyLayers();
  applyFloorVis(floorMode);
  flyToPreset('AerialMasterplan', instant);
  if (UI.isDrawerOpen('blueprint-drawer')) renderBlueprints(key);
  state.booted = true;
}

function flyToPreset(id, instant = false) {
  const preset = resolvePreset(state.option, id, state.glbAnchors[state.option]);
  // Portrait phones have a much narrower horizontal field of view, so distant
  // exterior presets cropped the site; step the camera back along the same view
  // axis (interior presets and desktop/landscape captures are untouched).
  const aspect = camera.aspect || 1.6;
  if (aspect < 1) {
    const dist = preset.position.distanceTo(preset.target);
    if (dist > 18) {
      const k = Math.min(2.1, Math.max(1, 0.9 / aspect));
      preset.position.sub(preset.target).multiplyScalar(k).add(preset.target);
    }
  }
  UI.setPresetActive(id);
  controls.exitFPInstant();
  if (instant) {
    camera.position.copy(preset.position);
    controls.orbit.target.copy(preset.target);
    camera.lookAt(preset.target);
    controls.orbit.update();
    return;
  }
  controls.flyTo(preset.position, preset.target, 1200);
}

// ── Floor-layer toggle: GF top / UF top / both ───────────────────────────────
// Isolates the hero unit by world bbox: UF-layer = meshes starting at/above the
// mid-slab (min z >= 2.70); roof = ROOF-token names or min z >= 5.5. GF top hides
// roof + UF; UF top hides roof only. Flies a top-down camera over the hero.
let floorMode = 'both';
function heroMeshes(key) {
  const root = state.contentMode[key] === 'glb' ? state.glbObjects[key] : placeholderNodes[key];
  if (!root) return [];
  let hero = null;
  root.traverse((o) => { if (!hero && o.name === 'HERO_' + key) hero = o; });
  if (!hero) return [];
  const out = [];
  out.base = hero.getWorldPosition(new THREE.Vector3()).y;
  hero.traverse((o) => {
    if (o.type !== 'Mesh') return;
    if (!o.userData._bb) o.userData._bb = new THREE.Box3().setFromObject(o);
    if (!o.userData._floorRole) o.userData._floorRole = classifyFloor(o, out.base);
    out.push(o);
  });
  return out;
}

/**
 * Floor-cut role of a hero mesh:
 *  'roof' = roof slab, parapet, soffit, ceiling (either storey) — cut away in both
 *           GF and UF isolate views (name tokens first: HUB_CEILING_G sits at
 *           2.68–2.70 m and HUB_CEILING_U at 5.68–5.70 m, so pure height tests
 *           left both ceilings on screen and the GF/UF buttons looked broken).
 *  'uf'   = upper-floor only (min height >= 2.70 m above the hero base).
 *  'gf'   = ground-floor / shared geometry (spans GF, or sits on the slab).
 */
function classifyFloor(o, base) {
  const n = o.name || '';
  if (/ROOF|CEILING|SOFFIT|SLAB_TOP/.test(n)) return 'roof';
  const hy = o.userData._bb.min.y - base;
  if (hy >= 5.9) return 'roof';
  // ceiling-mounted light fittings (B downlights at 2.56–2.60 m) ride the ceiling
  if (hy >= 2.5 && /(^|_)(LMP|LIGHT)/.test(n)) return 'roof';
  // 2.69 not 2.70: HUB_SLAB_MID sits at 2.70 m, but the B plinth offset (+0.06)
  // makes (base + 2.70) - base evaluate to 2.6999998 in float32/64.
  if (hy >= 2.69) return 'uf';
  return 'gf';
}

/** Site-level roof lids over the hero cell (A's BLK1_ROOF_HERO lives outside HERO_A). */
function rootOf(key) {
  return state.contentMode[key] === 'glb' ? state.glbObjects[key] : placeholderNodes[key];
}
function heroRoofLids(root, hs) {
  if (!root) return [];
  const unit = heroUnitBox(hs);
  if (unit.isEmpty()) return [];
  const lids = [];
  root.traverse((o) => {
    if (o.type !== 'Mesh' || o.userData._floorRole) return;   // skip hero meshes (classified)
    if (!/ROOF|CEILING|SLAB_TOP/.test(o.name)) return;
    if (!o.userData._bb) o.userData._bb = new THREE.Box3().setFromObject(o);
    const bb = o.userData._bb;
    // horizontal overlap > 0.1 m with the hero envelope, and above the hero floor
    const ox = Math.min(bb.max.x, unit.max.x) - Math.max(bb.min.x, unit.min.x);
    const oz = Math.min(bb.max.z, unit.max.z) - Math.max(bb.min.z, unit.min.z);
    if (ox > 0.1 && oz > 0.1 && bb.max.y > unit.min.y + 1.5) {
      o.userData._heroLid = true;
      lids.push(o);
    }
  });
  return lids;
}

function applyFloorVis(mode) {
  floorMode = mode;
  const hs = heroMeshes(state.option);
  for (const o of hs) {
    const role = o.userData._floorRole;
    const floorOk = mode === 'both' || (mode === 'uf' ? role !== 'roof' : role === 'gf');
    o.visible = (o.userData._layerVis !== false) && floorOk;
  }
  // Hero A: the block-roof lid closes the penthouse cell from the master site.
  const lids = heroRoofLids(rootOf(state.option), hs);
  for (const o of lids) {
    if (o.userData._layerVis === false) continue;
    o.visible = mode === 'both';
  }
}

/** Centre of the hero unit envelope (ignores site apron/decoration children). */
function heroUnitBox(hs) {
  const bb = new THREE.Box3();
  for (const o of hs) {
    if (/^HUB_(SITE|BG|STO)_/.test(o.name) || /^HUA_(SITE|ENTRY)_/.test(o.name)) continue;
    if (!/_?(WALL|PARTITION|SLAB|FLOOR|CEILING|ROOF)/.test(o.name)) continue;
    bb.union(o.userData._bb);
  }
  if (bb.isEmpty()) for (const o of hs) bb.union(o.userData._bb);
  return bb;
}
function applyFloorLayer(mode) {
  applyFloorVis(mode);
  const meshes = heroMeshes(state.option);
  if (!meshes.length) return;
  const bb = heroUnitBox(meshes);
  if (bb.isEmpty()) return;
  const cx = (bb.min.x + bb.max.x) / 2, cz = (bb.min.z + bb.max.z) / 2;
  const base = typeof meshes.base === 'number' ? meshes.base : bb.min.y;
  if (mode === 'both') {
    // Restoring the whole unit re-shows the roof lid; the camera was still perched
    // above it (blank slab). Pull back to an elevated 3/4 overview of the unit.
    const size = Math.max(bb.max.x - bb.min.x, bb.max.z - bb.min.z, 8);
    controls.exitFPInstant();
    controls.flyTo(
      new THREE.Vector3(cx + size * 0.95, base + size * 0.62, cz + size * 1.25),
      new THREE.Vector3(cx, base + size * 0.18, cz),
      1100,
    );
    return;
  }
  // Frame the whole unit at the current aspect ratio, plus room for wall height.
  const fov = THREE.MathUtils.degToRad(camera.fov);
  const aspect = camera.aspect || 1.6;
  const span = Math.max(bb.max.z - bb.min.z, (bb.max.x - bb.min.x) / aspect);
  const dist = (span * 0.5) / Math.tan(fov / 2) * 1.16 + 3.2;
  // Pivot the orbit on the unit's own height (penthouse A is 12 m up), keeping the
  // same camera-to-target offset that the verified top-down cut views used.
  const targetY = base + 1.2;
  controls.exitFPInstant();
  controls.flyTo(
    new THREE.Vector3(cx, dist - 1.2 + targetY, cz + 0.6),
    new THREE.Vector3(cx, targetY, cz),
    1100,
  );
}
function setFloorLayerUI(mode) {
  document.querySelectorAll('#floor-layer button').forEach((x) => x.classList.toggle('active', x.dataset.floor === mode));
}
/** Walk mode always walks the full unit: a GF/UF cut would hide the other storey
 *  (slab, partitions, top treads) while FP still climbs the stair into it. */
function ensureFullUnitForWalk() {
  if (floorMode === 'both') return;
  applyFloorVis('both');
  setFloorLayerUI('both');
}
document.querySelectorAll('#floor-layer button').forEach((b) => b.addEventListener('click', () => {
  setFloorLayerUI(b.dataset.floor);
  applyFloorLayer(b.dataset.floor);
}));

function setLighting(key) {
  if (!key || key === state.lighting) return;
  state.lighting = key;
  lighting.setPreset(key);
  UI.setLightingActive(key);
}

// ── UI wiring ───────────────────────────────────────────────────────────────
UI.init({
  onOption: (key) => setOption(key),
  onMode: (mode) => {
    if (mode === 'fp') { ensureFullUnitForWalk(); controls.enterFP(); } else controls.exitFP();
  },
  onFpToggle: () => {
    if (controls.mode !== 'fp') ensureFullUnitForWalk();
    controls.toggleFP();
  },
  onLighting: (key) => setLighting(key),
  onPreset: (id) => flyToPreset(id),
  onLayers: (layers) => {
    Object.assign(state.layers, layers);
    applyLayers();
  },
  onDrawerOpen: (id) => {
    if (id === 'blueprint-drawer') renderBlueprints(state.option);
    if (id === 'cost-drawer') renderCosts();
  },
});
initCostControls();

// ── Render loop + FPS meter ────────────────────────────────────────────────
const clock = new THREE.Clock();
let frames = 0;
let fpsAccum = 0;
let loggedCalls = false;

// ── Annotation sprites: constant on-screen size, distance-aware visibility ──
// World-size sprites with sizeAttenuation balloon at pedestrian distance (a
// near camera made the pool pill dominate the frame). Beyond LABEL_REF_DIST the
// base world size stands (aerial pills unchanged); nearer than that the sprite
// shrinks proportionally so the pill keeps a constant pixel size.
// Low-angle views additionally fade far-away pills (they read as overlapping
// clusters floating over unrelated roofs from ground level); aerial views keep
// every pill. Layer state (state.layers.labels / _layerVis) is applied here too,
// since the floor cut only writes hero-mesh visibility after applyLayers().
const LABEL_REF_DIST = 34;
const LABEL_LOW_ALT = 35;      // camera height at/below which far pills fade out
const LABEL_FADE_NEAR = 36;    // full opacity up to this distance in low views
const LABEL_FADE_FAR = 60;     // fully transparent from this distance in low views
const _labelPos = new THREE.Vector3();
function updateLabels() {
  const cam = camera.position;
  const low = cam.y <= LABEL_LOW_ALT;
  // Walk mode: pills have depthTest off, so from inside a unit they float through
  // walls and clutter the first-person view — hide them while walking.
  const fp = controls.mode === 'fp';
  for (const spr of LABEL_SPRITES) {
    const d = cam.distanceTo(spr.getWorldPosition(_labelPos));
    let op = 1;
    if (fp) op = 0;
    else if (low) op = THREE.MathUtils.clamp((LABEL_FADE_FAR - d) / (LABEL_FADE_FAR - LABEL_FADE_NEAR), 0, 1);
    const layerOk = state.layers.labels && spr.userData._layerVis !== false;
    if (spr.userData._opt !== state.option || !layerOk) op = 0;
    if (op <= 0.02) { spr.visible = false; continue; }
    spr.visible = true;
    spr.material.opacity = op;
    const f = Math.min(1, d / LABEL_REF_DIST);
    const b = spr.userData.baseScale;
    spr.scale.set(b.x * f, b.y * f, 1);
  }
}

// ── Render-cost governors (beautification pass, ~30 fps target) ─────────────
// Interior practicals only matter near a unit: beyond this distance they cost
// per-fragment shading everywhere and light nothing visible.
const INT_LIGHT_RANGE = 55;
const intLights = { A: [], B: [] };
function gatherInteriorLights(key) {
  const list = [];
  const obj = state.glbObjects[key];
  if (obj) obj.traverse((o) => { if (o.isPointLight && /^INT_LIGHT_/.test(o.name)) list.push(o); });
  intLights[key] = list;
  return list;
}
// Slow water ripple: scroll the shared normal map (affects placeholder + GLB water).
const waterNormalTex = materials.water ? materials.water.normalMap : null;
// Adaptive resolution: if a device sits below ~24 fps after warm-up, step the
// pixel ratio down (never below 1.0) until it recovers. One-way and gentle so
// it never oscillates.
let elapsed = 0;
let adaptLast = 0;
let adaptFrames = 0;
let adaptPR = renderer.getPixelRatio();
function adaptResolution(nowMs) {
  if (elapsed < 3.5 || document.hidden) { adaptLast = nowMs; adaptFrames = 0; return; }
  adaptFrames += 1;
  const span = nowMs - adaptLast;
  if (span < 1500) return;
  const fps = (adaptFrames * 1000) / span;
  adaptLast = nowMs;
  adaptFrames = 0;
  if (fps < 24 && adaptPR > 1.05) {
    adaptPR = Math.max(1, adaptPR - 0.25);
    renderer.setPixelRatio(adaptPR);
  }
}

function loop() {
  requestAnimationFrame(loop);
  const dt = Math.min(clock.getDelta(), 0.1);
  elapsed += dt;
  controls.update(dt);
  lighting.updateSunDirection(camera, controls.currentLookPoint());
  updateLabels();
  // Distance-cull interior point lights for the active option.
  const lights = intLights[state.option];
  const activeLights = lights.length ? lights : gatherInteriorLights(state.option);
  for (const l of activeLights) l.visible = camera.position.distanceTo(l.position) < INT_LIGHT_RANGE;
  if (waterNormalTex) {
    waterNormalTex.offset.x += dt * 0.016;
    waterNormalTex.offset.y += dt * 0.011;
  }
  // Depth precision: orbit/aerial views span 100-300 m, where a 0.1 m near
  // plane gives ~2 cm depth resolution and the 2 cm roof-gravel layer z-fights
  // with the concrete roof cap (pale patches flickering in flybys). Walk mode
  // keeps 0.1 m so close walls/doors are not clipped.
  const wantNear = controls.mode === 'fp' ? 0.1 : 0.5;
  if (camera.near !== wantNear) { camera.near = wantNear; camera.updateProjectionMatrix(); }
  renderer.render(scene, camera);
  adaptResolution(performance.now());
  frames += 1;
  fpsAccum += dt;
  if (fpsAccum >= 0.5) {
    UI.setFps(Math.round(frames / fpsAccum));
    frames = 0;
    fpsAccum = 0;
  }
  if (!loggedCalls) {
    loggedCalls = true;
    console.info(`[showcase] first frame drawn — ${renderer.info.render.calls} draw calls, ${renderer.info.render.triangles} triangles.`);
  }
}

// ── Boot ────────────────────────────────────────────────────────────────────
UI.setLightingActive('daylight');
UI.setSubtitle(SUBTITLES.A);
setOption('A', { instant: true });
loop();

// Optional deep links from the showcase site: ?option=B and/or ?preset=PoolRanchos
try {
  const q = new URLSearchParams(location.search);
  const qOpt = (q.get('option') || '').toUpperCase();
  const qPreset = q.get('preset') || '';
  if (qOpt === 'B') {
    setOption('B', { instant: true }).then(() => { if (qPreset) flyToPreset(qPreset); });
  } else if (qPreset) {
    flyToPreset(qPreset);
  }
} catch (e) { /* ignore malformed query strings */ }

// Handy for automated self-tests / debugging from the console.
window.__showcase = {
  state, scene, camera, renderer, controls, lighting, setOption, flyToPreset, applyLayers,
  applyFloorVis, applyFloorLayer, setLighting, renderBlueprints,
};
