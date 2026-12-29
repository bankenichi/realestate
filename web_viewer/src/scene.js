// Renderer, scene, camera, ground plane, and GLB loading plumbing (Phase 5 ready).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { makeMaterials } from './placeholders.js';
import { getTextures } from './textures.js';

export const SITE_BOUNDS = { minX: -85, maxX: 85, minZ: -95, maxZ: 60 };

/** Coarse device tier: phones/tablets and low-core laptops get a lighter render budget. */
function detectDeviceTier() {
  const coarse = typeof matchMedia === 'function' && matchMedia('(pointer: coarse)').matches;
  const cores = (typeof navigator !== 'undefined' && navigator.hardwareConcurrency) || 8;
  const mem = (typeof navigator !== 'undefined' && navigator.deviceMemory) || 8;
  const lowPower = coarse || cores <= 4 || mem <= 4;
  return { lowPower, maxPixelRatio: lowPower ? 1.5 : 2 };
}
export const DEVICE_TIER = detectDeviceTier();

/**
 * Create the WebGL viewer: renderer (ACESFilmic, PCFSoft shadows), scene, camera and
 * the shared grass ground plane. Tone mapping/fog/exposure are owned by lighting.js.
 * @param {HTMLCanvasElement} canvas
 * @returns {{renderer:THREE.WebGLRenderer, scene:THREE.Scene, camera:THREE.PerspectiveCamera, resize:()=>void}}
 */
export function createViewer(canvas) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, DEVICE_TIER.maxPixelRatio));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(45, 1, 0.1, 900);
  camera.position.set(0, 98, 92);
  camera.rotation.order = 'YXZ'; // FP mode sets yaw/pitch directly

  // Large textured context lawn: UVs scaled in tile units (6 m per tile) and the
  // plane sized well past the fog so the site sits in an open landscape, not a
  // green square. Material is dedicated to the ground (name kept for probes).
  const m = makeMaterials();
  const groundTex = getTextures().grass;
  const GROUND_SIZE = 1800, GROUND_TILE = 6;
  const gg = new THREE.PlaneGeometry(GROUND_SIZE, GROUND_SIZE);
  const uv = gg.attributes.uv;
  const rep = GROUND_SIZE / GROUND_TILE;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * rep, uv.getY(i) * rep);
  const groundMat = new THREE.MeshStandardMaterial({
    map: groundTex, color: '#e4e6d4', roughness: 0.96, metalness: 0,
  });
  groundMat.name = 'M_GROUND_CONTEXT';
  const ground = new THREE.Mesh(gg, groundMat);
  ground.name = 'GROUND';
  ground.rotation.x = -Math.PI / 2;
  // R18: sit the context plane BELOW the site terrain (coplanar at y=0 caused
  // z-fight + golden-hour shadow acne) and keep it out of the shadow pass.
  ground.position.set(98, -0.08, -40);
  ground.receiveShadow = false;
  ground.castShadow = false;
  scene.add(ground);

  const resize = () => {
    const w = canvas.clientWidth || window.innerWidth;
    const h = canvas.clientHeight || window.innerHeight;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  };
  window.addEventListener('resize', resize);
  resize();

  return { renderer, scene, camera, resize };
}

/**
 * HEAD-check whether a real GLB exists for an option (Phase 5 drop-in).
 * @param {string} url e.g. '/models/opt_A.glb'
 * @returns {Promise<boolean>} true when the server answers 200
 */
export async function checkModelAvailability(url) {
  try {
    const res = await fetch(url, { method: 'HEAD' });
    return res.ok;
  } catch {
    return false; // offline / server without HEAD support → placeholder
  }
}

/**
 * GLTFLoader factory wired to the vendored DRACO decoder.
 * @returns {GLTFLoader}
 */
export function createGLTFLoader() {
  const draco = new DRACOLoader();
  draco.setDecoderPath('vendor/three/examples/jsm/libs/draco/');
  const loader = new GLTFLoader();
  loader.setDRACOLoader(draco);
  return loader;
}

/**
 * Load a GLB with progress reporting.
 * @param {string} url
 * @param {(pct:number|null, note:string)=>void} onProgress
 * @returns {Promise<THREE.Group>} the loaded gltf scene, ready to add under an option root
 */
export function loadGLB(url, onProgress) {
  const loader = createGLTFLoader();
  return new Promise((resolve, reject) => {
    loader.load(
      url,
      (gltf) => {
        onProgress(null, 'done');
        gltf.scene.traverse((o) => {
          if (o.isMesh) {
            o.castShadow = true;
            o.receiveShadow = true;
          }
        });
        resolve(gltf.scene);
      },
      (xhr) => {
        if (xhr.lengthComputable && xhr.total > 0) {
          onProgress((xhr.loaded / xhr.total) * 100, `Loading ${(xhr.loaded / 1048576).toFixed(1)} MB`);
        } else {
          onProgress(null, 'Loading model…');
        }
      },
      (err) => reject(err),
    );
  });
}

/**
 * Scan a loaded object graph for PRESET_* anchor empties (node-naming contract).
 * Anchor world position = camera position; optional child empty named
 * PRESET_<id>_TARGET = look-at target; otherwise the target defaults to the
 * graph's bounding-box center at y = 2.
 * @param {THREE.Object3D} root
 * @returns {Object<string, {position:THREE.Vector3, target:THREE.Vector3}>}
 */
export function extractPresetAnchors(root) {
  const anchors = {};
  root.updateMatrixWorld(true);
  const presetNodes = {};
  root.traverse((o) => {
    if (o.name.startsWith('PRESET_')) {
      const id = o.name.slice('PRESET_'.length);
      if (id.endsWith('_TARGET')) return; // handled as a target child
      presetNodes[id] = o;
    }
  });
  const box = new THREE.Box3().setFromObject(root);
  const fallbackTarget = box.isEmpty()
    ? new THREE.Vector3(0, 2, 0)
    : box.getCenter(new THREE.Vector3()).setY(2);
  for (const [id, node] of Object.entries(presetNodes)) {
    const targetChild = node.children.find((c) => c.name === `PRESET_${id}_TARGET`);
    anchors[id] = {
      position: node.getWorldPosition(new THREE.Vector3()),
      target: targetChild
        ? targetChild.getWorldPosition(new THREE.Vector3())
        : fallbackTarget.clone(),
    };
  }
  return anchors;
}
