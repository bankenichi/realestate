// WV-02 verification shot: cost drawer in CRC mode (the context where ₡ appears
// in bold .hl rows and .cost-read). Element-clipped 2x screenshot.
// Run with the viewer server on :8123 (node scripts/serve.js 8123).
import { createRequire } from 'node:module';
import { writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const require = createRequire('C:\\Users\\kenic\\AppData\\Local\\Temp\\opencode\\wv_test\\package.json');
const puppeteer = require('puppeteer-core');

const CHROME = 'C:\\Users\\kenic\\AppData\\Local\\Google\\Chrome\\Application\\chrome.exe';
const OUT = join(dirname(fileURLToPath(import.meta.url)), 'wv02_after_fix.png');

const browser = await puppeteer.launch({
  executablePath: CHROME,
  headless: true,
  args: ['--no-sandbox', '--enable-unsafe-swiftshader'],
});
const page = await browser.newPage();
await page.setViewport({ width: 1280, height: 800, deviceScaleFactor: 2 });
await page.goto('http://localhost:8123', { waitUntil: 'networkidle0' });
await page.waitForSelector('#btn-costs');
await page.click('#btn-costs');
await page.waitForSelector('table.cost');
// Drawer slides in via CSS transition — geometry clicks are unstable mid-animation.
await new Promise((r) => setTimeout(r, 600));
await page.$eval('#cost-currency button[data-cur="crc"]', (b) => b.click());
await new Promise((r) => setTimeout(r, 400));
const el = await page.$('#cost-drawer');
const buf = await el.screenshot({ type: 'png' });
writeFileSync(OUT, buf);
await browser.close();
console.log('shot ->', OUT);
