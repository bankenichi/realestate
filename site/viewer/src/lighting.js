// Lighting presets + sun rig, translated from specs/art_direction_spec.json → lighting.webgl_translation.
//
// crisp_daylight : DirectionalLight #FFF3E0 ×3.0 @ 58° elev / 40° azim,
//                  HemisphereLight(sky #A9CBE2, ground #9AA77E) ×0.65,
//                  fog #DCE8F0 d=0.0015, exposure 1.05, ACESFilmic.
// golden_hour    : DirectionalLight #FFA45C ×2.2 @ 18° elev / 115° azim,
//                  HemisphereLight(sky #FFC98A, ground #7A6857) ×0.7,
//                  warm PointLights #FFB870 ×18 (distance-limited) for practicals,
//                  fog #FFE0C0 d=0.0012, exposure 1.05.
//                  (R18-era 1.6 sun / 0.35 hemi / 0.95 exposure rendered near-black;
//                  values re-tuned against headless viewer captures.)
//
// Per the spec's camera_matching note, azimuth is CAMERA-RELATIVE (degrees
// clockwise from the view direction, 0° = sun behind camera): the rig rotates
// with the camera and is never keyed to a fixed site north.
import * as THREE from 'three';
import { createTween } from './presets.js';
import { DEVICE_TIER } from './scene.js';

export const LIGHTING_PRESETS = {
  daylight: {
    key: 'daylight', label: 'Crisp Daylight',
    sunColor: '#FFF3E0', sunIntensity: 3.0, elevationDeg: 58, azimuthDeg: 40,
    hemiSky: '#A9CBE2', hemiGround: '#9AA77E', hemiIntensity: 0.65,  // R18: 0.7 washed joins flat; 0.55 made shaded facades murky
    ambientColor: '#E9F0F4', ambientIntensity: 0.15,
    background: '#A9CBE2', fogColor: '#DCE8F0', fogDensity: 0.0015,
    // 28-Dec: interior practicals on in daylight too (white-warm) — roofed gym in
    // shade read near-black without them (tuned 18/FFB870 vs 16/FFF1E0 in headless shots).
    exposure: 1.05, practicalIntensity: 16, practicalColor: '#FFF1E0',
    // beautification: sky-dome gradient + cloud tint (existing keys above untouched)
    skyTop: '#2E72CE', skyHorizon: '#D9E9F3', cloudOpacity: 0.95,
  },
  golden: {
    key: 'golden', label: 'Golden Hour',
    sunColor: '#FFA45C', sunIntensity: 2.2, elevationDeg: 18, azimuthDeg: 115,  // R18: 11 deg caused shadow acne; user ruling wins
    hemiSky: '#FFC98A', hemiGround: '#7A6857', hemiIntensity: 0.7,
    ambientColor: '#A9B8D0', ambientIntensity: 0.28,
    background: '#F7C79E', fogColor: '#FFE0C0', fogDensity: 0.0012,
    exposure: 1.05, practicalIntensity: 18, practicalColor: '#FFB870',
    skyTop: '#7E78B8', skyHorizon: '#FFD6A8', cloudOpacity: 0.85,
  },
};

