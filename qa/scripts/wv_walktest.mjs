// R5 walkthrough test: GLB drop-in (both options), PRESET anchors, FP keyboard walk,
// on-screen touch stick + touch look, console hygiene. Run with serve.js on :8123.
import { createRequire } from 'node:module';
import { writeFileSync } from 'node:fs';
const require = createRequire('C:\\Users\\kenic\\AppData\\Local\\Temp\\opencode\\wv_test\\package.json');
const puppeteer = require('puppeteer-core');
const CHROME = 'C:\\Users\\kenic\\AppData\\Local\\Google\\Chrome\\Application\\chrome.exe';
const OUT = 'C:\\Users\\kenic\\AppData\\Local\\Temp\\opencode';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const browser = await puppeteer.launch({
  executablePath: CHROME,
  headless: true,
  args: ['--no-sandbox', '--enable-unsafe-swiftshader'],
});
const fails = [];
const ok = (cond, msg) => { console.log((cond ? 'PASS ' : 'FAIL ') + msg); if (!cond) fails.push(msg); };

// ── page 1: desktop keyboard walk + GLB + presets
const page = await browser.newPage();
const errors = [];
page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
page.on('pageerror', (e) => errors.push(String(e)));
await page.setViewport({ width: 1280, height: 800, deviceScaleFactor: 1 });
// networkidle0 never fires reliably on this page (2nd page starved the single-threaded
// static server; 2026-12-28): gate readiness on the app state instead (waitForFunction below).
await page.goto('http://localhost:8123', { waitUntil: 'domcontentloaded', timeout: 120000 });
await page.waitForSelector('#btn-costs');
await page.waitForFunction(() => window.__showcase && window.__showcase.state.contentMode.A === 'glb', { timeout: 90000 });
const NEED = ['AerialMasterplan', 'PoolRanchos', 'DogPark', 'Gym', 'Coworking', 'HeroInterior', 'ParkingFlow'];
const anchA = await page.evaluate((need) => need.every((i) => i in window.__showcase.state.glbAnchors.A), NEED);
ok(anchA, 'option A GLB mode with the 7 mandated PRESET anchors');
await sleep(800);
writeFileSync(OUT + '\\walktest_a_glb.png', await page.screenshot({ type: 'png' }));

await page.evaluate(() => window.__showcase.setOption('B'));
await page.waitForFunction(() => window.__showcase.state.contentMode.B === 'glb', { timeout: 90000 });
const anchB = await page.evaluate((need) => need.every((i) => i in window.__showcase.state.glbAnchors.B), NEED);
ok(anchB, 'option B GLB mode with the 7 mandated PRESET anchors');
await sleep(800);
writeFileSync(OUT + '\\walktest_b_glb.png', await page.screenshot({ type: 'png' }));

// keyboard FP walk on B
await page.evaluate(() => window.__showcase.controls.enterFP());
await sleep(1000);
const p0 = await page.evaluate(() => window.__showcase.camera.position.toArray());
await page.keyboard.down('KeyW');
await sleep(700);
await page.keyboard.up('KeyW');
const p1 = await page.evaluate(() => window.__showcase.camera.position.toArray());
const moved = Math.hypot(p1[0] - p0[0], p1[2] - p0[2]);
ok(moved > 1.0, 'FP keyboard walk moves camera (' + moved.toFixed(2) + ' m)');
writeFileSync(OUT + '\\walktest_fp_kb.png', await page.screenshot({ type: 'png' }));

// presets land on GLB anchors (instant)
const presetCheck = await page.evaluate(() => {
  const ids = Object.keys(window.__showcase.state.glbAnchors.B);
  const res = {};
  for (const id of ids) {
    window.__showcase.flyToPreset(id, true);
    const c = window.__showcase.camera.position;
    const a = window.__showcase.state.glbAnchors.B[id];
    res[id] = c.distanceTo(a.position) < 0.05 && window.__showcase.controls.orbit.target.distanceTo(a.target) < 0.05;
  }
  return res;
});
ok(Object.values(presetCheck).every(Boolean), 'all presets land on B GLB anchors (pos+target)');

// ── page 2: touch (on-screen stick + look)
const page2 = await browser.newPage();
await page2.setViewport({ width: 900, height: 700, deviceScaleFactor: 1, hasTouch: true, isMobile: true });
await page2.goto('http://localhost:8123', { waitUntil: 'domcontentloaded', timeout: 120000 });
await page2.waitForFunction(() => window.__showcase && window.__showcase.state.contentMode.A === 'glb', { timeout: 90000 });
await page2.evaluate(() => window.__showcase.controls.enterFP());
await sleep(1000);
const t0 = await page2.evaluate(() => window.__showcase.camera.position.toArray());
// headless Chrome CDP touch emulation delivers points at (0,0) regardless of
// dispatchTouchEvent coordinates (verified 2026-12-28); drive the same handler
// path with synthetic pointerType=touch PointerEvents instead.
const tev = (type, x, y) => page2.evaluate(([type, x, y]) => {
  const el = window.__showcase.controls.dom;
  const target = type === 'pointerdown' ? el : window;
  target.dispatchEvent(new PointerEvent(type, { pointerType: 'touch', pointerId: 7, clientX: x, clientY: y, bubbles: true, isPrimary: true }));
}, [type, x, y]);
await tev('pointerdown', 250, 500);
for (let i = 1; i <= 8; i++) { await tev('pointermove', 250, 500 - i * 6); await sleep(40); }
await sleep(300);
const stickVisible = await page2.evaluate(() => !document.getElementById('touch-stick').hidden);
await tev('pointerup', 250, 452);
const t1 = await page2.evaluate(() => window.__showcase.camera.position.toArray());
const tmoved = Math.hypot(t1[0] - t0[0], t1[2] - t0[2]);
ok(stickVisible, 'on-screen stick visible during touch drag');
ok(tmoved > 0.8, 'touch stick walks camera (' + tmoved.toFixed(2) + ' m)');
const y0 = await page2.evaluate(() => window.__showcase.controls._yaw);
await tev('pointerdown', 700, 350);
for (let i = 1; i <= 6; i++) { await tev('pointermove', 700 + i * 12, 350); await sleep(30); }
await tev('pointerup', 772, 350);
const y1 = await page2.evaluate(() => window.__showcase.controls._yaw);
ok(Math.abs(y1 - y0) > 0.05, 'touch look changes yaw (' + (y1 - y0).toFixed(3) + ' rad)');
writeFileSync(OUT + '\\walktest_touch.png', await page2.screenshot({ type: 'png' }));

const realErrors = errors.filter((e) => !/404|Failed to load resource/.test(e));
ok(realErrors.length === 0, 'no unexpected console errors (' + realErrors.slice(0, 3).join(' | ') + ')');
await browser.close();
console.log(fails.length ? 'WALKTEST FAIL ' + fails.length : 'WALKTEST ALL PASS');
process.exit(fails.length ? 1 : 0);
