// R17 viewer regression: hero-B stair climb (walk height map), floor-layer toggle
// (GF/UF top views), and anchor sanity (HeroInterior inside hero, FPSpawn on plot).
// Run with serve.js on :8123 after a fresh opt_b.glb export.
import { createRequire } from 'node:module';
const require = createRequire('C:\\Users\\kenic\\AppData\\Local\\Temp\\opencode\\wv_test\\package.json');
const puppeteer = require('puppeteer-core');
const CHROME = 'C:\\Users\\kenic\\AppData\\Local\\Google\\Chrome\\Application\\chrome.exe';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const browser = await puppeteer.launch({
  executablePath: CHROME,
  headless: true,
  args: ['--no-sandbox', '--enable-unsafe-swiftshader'],
});
const fails = [];
const ok = (cond, msg) => { console.log((cond ? 'PASS ' : 'FAIL ') + msg); if (!cond) fails.push(msg); };

const page = await browser.newPage();
await page.setViewport({ width: 1280, height: 800 });
await page.goto('http://localhost:8123', { waitUntil: 'domcontentloaded' });
await page.evaluate(() => window.__showcase.setOption('B'));
await page.waitForFunction(() => window.__showcase.state.contentMode.B === 'glb', { timeout: 30000 });
await sleep(600);

// ── anchors sanity
const anch = await page.evaluate(() => {
  const a = window.__showcase.state.glbAnchors.B;
  const hi = a.HeroInterior.position;
  const sp = a.FPSpawn.position;
  return {
    hiInHero: hi.x > 100 && hi.x < 110 && hi.z > -35 && hi.z < -19,
    spOnPlot: sp.x > 0 && sp.x < 160 && sp.z > -70 && sp.z < -11,
  };
});
ok(anch.hiInHero, 'HeroInterior anchor inside hero unit footprint');
ok(anch.spOnPlot, 'FPSpawn anchor on plot (not off-terrain)');

// ── stair climb: stand at stair approach, face +z (climb direction), hold W
await page.evaluate(() => {
  const c = window.__showcase.controls;
  c.enterFP();
  c._yaw = Math.PI; c._pitch = 0;
  window.__showcase.camera.position.set(102.0, 1.65, -33.1);
});
await sleep(1500); // let the eye-height damp settle before the baseline read
const y0 = await page.evaluate(() => window.__showcase.camera.position.y);
// Position-stepped climb: headless rAF dt spikes make key-walk distance unreliable.
await page.evaluate(() => window.__showcase.camera.position.set(102.0, 1.65, -31.2));
await sleep(900);
const yMid = await page.evaluate(() => window.__showcase.camera.position.y);
await page.evaluate(() => window.__showcase.camera.position.set(102.0, 1.65, -29.2));
await sleep(900);
const yTop = await page.evaluate(() => window.__showcase.camera.position.y);
ok(y0 < 2.0, 'stair approach eye at GF (' + y0.toFixed(2) + ')');
ok(yMid > 2.5 && yMid < 3.6, 'mid-ramp eye climbs (' + yMid.toFixed(2) + ')');
ok(yTop > 4.2, 'top of stair eye at UF (' + yTop.toFixed(2) + ')');

// ── floor-layer toggle
const vis = await page.evaluate(() => {
  const root = window.__showcase.state.glbObjects.B;
  let hero = null;
  root.traverse((o) => { if (!hero && o.name === 'HERO_B') hero = o; });
  const scan = () => {
    let ufVisible = 0, roofVisible = 0, gfVisible = 0, total = 0;
    hero.traverse((o) => {
      if (o.type !== 'Mesh' || !o.userData._bb) return;
      total++;
      const roof = /ROOF/.test(o.name) || o.userData._bb.min.y >= 5.9;
      const uf = o.userData._bb.min.y >= 2.70;
      if (!o.visible) return;
      if (roof) roofVisible++; else if (uf) ufVisible++; else gfVisible++;
    });
    return { total, ufVisible, roofVisible, gfVisible };
  };
  const click = (f) => document.querySelector('#floor-layer button[data-floor="' + f + '"]').click();
  click('gf'); const gf = scan();
  click('uf'); const uf = scan();
  click('both'); const both = scan();
  return { gf, uf, both };
});
ok(vis.gf.gfVisible > 0 && vis.gf.ufVisible === 0 && vis.gf.roofVisible === 0,
  'GF top: GF meshes visible, UF+roof hidden (' + JSON.stringify(vis.gf) + ')');
ok(vis.uf.ufVisible > 0 && vis.uf.roofVisible === 0,
  'UF top: UF meshes visible, roof hidden (' + JSON.stringify(vis.uf) + ')');
ok(vis.both.ufVisible > 0 && vis.both.gfVisible > 0 && vis.both.roofVisible > 0,
  'Both: everything restored (' + JSON.stringify(vis.both) + ')');

await browser.close();
console.log(fails.length ? 'STAIRS_TOGGLE FAIL ' + fails.length : 'STAIRS_TOGGLE ALL PASS');
process.exit(fails.length ? 1 : 0);