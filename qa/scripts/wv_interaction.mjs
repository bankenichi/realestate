// R18 regression: hero walk interaction — wall raycast collision (slide), door-leaf
// proximity swing, garage sectional fold-up. Deterministic: drives controls.update()
// with fixed dt instead of real-time keys.
import { createRequire } from 'node:module';
const require = createRequire('C:\\Users\\kenic\\AppData\\Local\\Temp\\opencode\\wv_test\\package.json');
const puppeteer = require('puppeteer-core');
const CHROME = 'C:\\Users\\kenic\\AppData\\Local\\Google\\Chrome\\Application\\chrome.exe';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await puppeteer.launch({ executablePath: CHROME, headless: true, args: ['--no-sandbox', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage();
await page.setViewport({ width: 1280, height: 800 });
await page.goto('http://localhost:8123', { waitUntil: 'domcontentloaded', timeout: 120000 });
await page.evaluate(() => window.__showcase.setOption('B'));
await page.waitForFunction(() => window.__showcase.state.contentMode.B === 'glb', { timeout: 60000 });
await sleep(600);
const fails = [];
const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails.push(m); };

const counts = await page.evaluate(() => {
  const it = window.__showcase.controls._inter.B;
  return it ? { walls: it.walls.length, doors: it.doors.length, panels: it.panels.length } : null;
});
ok(counts && counts.walls > 10 && counts.doors >= 8 && counts.panels >= 4, 'interaction sets registered ' + JSON.stringify(counts));

// 1) wall collision: walk west into the party wall; must stop outside its face
const collide = await page.evaluate(() => {
  const s = window.__showcase, c = s.controls;
  c.enterFP(); c.cancelFlight(); c._floor = 0; c._yaw = Math.PI / 2; c._pitch = 0;   // fwd = -x
  s.camera.position.set(102.6, 1.65, -30.0);
  c._keys.add('KeyW');
  for (let i = 0; i < 90; i++) c.update(0.016);
  c._keys.delete('KeyW');
  return s.camera.position.x;
});
// west party wall face at x=101.575; ray margin 0.22 -> must stop just short of it
ok(collide > 101.575 + 0.15 && collide < 102.0, 'wall blocks walk (x ' + collide.toFixed(2) + ' stopped at wall)');

// 2) door swing: stand 1.3 m from HUB_DOOR_ENTRY leaf; rotation must open, then close away
const door = await page.evaluate(() => {
  const s = window.__showcase, c = s.controls;
  const d = c._inter.B.doors.find((x) => /ENTRY(?!_MAIN)/.test(x.obj.name)) || c._inter.B.doors[0];
  s.camera.position.set(d.cx + 1.3, 1.65, d.cz);
  for (let i = 0; i < 90; i++) c.update(0.016);
  const open = Math.abs(d.obj.rotation.y);
  s.camera.position.set(d.cx + 6, 1.65, d.cz);
  for (let i = 0; i < 160; i++) c.update(0.016);
  return { name: d.obj.name, open, closed: Math.abs(d.obj.rotation.y) };
});
ok(door.open > 0.8, 'door swings open near camera (' + door.name + ' ' + door.open.toFixed(2) + ' rad)');
ok(door.closed < 0.1, 'door closes when camera leaves');

// 3) garage sectional fold-up near, closed away
const gar = await page.evaluate(() => {
  const s = window.__showcase, c = s.controls;
  const it = c._inter.B;
  s.camera.position.set(it.gc.x, 1.65, it.gc.z + 1.5);
  for (let i = 0; i < 90; i++) c.update(0.016);
  const open = it.panels[0].position.z;
  s.camera.position.set(it.gc.x + 8, 1.65, it.gc.z + 8);
  for (let i = 0; i < 200; i++) c.update(0.016);
  return { open, closed: it.panels[0].position.z };
});
ok(gar.open > 2.0, 'garage sectional slides up near camera (' + gar.open.toFixed(2) + ' m)');
ok(gar.closed < 0.1, 'garage closes when camera leaves');

await browser.close();
console.log(fails.length ? 'INTERACTION FAIL ' + fails.length : 'INTERACTION ALL PASS');
process.exit(fails.length ? 1 : 0);
