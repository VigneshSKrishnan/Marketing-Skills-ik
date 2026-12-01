#!/usr/bin/env node
// Screenshot the top of a product's landing page (navigation + hero), for listicle posts.
//
// Usage: node screenshot_landing.mjs <url> <output.png> [--width 1440] [--height 760] [--scale 1.5]
//
// - Desktop viewport 1440 x 760 by default: the "first half" of the landing page (nav + hero),
//   saved at 1.5x (2160 x 1140).
// - Tries to dismiss cookie/consent banners and chat widgets before the screenshot.
// - Prints the final URL (after redirects) and the page title so the writer can confirm it's
//   the right site, plus warnings if a banner may still be visible.

import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); }
catch { ({ chromium } = require(require.resolve('playwright', { paths: [process.cwd(), '/usr/lib/node_modules', '/usr/local/lib/node_modules'] }))); }

const args = process.argv.slice(2);
const opt = (name, def) => { const i = args.indexOf('--' + name); return i >= 0 ? parseFloat(args[i + 1]) : def; };
const [url, output] = args.filter((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--')));
if (!url || !output) { console.error('Usage: node screenshot_landing.mjs <url> <output.png> [--width 1440] [--height 760] [--scale 1.5]'); process.exit(2); }
const width = opt('width', 1440), height = opt('height', 760), scale = opt('scale', 1.5);

const ACCEPT = [
  '#onetrust-accept-btn-handler', 'button#accept-recommended-btn-handler', '.cc-allow', '.cky-btn-accept',
  '[data-testid="uc-accept-all-button"]', 'button[aria-label*="Accept" i]', 'button[aria-label*="Agree" i]',
];
const ACCEPT_TEXT = /^(accept( all)?( cookies)?|allow( all)?( cookies)?|i agree|agree|got it|ok(ay)?|continue)$/i;
const HIDE = [
  '#onetrust-banner-sdk', '#onetrust-consent-sdk', '.cky-consent-container', '#CybotCookiebotDialog', '#usercentrics-root',
  '.osano-cm-window', '#hs-eu-cookie-confirmation', '.cookie-banner', '[id*="cookie" i][class*="banner" i]',
  '#intercom-container', '.intercom-lightweight-app', '#hubspot-messages-iframe-container', '.drift-frame-controller',
  '#launcher', 'iframe[title*="chat" i]',
];

const browser = await chromium.launch();
try {
  const page = await browser.newPage({
    viewport: { width, height }, deviceScaleFactor: scale, locale: 'en-US',
    userAgent: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36',
  });
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForLoadState('networkidle', { timeout: 15000 }).catch(() => {});
  await page.waitForTimeout(1500);

  // Dismiss consent banners
  for (const sel of ACCEPT) {
    const el = page.locator(sel).first();
    if (await el.isVisible().catch(() => false)) { await el.click({ timeout: 2000 }).catch(() => {}); break; }
  }
  const buttons = page.locator('button, a[role="button"]');
  const n = Math.min(await buttons.count().catch(() => 0), 60);
  for (let i = 0; i < n; i++) {
    const b = buttons.nth(i);
    const t = ((await b.innerText().catch(() => '')) || '').trim();
    if (ACCEPT_TEXT.test(t) && await b.isVisible().catch(() => false)) { await b.click({ timeout: 2000 }).catch(() => {}); break; }
  }
  await page.addStyleTag({ content: HIDE.join(',') + '{display:none !important;visibility:hidden !important}' }).catch(() => {});
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.waitForTimeout(800);

  const warn = await page.evaluate(() => {
    const out = [];
    for (const el of document.querySelectorAll('body *')) {
      const s = getComputedStyle(el);
      if ((s.position === 'fixed' || s.position === 'sticky') && el.offsetHeight > 120 && s.display !== 'none' && s.visibility !== 'hidden') {
        const txt = (el.innerText || '').slice(0, 80).replace(/\s+/g, ' ');
        if (/cookie|consent|privacy|subscribe|newsletter/i.test(txt)) out.push(txt);
      }
    }
    return out.slice(0, 3);
  });

  await page.screenshot({ path: output, clip: { x: 0, y: 0, width, height } });
  console.log(`Saved ${output} (${Math.round(width * scale)}x${Math.round(height * scale)})`);
  console.log(`Final URL: ${page.url()}`);
  console.log(`Title: ${await page.title()}`);
  if (warn.length) console.log('WARNING: a banner may still be visible: ' + warn.join(' | '));
} catch (e) {
  console.error('ERROR: ' + e.message);
  process.exitCode = 1;
} finally {
  await browser.close();
}
