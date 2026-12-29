// Procedural canvas textures (no external assets). Every texture is tileable and
// generated once at startup, shared across placeholder and GLB materials.
// UV convention: all geometry carries UVs already scaled in tile units (world
// position / tile size), so every Texture keeps repeat = (1, 1).
import * as THREE from 'three';

function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Tileable layered value noise in [0,1]; periodic lattice wraps at `size`. */
function fbmField(size, seed, { base = 4, octaves = 4, gain = 0.5 } = {}) {
  const rng = mulberry32(seed);
  const out = new Float32Array(size * size);
  let amp = 1, norm = 0, freq = base;
  for (let o = 0; o < octaves; o++) {
    const n = Math.max(2, freq);
    const lattice = new Float32Array(n * n);
    for (let i = 0; i < lattice.length; i++) lattice[i] = rng();
    for (let y = 0; y < size; y++) {
      const fy = (y / size) * n, y0 = Math.floor(fy), ty = fy - y0;
      const sy = ty * ty * (3 - 2 * ty);
      const ya = (y0 % n) * n, yb = ((y0 + 1) % n) * n;
      for (let x = 0; x < size; x++) {
        const fx = (x / size) * n, x0 = Math.floor(fx), tx = fx - x0;
        const sx = tx * tx * (3 - 2 * tx);
        const xa = x0 % n, xb = (x0 + 1) % n;
        const a = lattice[ya + xa], b = lattice[ya + xb], c = lattice[yb + xa], d = lattice[yb + xb];
        const top = a + (b - a) * sx, bot = c + (d - c) * sx;
        out[y * size + x] += amp * (top + (bot - top) * sy);
      }
    }
    norm += amp; amp *= gain; freq *= 2;
  }
  for (let i = 0; i < out.length; i++) out[i] /= norm;
  return out;
}

const clamp255 = (v) => (v < 0 ? 0 : v > 255 ? 255 : v | 0);

function paint(size, fn) {
  const data = new Uint8ClampedArray(size * size * 4);
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const c = fn(x, y);
      const i = (y * size + x) * 4;
      data[i] = clamp255(c[0]); data[i + 1] = clamp255(c[1]); data[i + 2] = clamp255(c[2]); data[i + 3] = 255;
    }
  }
  return data;
}

function toTexture(data, size, { srgb = true, repeat = 1 } = {}) {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = size;
  const ctx = canvas.getContext('2d');
  ctx.putImageData(new ImageData(data, size, size), 0, 0);
  const tex = new THREE.CanvasTexture(canvas);
  if (srgb) tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(repeat, repeat);
  tex.anisotropy = 4;
  tex.needsUpdate = true;
  return tex;
}

/** Patchy multi-tone field: fbm + per-pixel hash speckle. */
function mix3(a, b, t) { return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; }

function grassTexture() {
  const S = 512;
  const low = fbmField(S, 11, { base: 3, octaves: 3, gain: 0.55 });
  const mid = fbmField(S, 12, { base: 14, octaves: 3, gain: 0.6 });
  const hi = fbmField(S, 13, { base: 56, octaves: 2, gain: 0.6 });
  const rng = mulberry32(14);
  const speck = new Float32Array(S * S);
  for (let i = 0; i < speck.length; i++) speck[i] = rng();
  const dark = [82, 112, 62], light = [142, 164, 102], dry = [160, 152, 108];
  const data = paint(S, (x, y) => {
    const i = y * S + x;
    const t = low[i] * 0.5 + mid[i] * 0.5;
    let c = mix3(dark, light, Math.min(1, Math.max(0, (t - 0.2) / 0.6)));
    if (low[i] > 0.62) c = mix3(c, dry, Math.min(1, (low[i] - 0.62) * 2.2));
    const blade = (hi[i] - 0.5) * 34 + (speck[i] - 0.5) * 26;
    return [c[0] + blade, c[1] + blade * 1.05, c[2] + blade * 0.7];
  });
  return toTexture(data, S);
}

function noiseTexture({ size = 256, seed = 1, base = 8, octaves = 4, colA, colB, speckAmp = 16, lines = null }) {
  const f = fbmField(size, seed, { base, octaves, gain: 0.55 });
  const rng = mulberry32(seed * 7 + 3);
  const speck = new Float32Array(size * size);
  for (let i = 0; i < speck.length; i++) speck[i] = rng() - 0.5;
  const data = paint(size, (x, y) => {
    const i = y * size + x;
    const c = mix3(colA, colB, f[i]);
    let s = speck[i] * speckAmp * 2;
    if (lines) s += lines(x, y, size, f[i]);
    return [c[0] + s, c[1] + s, c[2] + s];
  });
  return toTexture(data, size);
}

