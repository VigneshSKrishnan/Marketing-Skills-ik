/* Helpers for blog image templates. Loaded after vendor/lucide-icons.js.
 *
 * 1. Icons: <i data-icon="search"></i> becomes the Lucide "search" icon (https://lucide.dev/icons).
 * 2. Connectors: give a card data-link="#anchorId" to draw an Azure elbow line from the card
 *    to that anchor (a <div class="anchor" id="anchorId" style="left:..px;top:..px">).
 *    Optional on the card: data-side="left|right|top|bottom" (edge the line leaves from;
 *    default: the edge facing the anchor), data-style="ai" for the AI gradient,
 *    data-dash for a dotted line.
 * 3. Sets document.body.dataset.ready = "1" when done; render.mjs waits for it.
 */
(function () {
  const ICON_ATTRS = 'xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"';

  function renderIcons() {
    document.querySelectorAll('[data-icon]').forEach((el) => {
      const name = el.getAttribute('data-icon');
      const inner = (window.LUCIDE || {})[name];
      if (!inner) { console.error('Unknown icon: ' + name); el.outerHTML = '<span style="color:red">?' + name + '</span>'; return; }
      const sw = el.getAttribute('data-stroke') || '2';
      el.outerHTML = '<svg ' + ICON_ATTRS.replace('stroke-width="2"', 'stroke-width="' + sw + '"') + '>' + inner + '</svg>';
    });
  }

  function rel(el, canvas) {
    const r = el.getBoundingClientRect(), c = canvas.getBoundingClientRect();
    return { l: r.left - c.left, t: r.top - c.top, r: r.right - c.left, b: r.bottom - c.top, cx: (r.left + r.right) / 2 - c.left, cy: (r.top + r.bottom) / 2 - c.top };
  }

  // Path through points with rounded corners.
  function roundedPath(pts, radius) {
    let d = 'M' + pts[0][0] + ',' + pts[0][1];
    for (let i = 1; i < pts.length - 1; i++) {
      const [x0, y0] = pts[i - 1], [x1, y1] = pts[i], [x2, y2] = pts[i + 1];
      const l1 = Math.hypot(x1 - x0, y1 - y0), l2 = Math.hypot(x2 - x1, y2 - y1);
      const rr = Math.min(radius, l1 / 2, l2 / 2);
      if (rr < 1) { d += ' L' + x1 + ',' + y1; continue; }
      const ax = x1 - ((x1 - x0) / l1) * rr, ay = y1 - ((y1 - y0) / l1) * rr;
      const bx = x1 + ((x2 - x1) / l2) * rr, by = y1 + ((y2 - y1) / l2) * rr;
      d += ' L' + ax + ',' + ay + ' Q' + x1 + ',' + y1 + ' ' + bx + ',' + by;
    }
    const last = pts[pts.length - 1];
    return d + ' L' + last[0] + ',' + last[1];
  }

  function drawConnectors() {
    const canvas = document.querySelector('.canvas');
    if (!canvas) return;
    const links = canvas.querySelectorAll('[data-link]');
    if (!links.length) return;
    const NS = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('class', 'connectors');
    svg.innerHTML = '<defs><linearGradient id="aiGrad" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#E85BD8"/><stop offset=".5" stop-color="#9B6BFF"/><stop offset="1" stop-color="#3B9BFF"/></linearGradient></defs>';
    canvas.appendChild(svg);

    links.forEach((card) => {
      const anchor = canvas.querySelector(card.getAttribute('data-link'));
      if (!anchor) { console.error('Missing anchor ' + card.getAttribute('data-link')); return; }
      const a = rel(card, canvas), t = rel(anchor, canvas);
      let side = card.getAttribute('data-side');
      if (!side) {
        if (t.cx > a.r) side = 'right'; else if (t.cx < a.l) side = 'left';
        else side = t.cy > a.b ? 'bottom' : 'top';
      }
      let pts;
      if (side === 'left' || side === 'right') {
        const sx = side === 'right' ? a.r : a.l, sy = a.cy;
        const out = side === 'right' ? 1 : -1;
        const dx = Math.abs(t.cx - sx);
        if (Math.abs(t.cy - sy) < 4) pts = [[sx, sy], [t.cx, t.cy]];
        else if (dx > 80) { const midx = sx + out * Math.max(40, dx / 2); pts = [[sx, sy], [midx, sy], [midx, t.cy], [t.cx, t.cy]]; }
        else pts = [[sx, sy], [t.cx, sy], [t.cx, t.cy]];
      } else {
        const sx = a.cx, sy = side === 'bottom' ? a.b : a.t;
        const out = side === 'bottom' ? 1 : -1;
        const midy = Math.abs(t.cy - sy) > 80 ? sy + out * Math.max(40, Math.abs(t.cy - sy) / 2) : t.cy;
        pts = Math.abs(t.cx - sx) < 4 ? [[sx, sy], [t.cx, t.cy]] : [[sx, sy], [sx, midy], [t.cx, midy], [t.cx, t.cy]];
      }
      const path = document.createElementNS(NS, 'path');
      path.setAttribute('d', roundedPath(pts, 18));
      path.setAttribute('fill', 'none');
      path.setAttribute('stroke', card.dataset.style === 'ai' ? 'url(#aiGrad)' : (card.dataset.color || '#0450D5'));
      path.setAttribute('stroke-width', '3');
      path.setAttribute('stroke-linecap', 'round');
      if (card.hasAttribute('data-dash')) path.setAttribute('stroke-dasharray', '2 9');
      svg.appendChild(path);
    });
  }

  async function init() {
    renderIcons();
    if (document.fonts && document.fonts.ready) await document.fonts.ready;
    await Promise.all([...document.images].map((img) => img.complete ? null : new Promise((r) => { img.onload = img.onerror = r; })));
    drawConnectors();
    document.body.dataset.ready = '1';
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
