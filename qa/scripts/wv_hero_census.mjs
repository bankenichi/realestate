// One-off diagnostic: census hero-B meshes in the loaded GLB by name prefix and
// world-bbox min-z bucket, plus how many objects named HERO_B exist in the tree.
import { createRequire } from 'node:module';
const require = createRequire('C:\\Users\\kenic\\AppData\\Local\\Temp\\opencode\\wv_test\\package.json');
const puppeteer = require('puppeteer-core');
const CHROME = 'C:\\Users\\kenic\\AppData\\Local\\Google\\Chrome\\Application\\chrome.exe';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await puppeteer.launch({ executablePath: CHROME, headless: true, args: ['--no-sandbox', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage();
await page.goto('http://localhost:8123', { waitUntil: 'domcontentloaded', timeout: 120000 });
await page.evaluate(() => window.__showcase.setOption('B'));
await page.waitForFunction(() => window.__showcase.state.contentMode.B === 'glb', { timeout: 30000 });
await sleep(500);
const out = await page.evaluate(() => {
  const THREE = window.__showcase.scene.constructor; // not used; use Box3 via objects' own? fallback:
  const root = window.__showcase.state.glbObjects.B;
  const heroes = [];
  window.__showcase.scene.traverse((o) => { if (o.name === 'HERO_B') heroes.push(o.name + ':' + o.type); });
  let hero = null;
  root.traverse((o) => { if (!hero && o.name === 'HERO_B') hero = o; });
  const buckets = {};
  let total = 0;
  hero.traverse((o) => {
    if (o.type !== 'Mesh') return;
    total++;
    // world bbox via object matrix + geometry bounding box corners
    o.updateWorldMatrix(true, false);
    const g = o.geometry;
    if (!g.boundingBox) g.computeBoundingBox();
    let zmin = Infinity;
    const v = { x: 0, y: 0, z: 0 };
    const m = o.matrixWorld;
    for (const c of [[g.boundingBox.min.x, g.boundingBox.min.y, g.boundingBox.min.z],
                     [g.boundingBox.max.x, g.boundingBox.max.y, g.boundingBox.min.z]]) {
      const e = [c[0], c[1], c[2], 1];
      const wx = m.elements[0] * e[0] + m.elements[4] * e[1] + m.elements[8] * e[2] + m.elements[12];
      const wy = m.elements[1] * e[0] + m.elements[5] * e[1] + m.elements[9] * e[2] + m.elements[13];
      const wz = m.elements[2] * e[0] + m.elements[6] * e[1] + m.elements[10] * e[2] + m.elements[14];
      if (wz < zmin) zmin = wz;
    }
    const p = o.name.split('_')[0] + '_' + (o.name.split('_')[1] || '');
    const b = zmin >= 5.5 ? 'roof' : zmin >= 2.7 ? 'uf' : 'gf';
    buckets[b] = (buckets[b] || 0) + 1;
  });
  return { heroes, total, buckets };
});
console.log('CENSUS', JSON.stringify(out));
await browser.close();