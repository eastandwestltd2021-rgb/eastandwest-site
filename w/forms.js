/* Forms that open WhatsApp, and the closing sunset */
(() => {
const { $, $$, WA, calm } = EW, d = document;
$$('form[data-wa]').forEach(f => f.addEventListener('submit', e => { e.preventDefault(); const v = new FormData(f), L = [f.dataset.wa]; $$('[data-l]', f).forEach(i => { const n = i.name || i.dataset.n, x = v.get(n); if (x && String(x).trim()) L.push(i.dataset.l + ': ' + x); }); const u = WA + '?text=' + encodeURIComponent(L.join('\n')); const w = window.open(u, '_blank', 'noopener'); const n = $('.sent', f); if (n) { n.hidden = false; $('a', n).href = u; } }));
const end = $('.end'); if (end && !calm) { const sun = $('.setsun', end), s = () => { const r = end.getBoundingClientRect(), p = Math.max(0, Math.min(1, (innerHeight - r.top) / (r.height + innerHeight * .25))); sun.style.setProperty('--set', (-.62 + p * 1.18).toFixed(3)); }; addEventListener('scroll', () => requestAnimationFrame(s), { passive: true }); s(); }
})();