function planksTexture({ size = 512, seed = 21, base, dark, seam = [52, 34, 22], planks = 8, grainAmp = 22 }) {
  const grain = fbmField(size, seed, { base: 6, octaves: 4, gain: 0.55 });
  const fine = fbmField(size, seed + 1, { base: 40, octaves: 2, gain: 0.5 });
  const rng = mulberry32(seed + 2);
  const ph = size / planks;
  const tint = Array.from({ length: planks }, () => 0.82 + rng() * 0.36);
  const joint = Array.from({ length: planks }, () => Math.floor(rng() * size));
  const data = paint(size, (x, y) => {
    const row = Math.floor(y / ph);
    const ly = y - row * ph;
    const px = (x + joint[row]) % size;
    const stretch = gain(grain, x, y, size); // elongated along x for wood grain
    const fx = fine[y * size + ((x * 3) % size)] - 0.5;
    const edge = Math.min(ly, ph - ly);
    const endDist = Math.min(px % (size / 2 + 1), size / 2 - (px % (size / 2 + 1)));
    let shade = tint[row] + (stretch - 0.5) * 0.42 + fx * 0.16;
    let c = mix3(dark, base, Math.min(1, Math.max(0, shade)));
    // board seams + staggered butt joints (soft: reads as planks, not tile grout)
    const seamW = 1.2;
    if (edge < seamW || (px % (size / 2 + 1)) < seamW || endDist < seamW) c = mix3(c, seam, 0.66);
    return c;
  });
  return toTexture(data, size);
}
/** Smooth furniture-grade wood grain (no plank seams / butt joints): long streaks
 *  along x, fine fibres and a soft wavy figure. Truly periodic in both axes. */
function grainTexture({ size = 512, seed = 81, base, dark, rings = 8 }) {
  const broad = fbmField(size, seed, { base: 4, octaves: 4, gain: 0.55 });
  const mid = fbmField(size, seed + 1, { base: 10, octaves: 3, gain: 0.55 });
  const fine = fbmField(size, seed + 2, { base: 32, octaves: 2, gain: 0.5 });
  const data = paint(size, (x, y) => {
    const g = broad[((y * 5) % size) * size + x];
    const m = mid[((y * 12) % size) * size + ((x * 2) % size)];
    const f = fine[((y * 8) % size) * size + x];
    const wav = 0.5 + 0.5 * Math.sin((y / size * rings + (m - 0.5) * 2.2) * Math.PI * 2);
    const t = 0.5 + (g - 0.5) * 0.30 + (m - 0.5) * 0.18 + (wav - 0.5) * 0.12 + (f - 0.5) * 0.12;
    return mix3(dark, base, Math.min(1, Math.max(0, t)));
  });
  return toTexture(data, size);
}

// horizontal grain: sample grain with x compressed, y expanded (wraps because field is periodic)
function gain(field, x, y, size) {
  const gx = (x * 2) % size;
  const gy = ((y * 6) + Math.floor(x / size * 2) * 37) % size;
  return field[(gy | 0) * size + (gx | 0)];
}

function pavingTexture() {
  const S = 256, rows = 4, cols = 2;
  const bw = S / cols, bh = S / rows;
  const rng = mulberry32(31);
  const tone = Array.from({ length: rows * cols * 2 }, () => 0.85 + rng() * 0.3);
  const f = fbmField(S, 32, { base: 24, octaves: 3 });
  const data = paint(S, (x, y) => {
    const row = Math.floor(y / bh);
    const ox = (row % 2) * (bw / 2);
    const px = (x + ox) % S;
    const col = Math.floor(px / bw);
    const ly = y - row * bh, lx = px - col * bw;
    const idx = (row * cols + col) % tone.length;
    const n = (f[y * S + x] - 0.5) * 26;
    const t = tone[idx];
    let c = [168 * t + n, 160 * t + n, 148 * t + n];
    const joint = Math.min(lx, bw - lx, ly, bh - ly);
    if (joint < 2.2) c = mix3(c, [116, 108, 96], 0.75);
    return c;
  });
  return toTexture(data, S);
}

function tileTexture({ size = 256, tiles = 2, seed = 41, colA, colB, joint, jointW = 2, speck = 14 }) {
  const rng = mulberry32(seed);
  const tone = Array.from({ length: tiles * tiles }, () => 0.92 + rng() * 0.16);
  const f = fbmField(size, seed + 1, { base: 18, octaves: 3 });
  const tw = size / tiles;
  const data = paint(size, (x, y) => {
    const tx = Math.floor(x / tw), ty = Math.floor(y / tw);
    const lx = x - tx * tw, ly = y - ty * tw;
    const t = tone[(ty * tiles + tx) % tone.length];
    const n = (f[y * size + x] - 0.5) * speck * 2;
    let c = [colA[0] * t + n, colA[1] * t + n, colA[2] * t + n];
    if (joint && Math.min(lx, tw - lx, ly, tw - ly) < jointW) c = mix3(c, joint, 0.8);
    return c;
  });
  return toTexture(data, size);
}

