#!/usr/bin/env node
// Render a blog image HTML file to PNG with the pre-installed Playwright Chromium.
//
// Usage: node render.mjs <input.html> <output.png> [--scale 1.5] [--preview]
//   --scale    device scale factor (default 1.5: a 1600px canvas becomes a 2400px PNG)
//   --preview  render at scale 1 (fast, for drafts)
//
// Requests to https://skill.local/<path> are served from this skill's folder, so templates
// can load base.css, helpers.js, icons and fonts from anywhere. Other files (photos) are
// loaded relative to the HTML file.

import { createRequire } from 'node:module';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); }
catch { ({ chromium } = require(require.resolve('playwright', { paths: [process.cwd(), '/usr/lib/node_modules', '/usr/local/lib/node_modules'] }))); }

const SKILL_DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const [input, output] = args.filter((a) => !a.startsWith('--') && !/^\d+(\.\d+)?$/.test(a));
if (!input || !output) { console.error('Usage: node render.mjs <input.html> <output.png> [--scale 1.5] [--preview]'); process.exit(2); }
let scale = 1.5;
const si = args.indexOf('--scale'); if (si >= 0) scale = parseFloat(args[si + 1]);
if (args.includes('--preview')) scale = 1;

const TYPES = { '.css': 'text/css', '.js': 'application/javascript', '.woff2': 'font/woff2', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg' };

const browser = await chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: 1600, height: 1200 }, deviceScaleFactor: scale });
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('requestfailed', (r) => errors.push('Failed to load ' + r.url()));
  await page.route('https://skill.local/**', async (route) => {
    const rel = decodeURIComponent(new URL(route.request().url()).pathname).replace(/^\/+/, '');
    const file = path.resolve(SKILL_DIR, rel);
    if (!file.startsWith(SKILL_DIR)) return route.abort();
    try { await route.fulfill({ body: await readFile(file), contentType: TYPES[path.extname(file)] || 'application/octet-stream' }); }
    catch { await route.fulfill({ status: 404, body: 'not found' }); }
  });
  await page.goto(pathToFileURL(path.resolve(input)).href);
  await page.waitForSelector('body[data-ready="1"]', { timeout: 60000 });
  const canvas = await page.$('.canvas');
  if (!canvas) throw new Error('No .canvas element in ' + input);
  await canvas.screenshot({ path: output, omitBackground: false });
  const box = await canvas.boundingBox();
  console.log(`Rendered ${output} (${Math.round(box.width * scale)}x${Math.round(box.height * scale)})`);
  if (errors.length) { console.log('WARNINGS:\n  ' + errors.join('\n  ')); }
} finally {
  await browser.close();
}
