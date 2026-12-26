/* Shared after-dark behaviour: the notice with its day count, the glass bar */
(() => {
const d = document, n = d.getElementById('note'), root = d.documentElement, bar = d.querySelector('.gbar');
if (n) { const now = new Date(), day = 864e5, t0 = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()); for (const x of n.dataset.days.split(';')) { const [a, b, c] = x.split('|'), [Y, M, D] = a.split('-').map(Number), k = Math.round((Date.UTC(Y, M - 1, D) - t0) / day); if (k > 6) { n.firstElementChild.innerHTML = `${b} נשארו <b>${k}</b> ימים.`; n.lastElementChild.textContent = c; n.hidden = false; break; } } }
const fit = () => root.style.setProperty('--nt', (n && !n.hidden ? n.offsetHeight : 0) + 'px'); fit(); addEventListener('resize', fit); d.fonts && d.fonts.ready.then(fit);
if (bar) { const f = () => bar.classList.toggle('up', scrollY > (n && !n.hidden ? n.offsetHeight : 0)); addEventListener('scroll', f, { passive: true }); f(); }
})();
