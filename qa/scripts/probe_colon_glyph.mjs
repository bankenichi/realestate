// WV-02 diagnosis (read-only): which installed font families actually carry
// U+20A1 (₡) at regular / 650 / 700 weight on this machine?
// Renders a labelled comparison grid (no server needed — about:blank page),
// writes probe_glyph.png next to this script, prints a width table.
// A family whose ₡ bitmap differs from the monospace-default ₡ bitmap draws
// its own glyph; equal bitmaps mean Chrome fell back for that family+weight.
import { createRequire } from 'node:module';
import { writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const require = createRequire('C:\\Users\\kenic\\AppData\\Local\\Temp\\opencode\\wv_test\\package.json');
const puppeteer = require('puppeteer-core');

const CHROME = 'C:\\Users\\kenic\\AppData\\Local\\Google\\Chrome\\Application\\chrome.exe';
const OUT = join(dirname(fileURLToPath(import.meta.url)), 'probe_glyph.png');

const browser = await puppeteer.launch({
  executablePath: CHROME,
  headless: true,
  args: ['--no-sandbox', '--enable-unsafe-swiftshader'],
});
const page = await browser.newPage();
await page.goto('about:blank');

const { dataUrl, table } = await page.evaluate(() => {
  const FAM = [
    ['Consolas', 'Consolas'],
    ['Segoe UI', 'Segoe UI'],
    ['Arial', 'Arial'],
    ['Courier New', 'Courier New'],
    ['Nirmala UI', 'Nirmala UI'],
    ['IBM Plex Mono', 'IBM Plex Mono'],
    ['Noto Sans', 'Noto Sans'],
    ['DejaVu Sans', 'DejaVu Sans'],
    ['Segoe UI Variable Text', 'Segoe UI Variable Text'],
    ['-- current --font stack', "'Inter', 'Segoe UI', system-ui, -apple-system, 'Helvetica Neue', Arial, sans-serif"],
    ['-- current --font-mono stack', "'IBM Plex Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace"],
  ];
  const WEIGHTS = [400, 650, 700];
  const cv = document.createElement('canvas');
  cv.width = 160; cv.height = 80;
  const ctx = cv.getContext('2d', { willReadFrequently: true });
  const shot = (font) => {
    ctx.clearRect(0, 0, cv.width, cv.height);
    ctx.fillStyle = '#FFFFFF'; ctx.fillRect(0, 0, cv.width, cv.height);
    ctx.fillStyle = '#000000';
    ctx.font = font;
    ctx.fillText('₡', 8, 60);
    return ctx.getImageData(0, 0, cv.width, cv.height).data;
  };
  const diff = (a, b) => { let d = 0; for (let i = 0; i < a.length; i += 4) if (a[i] !== b[i]) d++; return d; };

  const table = [];
  // reference: generic monospace ₡ (what an un-capable family falls back to here)
  const refMono = shot('48px monospace');
  for (const [label, fam] of FAM) {
    const row = { label, cells: [] };
    for (const w of WEIGHTS) {
      const px = shot(`${w} 48px ${fam.includes(',') ? fam : `"${fam}"`}`);
      const wMono = (() => { ctx.font = `${w} 48px ${fam.includes(',') ? fam : `"${fam}"`}`; return Math.round(ctx.measureText('₡').width); })();
      ctx.font = `${w} 48px monospace`;
      const wDef = Math.round(ctx.measureText('₡').width);
      row.cells.push({ w, ownGlyph: diff(px, refMono) > 8, width: wMono, widthMonoDefault: wDef });
    }
    table.push(row);
  }

  // visual grid: rows = families, cols = weights
  const CW = 150, CH = 74, LH = 26;
  const g = document.createElement('canvas');
  g.width = 260 + CW * WEIGHTS.length;
  g.height = LH + FAM.length * CH + 10;
  const gx = g.getContext('2d');
  gx.fillStyle = '#FFFFFF'; gx.fillRect(0, 0, g.width, g.height);
  gx.fillStyle = '#232A26'; gx.font = '600 13px sans-serif';
  WEIGHTS.forEach((w, i) => gx.fillText(`weight ${w}`, 262 + i * CW, 17));
  FAM.forEach(([label], r) => {
    const y = LH + r * CH;
    gx.fillStyle = r % 2 ? '#F2EDE4' : '#FFFFFF';
    gx.fillRect(0, y, g.width, CH);
    gx.fillStyle = '#232A26'; gx.font = '12px sans-serif';
    gx.fillText(label.slice(0, 34), 6, y + CH / 2 + 4);
    WEIGHTS.forEach((w, c) => {
      gx.fillStyle = '#232A26';
      gx.font = `${w} 44px ${FAM[r][1].includes(',') ? FAM[r][1] : `"${FAM[r][1]}"`}`;
      gx.fillText('₡', 262 + c * CW, y + CH / 2 + 16);
    });
  });
  return { dataUrl: g.toDataURL('image/png'), table };
});

const b64 = dataUrl.split(',')[1];
writeFileSync(OUT, Buffer.from(b64, 'base64'));
await browser.close();

for (const row of table) {
  console.log(row.label.padEnd(28), row.cells.map((c) => `w${c.w}:own=${c.ownGlyph ? 'Y' : 'n'}(${c.width}/${c.widthMonoDefault})`).join('  '));
}
console.log('grid ->', OUT);
