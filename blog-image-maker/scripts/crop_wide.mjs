#!/usr/bin/env node
// Crop a generated image to a wide blog format by trimming the empty background bands
// (AI generators often return a square image with the design in the middle).
//
// Usage: node crop_wide.mjs <input.jpg|png> <output.png> [--ratio 16:9] [--pad 0.05]
//
// Finds the rows and columns that differ from the corner (background) colour, keeps the
// content plus padding, then extends with the background colour to reach the ratio (never
// cuts into the content). Uses the pre-installed Playwright Chromium; no other dependencies.

import { createRequire } from 'node:module';
import { readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); }
catch { ({ chromium } = require(require.resolve('playwright', { paths: [process.cwd(), '/usr/lib/node_modules', '/usr/local/lib/node_modules'] }))); }

const args = process.argv.slice(2);
const val = (n, d) => { const i = args.indexOf('--' + n); return i >= 0 ? args[i + 1] : d; };
const [input, output] = args.filter((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--')));
if (!input || !output) { console.error('Usage: node crop_wide.mjs <input> <output.png> [--ratio 16:9] [--pad 0.05]'); process.exit(2); }
const [rw, rh] = val('ratio', '16:9').split(':').map(Number);
const pad = parseFloat(val('pad', '0.05'));
const mime = path.extname(input).toLowerCase() === '.png' ? 'image/png' : 'image/jpeg';
const dataUrl = `data:${mime};base64,` + (await readFile(input)).toString('base64');

const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  const result = await page.evaluate(async ({ dataUrl, rw, rh, pad }) => {
    const img = new Image(); img.src = dataUrl; await img.decode();
    const W = img.naturalWidth, H = img.naturalHeight;
    const c = document.createElement('canvas'); c.width = W; c.height = H;
    const ctx = c.getContext('2d'); ctx.drawImage(img, 0, 0);
    const d = ctx.getImageData(0, 0, W, H).data;
    const px = (x, y) => { const i = (y * W + x) * 4; return [d[i], d[i + 1], d[i + 2]]; };
    const corners = [px(2, 2), px(W - 3, 2), px(2, H - 3), px(W - 3, H - 3)];
    const bg = [0, 1, 2].map((k) => Math.round(corners.reduce((s, p) => s + p[k], 0) / 4));
    const diff = (p) => Math.abs(p[0] - bg[0]) + Math.abs(p[1] - bg[1]) + Math.abs(p[2] - bg[2]);
    const rowHas = (y) => { let n = 0; for (let x = 0; x < W; x += 2) if (diff(px(x, y)) > 30) n++; return n > W * 0.01; };
    const colHas = (x) => { let n = 0; for (let y = 0; y < H; y += 2) if (diff(px(x, y)) > 30) n++; return n > H * 0.01; };
    let top = 0, bot = H - 1, left = 0, right = W - 1;
    while (top < H && !rowHas(top)) top++;
    while (bot > top && !rowHas(bot)) bot--;
    while (left < W && !colHas(left)) left++;
    while (right > left && !colHas(right)) right--;
    let cw = right - left + 1, ch = bot - top + 1;
    const p = Math.round(Math.max(cw, ch) * pad);
    cw += 2 * p; ch += 2 * p;
    let ow = cw, oh = ch;
    if (ow / oh < rw / rh) ow = Math.round(oh * rw / rh); else oh = Math.round(ow * rh / rw);
    const o = document.createElement('canvas'); o.width = ow; o.height = oh;
    const octx = o.getContext('2d');
    octx.fillStyle = `rgb(${bg.join(',')})`; octx.fillRect(0, 0, ow, oh);
    octx.drawImage(c, left - p, top - p, cw, ch, Math.round((ow - cw) / 2), Math.round((oh - ch) / 2), cw, ch);
    return { png: o.toDataURL('image/png'), from: [W, H], to: [ow, oh], bg };
  }, { dataUrl, rw, rh, pad });
  await writeFile(output, Buffer.from(result.png.split(',')[1], 'base64'));
  console.log(`Cropped ${input} ${result.from.join('x')} -> ${output} ${result.to.join('x')} (background rgb ${result.bg.join(',')})`);
} finally {
  await browser.close();
}
