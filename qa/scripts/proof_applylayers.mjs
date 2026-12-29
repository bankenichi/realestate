// QA proof (READ-ONLY on web_viewer): applyLayers() re-shows PLACEHOLDER_* groups
// that ensureContent() hides once a real GLB is loaded (Phase 5 drop-in mode).
//
// Method: reproduce the exact state ensureContent('A') leaves after a successful
// GLB load (contentMode.A='glb', PLACEHOLDER_A.visible=false), then invoke the
// identical call chain the UI layer-toggle uses (UI.onLayers → applyLayers(),
// main.js:157-160) and the tail of setOption() (main.js:126). Observe visibility.
//
// Run: server on :8123 first (node scripts/serve.js 8123, cwd web_viewer).
// Exit 0 = bug confirmed; exit 2 = not reproduced.
import { createRequire } from 'node:module';
const require = createRequire('C:\\Users\\kenic\\AppData\\Local\\Temp\\opencode\\wv_test\\package.json');
const puppeteer = require('puppeteer-core');

const CHROME = 'C:\\Users\\kenic\\AppData\\Local\\Google\\Chrome\\Application\\chrome.exe';
const URL = 'http://localhost:8123';

const browser = await puppeteer.launch({
  executablePath: CHROME,
  headless: true,
  args: ['--no-sandbox', '--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--ignore-gpu-blocklist'],
  defaultViewport: { width: 1600, height: 900 },
});
const page = await browser.newPage();
await page.goto(URL, { waitUntil: 'networkidle2', timeout: 30000 });
await page.waitForFunction('window.__showcase && window.__showcase.state.booted', { timeout: 20000 });

const out = await page.evaluate(() => {
  const S = window.__showcase;
  const ph = S.scene.getObjectByName('PLACEHOLDER_A');
  const steps = {};
  steps.baseline = { placeholderVisible: ph.visible, contentModeA: S.state.contentMode.A };

  // Simulate ensureContent('A') GLB success branch (main.js:99-101):
  S.state.contentMode.A = 'glb';
  ph.visible = false;
  steps.afterEnsureContentGLB = { placeholderVisible: ph.visible };

  // Exactly what UI.onLayers does on every layer-checkbox toggle (main.js:157-160):
  S.state.layers.roofs = false;
  S.applyLayers();
  steps.afterLayerToggle = { placeholderVisible: ph.visible, roofsNow: S.state.layers.roofs };

  // Restore + re-apply (second toggle) — same result expected:
  S.state.layers.roofs = true;
  S.applyLayers();
  steps.afterLayerRestore = { placeholderVisible: ph.visible };
  return steps;
});

console.log(JSON.stringify(out, null, 2));
const confirmed = out.afterLayerToggle.placeholderVisible === true && out.afterLayerRestore.placeholderVisible === true;
console.log(confirmed
  ? 'BUG CONFIRMED: applyLayers() force-shows PLACEHOLDER_A that GLB mode had hidden (any layer toggle / option switch re-renders placeholder over the GLB).'
  : 'NOT REPRODUCED — placeholder stayed hidden.');
await browser.close();
process.exit(confirmed ? 0 : 2);