const SKY_VERT = /* glsl */`
varying vec3 vDir;
void main() {
  vDir = normalize(position);
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}`;
const SKY_FRAG = /* glsl */`
uniform vec3 uTop;
uniform vec3 uHorizon;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform float uCloud;
uniform float uTime;
varying vec3 vDir;
float hash21(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123); }
float vnoise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x),
             mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x), f.y);
}
float fbm(vec2 p) {
  float v = 0.0, a = 0.5;
  for (int i = 0; i < 4; i++) { v += a * vnoise(p); p = p * 2.03 + vec2(17.1, 9.2); a *= 0.5; }
  return v;
}
void main() {
  vec3 d = normalize(vDir);
  float h = clamp(d.y, 0.0, 1.0);
  vec3 col = mix(uHorizon, uTop, pow(h, 0.44));
  float sd = max(dot(d, normalize(uSunDir)), 0.0);
  // soft clouds drifting slowly on a virtual dome plane
  if (d.y > 0.002) {
    vec2 cuv = d.xz / (d.y + 0.22) * 1.15 + vec2(uTime * 0.0035, uTime * 0.0012);
    float c = fbm(cuv + 0.35 * vec2(fbm(cuv * 0.6 + 3.1), fbm(cuv * 0.6 + 7.7)));
    c = smoothstep(0.48, 0.80, c) * smoothstep(0.0, 0.14, d.y);
    vec3 cloudCol = mix(vec3(0.93, 0.95, 0.98), uSunColor, 0.25 + 0.55 * sd);
    col = mix(col, cloudCol, c * uCloud * 0.82);
  }
  // atmospheric sun halo + disc
  col += uSunColor * (pow(sd, 5.0) * 0.22 + pow(sd, 42.0) * 0.42);
  col += uSunColor * smoothstep(0.9985, 0.9994, sd) * 1.8;
  // blend below the horizon into the horizon haze (invisible ground/sky seam)
  col = mix(col, uHorizon, 1.0 - smoothstep(-0.10, 0.0, d.y));
  gl_FragColor = vec4(col * 1.12, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

// Warm practicals (point lights) under each pavilion / rancho roof, per option
// layout. Layouts have different site coordinates, so a single fixed list left
// B (rear-strip amenities) and A's ranchos/gym/cowork/dog park unlit.
export const PRACTICAL_POSITIONS = {
  A: [
    [97.5, 2.45, -21], [107.5, 2.45, -21], [117.5, 2.45, -21],  // ranchos (28-Dec: shifted N 3 m)
    [133, 3.4, -29.5],  // gym
    [133, 3.4, -42],    // coworking
    [15, 2.6, -46],     // dog park shade sail
  ],
  B: [
    [27.5, 2.45, -5.5], [34.5, 2.45, -5.5], [67.5, 2.45, -5.5], [74.5, 2.45, -5.5],  // ranchos
    [51, 2.2, -2],      // pool deck
    [97, 3.2, -5],      // gym
    [110, 3.2, -5],     // coworking
    [84, 2.6, -0.5],    // dog park
  ],
};
const MAX_PRACTICALS = Math.max(PRACTICAL_POSITIONS.A.length, PRACTICAL_POSITIONS.B.length);

/** Owns the light rig; tweened transitions between presets. */
export class LightingRig {
  /** @param {THREE.Scene} scene @param {THREE.WebGLRenderer} renderer */
  constructor(scene, renderer) {
    this.scene = scene;
    this.renderer = renderer;
    this.current = { ...LIGHTING_PRESETS.daylight };
    this._tween = null;
    this._tmpColor = new THREE.Color();
    // Physical sun angles actually on screen (tweened); `current` holds targets.
    this._elev = this.current.elevationDeg;
    this._azim = this.current.azimuthDeg;
    this._fwd = new THREE.Vector3();
    this._dir = new THREE.Vector3();
    this._skyWhite = new THREE.Color(1, 1, 1);
    this.optionKey = 'A';

    this.sun = new THREE.DirectionalLight(this.current.sunColor, this.current.sunIntensity);
    this.sun.castShadow = true;
    const sc = this.sun.shadow.camera;
    sc.left = -110; sc.right = 110; sc.top = 110; sc.bottom = -110; sc.near = 20; sc.far = 460;
    // R18: 11-deg golden sun stretched a 2048 map ~5x along the light dir -> acne
    // stripes on roofs/walls/grass. 4096 + firmer bias + higher golden elevation.
    // Low-power devices use 2048 to keep the shadow pass cheap.
    const shadowRes = DEVICE_TIER.lowPower ? 2048 : 4096;
    this.sun.shadow.mapSize.set(shadowRes, shadowRes);
    this.sun.shadow.bias = -0.0008;
    this.sun.shadow.normalBias = 0.06;
    this.sunTarget = new THREE.Object3D();
    this.sun.target = this.sunTarget;
    scene.add(this.sun, this.sunTarget);

    this.hemi = new THREE.HemisphereLight(this.current.hemiSky, this.current.hemiGround, this.current.hemiIntensity);
    scene.add(this.hemi);

    this.ambient = new THREE.AmbientLight(this.current.ambientColor, this.current.ambientIntensity);
    scene.add(this.ambient);

    this.practicals = [];
    for (let i = 0; i < MAX_PRACTICALS; i++) {
      const p = new THREE.PointLight(this.current.practicalColor, 0, 16, 2); // distance-limited per spec
      p.userData.active = false;
      scene.add(p);
      this.practicals.push(p);
    }
    this.setOption(this.optionKey);

    scene.fog = new THREE.FogExp2(this.current.fogColor, this.current.fogDensity);
    scene.background = new THREE.Color(this.current.background);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = this.current.exposure;

    // Sky dome: gradient + drifting clouds + sun halo. Drawn first, behind
    // everything (no depth test/write); scene.background stays a plain Color.
    this.skyUniforms = {
      uTop: { value: new THREE.Color(this.current.skyTop) },
      uHorizon: { value: new THREE.Color(this.current.skyHorizon) },
      uSunDir: { value: new THREE.Vector3(0.3, 0.8, 0.4).normalize() },
      uSunColor: { value: new THREE.Color(this.current.sunColor) },
      uCloud: { value: this.current.cloudOpacity },
      uTime: { value: 0 },
    };
    this.sky = new THREE.Mesh(
      new THREE.SphereGeometry(700, 32, 16),
      new THREE.ShaderMaterial({
        uniforms: this.skyUniforms,
        vertexShader: SKY_VERT,
        fragmentShader: SKY_FRAG,
        side: THREE.BackSide,
        depthWrite: false,
        depthTest: false,
        fog: false,
      }),
    );
    this.sky.name = 'SKY_DOME';
    this.sky.renderOrder = -1000;
    this.sky.frustumCulled = false;
    this.sky.matrixAutoUpdate = true;
    scene.add(this.sky);
  }

  /** Move practical lights onto the active option's amenity layout. */
  setOption(key) {
    const table = PRACTICAL_POSITIONS[key] || PRACTICAL_POSITIONS.A;
    this.optionKey = key;
    this.practicals.forEach((p, i) => {
      const pos = table[i];
      p.userData.active = !!pos;
      p.visible = !!pos && p.intensity > 0.01;
      if (pos) p.position.set(pos[0], pos[1], pos[2]);
    });
  }

  /**
   * Switch lighting preset with a ~0.9 s tween (instant when requested).
   * @param {'daylight'|'golden'} key
   * @param {{instant?:boolean}} [opts]
   */
  setPreset(key, { instant = false } = {}) {
    const to = LIGHTING_PRESETS[key];
    if (!to) return;
    this._tween?.cancel();
    // `from` always mirrors the physically rendered state, so interrupting a
    // tween midway starts from what is on screen (not the previous target).
    const from = {
      sunColor: this.sun.color.clone(), sunIntensity: this.sun.intensity,
      elevationDeg: this._elev, azimuthDeg: this._azim,
      hemiSky: this.hemi.color.clone(), hemiGround: this.hemi.groundColor.clone(), hemiIntensity: this.hemi.intensity,
      ambientColor: this.ambient.color.clone(), ambientIntensity: this.ambient.intensity,
      background: this.scene.background.clone(), fogColor: this.scene.fog.color.clone(), fogDensity: this.scene.fog.density,
      exposure: this.renderer.toneMappingExposure, practicalIntensity: this.practicals[0].intensity,
      practicalColor: this.practicals[0].color.clone(),
      skyTop: this.skyUniforms.uTop.value.clone(), skyHorizon: this.skyUniforms.uHorizon.value.clone(),
      cloudOpacity: this.skyUniforms.uCloud.value,
    };
    const toC = {
      sunColor: new THREE.Color(to.sunColor), hemiSky: new THREE.Color(to.hemiSky),
      hemiGround: new THREE.Color(to.hemiGround), ambientColor: new THREE.Color(to.ambientColor),
      practicalColor: new THREE.Color(to.practicalColor),
      background: new THREE.Color(to.background), fogColor: new THREE.Color(to.fogColor),
      skyTop: new THREE.Color(to.skyTop), skyHorizon: new THREE.Color(to.skyHorizon),
    };
    const apply = (k) => {
      const lerp = THREE.MathUtils.lerp;
      this.sun.color.lerpColors(from.sunColor, toC.sunColor, k);
      this.sun.intensity = lerp(from.sunIntensity, to.sunIntensity, k);
      this._elev = lerp(from.elevationDeg, to.elevationDeg, k);
      this._azim = lerp(from.azimuthDeg, to.azimuthDeg, k);
      this.hemi.color.lerpColors(from.hemiSky, toC.hemiSky, k);
      this.hemi.groundColor.lerpColors(from.hemiGround, toC.hemiGround, k);
      this.hemi.intensity = lerp(from.hemiIntensity, to.hemiIntensity, k);
      this.ambient.color.lerpColors(from.ambientColor, toC.ambientColor, k);
      this.ambient.intensity = lerp(from.ambientIntensity, to.ambientIntensity, k);
      this.scene.background.lerpColors(from.background, toC.background, k);
      this.scene.fog.color.lerpColors(from.fogColor, toC.fogColor, k);
      this.scene.fog.density = lerp(from.fogDensity, to.fogDensity, k);
      this.renderer.toneMappingExposure = lerp(from.exposure, to.exposure, k);
      const pi = lerp(from.practicalIntensity, to.practicalIntensity, k);
      this.practicals.forEach((p) => {
        p.color.lerpColors(from.practicalColor, toC.practicalColor, k);
        p.intensity = p.userData.active ? pi : 0;
        // Zero-intensity practicals still cost shader evaluations; hide them.
        p.visible = p.userData.active && pi > 0.01;
      });
      this.skyUniforms.uTop.value.lerpColors(from.skyTop, toC.skyTop, k);
      this.skyUniforms.uHorizon.value.lerpColors(from.skyHorizon, toC.skyHorizon, k);
      this.skyUniforms.uCloud.value = lerp(from.cloudOpacity, to.cloudOpacity, k);
    };
    if (instant) {
      apply(1);
      this.current = { ...to };
    } else {
      this.current = { ...to }; // logical state flips immediately; visuals tween
      this._tween = createTween({
        duration: 900,
        onUpdate: apply,
        onComplete: () => { this._tween = null; apply(1); },
      });
    }
  }

  /**
   * Place the sun relative to the camera's view direction (spec: azimuth is
   * camera-relative, rig rotates with the camera). Call once per frame.
   * @param {THREE.Camera} camera
   * @param {THREE.Vector3} lookPoint point the camera is oriented around/at
   */
  updateSunDirection(camera, lookPoint) {
    const fwd = this._fwd.subVectors(lookPoint, camera.position);
    fwd.y = 0;
    if (fwd.lengthSq() < 1e-6) fwd.set(0, 0, -1);
    fwd.normalize();
    const az = THREE.MathUtils.degToRad(this._azim);
    const el = THREE.MathUtils.degToRad(this._elev);
    // rotate fwd clockwise (from above) by azimuth: RotationY(-az)
    const hx = fwd.x * Math.cos(az) - fwd.z * Math.sin(az);
    const hz = fwd.x * Math.sin(az) + fwd.z * Math.cos(az);
    const dir = this._dir.set(hx * Math.cos(el), Math.sin(el), hz * Math.cos(el));
    this.sun.position.copy(lookPoint).addScaledVector(dir, 200);
    this.sunTarget.position.copy(lookPoint);
    this.sunTarget.updateMatrixWorld();
    // Sky dome rides with the camera; sun glow follows the physical sun dir.
    this.sky.position.copy(camera.position);
    this.skyUniforms.uSunDir.value.copy(dir);
    this.skyUniforms.uSunColor.value.copy(this.sun.color).lerp(this._skyWhite, 0.22);
    this.skyUniforms.uTime.value = performance.now() * 0.001;
  }
}