function foliageTexture() {
  const S = 256;
  const a = fbmField(S, 61, { base: 8, octaves: 3, gain: 0.6 });
  const b = fbmField(S, 62, { base: 28, octaves: 2, gain: 0.6 });
  const dark = [34, 74, 40], mid = [78, 120, 58], light = [140, 170, 94];
  const data = paint(S, (x, y) => {
    const i = y * S + x;
    const t = a[i] * 0.55 + b[i] * 0.45;
    let c = t < 0.5 ? mix3(dark, mid, t * 2) : mix3(mid, light, (t - 0.5) * 1.7);
    const leaf = (b[i] - 0.5) * 30;
    return [c[0] + leaf * 0.7, c[1] + leaf, c[2] + leaf * 0.5];
  });
  return toTexture(data, S);
}

function waterNormalTexture() {
  const S = 256;
  const h1 = fbmField(S, 71, { base: 6, octaves: 3, gain: 0.55 });
  const h2 = fbmField(S, 72, { base: 14, octaves: 2, gain: 0.5 });
  const H = new Float32Array(S * S);
  for (let i = 0; i < H.length; i++) H[i] = h1[i] * 0.75 + h2[i] * 0.25;
  const data = new Uint8ClampedArray(S * S * 4);
  const at = (x, y) => H[((y + S) % S) * S + ((x + S) % S)];
  const strength = 9;
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      const dx = (at(x + 1, y) - at(x - 1, y)) * strength;
      const dy = (at(x, y + 1) - at(x, y - 1)) * strength;
      const inv = 1 / Math.hypot(dx, dy, 1);
      const i = (y * S + x) * 4;
      data[i] = clamp255((-dx * inv * 0.5 + 0.5) * 255);
      data[i + 1] = clamp255((-dy * inv * 0.5 + 0.5) * 255);
      data[i + 2] = clamp255((inv * 0.5 + 0.5) * 255);
      data[i + 3] = 255;
    }
  }
  const tex = toTexture(data, S, { srgb: false });
  return tex;
}

let CACHE = null;
/** Lazily build (once) and return the shared procedural texture set. */
export function getTextures() {
  if (CACHE) return CACHE;
  CACHE = {
    grass: grassTexture(),
    stucco: noiseTexture({ seed: 2, base: 10, octaves: 4, colA: [216, 208, 195], colB: [244, 240, 232], speckAmp: 7 }),
    concrete: noiseTexture({ seed: 3, base: 12, octaves: 4, colA: [178, 172, 160], colB: [218, 212, 200], speckAmp: 14 }),
    concreteBoard: noiseTexture({
      seed: 4, base: 12, octaves: 4, colA: [172, 166, 154], colB: [214, 208, 196], speckAmp: 12,
      lines: (x, y, size) => {
        // 4 formwork boards across v with a thin shadow groove + tie dots
        const ly = y % (size / 4);
        const groove = ly < 2 ? -34 : ly === 2 ? 12 : 0;
        const hole = (Math.abs((x % (size / 2)) - size / 4) < 2 && Math.abs(ly - size / 8) < 2) ? -26 : 0;
        return groove + hole;
      },
    }),
    teak: planksTexture({ seed: 21, base: [186, 126, 74], dark: [122, 74, 40], seam: [66, 38, 20] }),
    ipe: planksTexture({ seed: 27, base: [104, 72, 48], dark: [58, 38, 24], seam: [24, 15, 9] }),
    oak: planksTexture({ seed: 33, base: [204, 164, 112], dark: [150, 110, 68], seam: [96, 66, 38], planks: 10, grainAmp: 16 }),
    teakGrain: grainTexture({ seed: 81, base: [190, 132, 80], dark: [142, 96, 56], rings: 7 }),
    ipeGrain: grainTexture({ seed: 85, base: [112, 78, 52], dark: [68, 46, 30], rings: 9 }),
    oakGrain: grainTexture({ seed: 89, base: [204, 164, 112], dark: [156, 116, 74], rings: 8 }),
    pavers: pavingTexture(),
    terrazzo: tileTexture({ seed: 41, tiles: 2, colA: [226, 219, 205], colB: [226, 219, 205], joint: [168, 160, 146], jointW: 2, speck: 10 }),
    roofGravel: noiseTexture({ seed: 51, base: 20, octaves: 3, colA: [102, 96, 86], colB: [158, 150, 136], speckAmp: 30 }),
    asphalt: noiseTexture({ seed: 52, base: 16, octaves: 3, colA: [82, 79, 74], colB: [112, 108, 101], speckAmp: 22 }),
    foliage: foliageTexture(),
    poolTile: tileTexture({ seed: 55, tiles: 8, colA: [112, 198, 194], colB: [112, 198, 194], joint: [86, 160, 160], jointW: 1.4, speck: 8 }),
    waterNormal: waterNormalTexture(),
  };
  return CACHE;
}
