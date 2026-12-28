/* The tools on the special trip pages. Without this script every answer is simply shown, and the buttons still open WhatsApp. */
(() => {
const d = document, $ = (s, c = d) => c.querySelector(s), $$ = (s, c = d) => [...c.querySelectorAll(s)];
const WA = 'https://wa.me/972555635730?text=', set = (a, t) => { a.dataset.wa = t; const g = a.dataset.tag; a.href = WA + encodeURIComponent(t + (g ? `\n(מהאתר, ${g})` : '')); };

/* pick one answer: where is the kid now */
$$('[data-ask]').forEach(box => {
  const b = $$('.ch button', box), p = $$('.an', box);
  const pick = i => { b.forEach((x, n) => x.setAttribute('aria-pressed', String(n === i))); p.forEach((x, n) => { x.hidden = n !== i; }); };
  b.forEach((x, n) => x.addEventListener('click', () => pick(n))); pick(0);
});

/* postcards: the places to leave out travel with the message */
const pcs = $('.pcs');
if (pcs) {
  const go = $('[data-go]', pcs.closest('.kc')), base = go.dataset.wa, n = $('[data-n]', pcs.closest('.kc'));
  const paint = () => { const no = $$('button[aria-pressed=true]', pcs).map(b => b.dataset.k); set(go, base + (no.length ? ` לא לשם: ${no.join(', ')}.` : '')); n.textContent = no.length === 1 ? 'יעד אחד לא ייכנס להפתעה.' : no.length ? `${no.length} יעדים לא ייכנסו להפתעה.` : 'לחצו על יעד שלא מתאים לכם. כל השאר יכולים להפתיע.'; };
  $$('button', pcs).forEach(b => b.addEventListener('click', () => { b.setAttribute('aria-pressed', String(b.getAttribute('aria-pressed') !== 'true')); paint(); }));
  paint();
}

/* the gift card writes itself while they type */
const gf = $('[data-gift]');
if (gf) {
  const go = $('[data-go]', gf), out = k => $(`[data-o=${k}]`, gf), v = k => (gf.elements ? gf.elements[k] : $(`[name=${k}]`, gf)).value.trim();
  const paint = () => {
    const to = v('to'), from = v('from'), sum = Number(v('sum').replace(/[^\d]/g, '')), why = v('why'), s = sum ? sum.toLocaleString('he-IL') + ' ₪' : '';
    out('to').textContent = to || 'השם שלהם'; out('sum').textContent = s || 'הסכום שלכם'; out('from').textContent = from ? 'באהבה, ' + from : 'באהבה, מכם'; out('why').textContent = why;
    set(go, 'היי, אשמח להזמין כרטיס מתנה לחופשה.' + (to ? `\nלמי: ${to}` : '') + (from ? `\nממי: ${from}` : '') + (s ? `\nסכום: ${s}` : '') + `\nלכבוד: ${why}`);
  };
  gf.addEventListener('input', paint); gf.addEventListener('change', paint); gf.addEventListener('submit', e => e.preventDefault()); paint();
}

/* short forms: the answers become one WhatsApp message */
$$('form[data-msg]').forEach(f => f.addEventListener('submit', e => {
  e.preventDefault(); const v = new FormData(f), L = [f.dataset.msg];
  $$('[data-l]', f).forEach(i => { if (i.type === 'radio' && !i.checked) return; const x = String(v.get(i.name) || '').trim(); if (x) L.push(i.dataset.l + ': ' + x); });
  if (f.dataset.tag) L.push(`(מהאתר, ${f.dataset.tag})`);
  window.open(WA + encodeURIComponent(L.join('\n')), '_blank', 'noopener');
}));
})();
