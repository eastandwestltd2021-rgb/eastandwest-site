/* The director of the home film: the lagoon, the flight, ten places.

   One calm rule: the picture never moves faster than its own pace, however fast the visitor scrolls.
   - Scrolling only says WHERE we want to be. The picture walks there at a fixed, slow speed.
   - Two places never fly by. One soft bank of cloud closes, and opens on the place the visitor stopped at.
   - A place is always seen clear: no scroll position leaves the screen inside the clouds.
   - The visitor can stop all motion with a button.
   - The scroll through the places is ALWAYS there, full screen, one place after the other. Until the film is loaded, and wherever it
     cannot run (no graphics card, a slow line, reduced motion), the same journey is told in pictures. It never turns into a grid of cards. */
import { clamp, mix, ease, kit, lagoon, globe, places, clouds, layout, words, wordId, TLV, BKK } from './film-engine.js';

const doc = document, root = doc.documentElement;
const $ = (s, t = doc) => t.querySelector(s), $$ = (s, t = doc) => [...t.querySelectorAll(s)];
const PLACES = ['chiang-mai', 'bangkok', 'pattaya', 'hua-hin', 'koh-phangan', 'koh-samui', 'khao-lak', 'phuket', 'krabi', 'phi-phi'];

/* pace, in seconds */
const LAGOON_S = 6, FLIGHT_S = 4.5, CLOSE_S = 0.65, OPEN_S = 0.85, HOLD_S = 0.3; // from one place to the next: a second and a half
/* room to scroll, in screens */
const HERO = 1.9, FLY = 1.05, STEP = 1, TAIL = 0.35;

function start() {
  const film = $('.film'), canvas = $('#film');
  if (!film || !canvas) return;
  const small = matchMedia('(max-width:760px)').matches, base = canvas.dataset.base || '';
  window.EWDIR = true; root.classList.add('has-film'); root.classList.remove('no-film');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let gl = null; if (!reduced) try { gl = kit(canvas); } catch { gl = null; }
  if (!gl) root.classList.add('photo-only');

  const N = PLACES.length, TOTAL = HERO + FLY + STEP * N + TAIL, X0 = HERO + FLY;
  film.style.height = `calc(${(TOTAL + 1).toFixed(3)} * 100svh)`;

  const noise = gl && gl.noise(), water = gl && lagoon(gl, base, small), sky = gl && clouds(gl, small);
  if (gl) { water.noise = noise; water.anchor = small ? 0.72 : 0.47; } // the water line stands above the words and the quote bar
  let earth = null, land = null;

  /* ---------- measures ---------- */
  const dawn = $('.dawn');
  let W = 0, H = 0, unit = 1, top = 0, scale = 1, dawnTop = 1e9, dawnH = 1;
  const dpr = Math.min(devicePixelRatio || 1, small ? 1.6 : 1.5);
  const measure = () => {
    W = innerWidth; H = canvas.clientHeight || innerHeight; unit = film.offsetHeight / (TOTAL + 1);
    canvas.width = Math.round(W * dpr * scale); canvas.height = Math.round(H * dpr * scale);
    top = film.getBoundingClientRect().top + scrollY;
    if (dawn) { const r = dawn.getBoundingClientRect(); dawnTop = r.top + scrollY; dawnH = r.height; }
  };
  measure(); addEventListener('resize', measure); new ResizeObserver(measure).observe(doc.body);

  /* ---------- the words over the picture ---------- */
  const ui = { hero: $('.o-hero'), clock: $('.o-clock'), dusk: $('.o-dusk'), wish: $('.o-wish'), fly: $('.o-fly'), rail: $('.o-rail'), skip: $('.o-skip'),
    dest: $$('.o-d'), a: $('.pin-a'), b: $('.pin-b'), plane: $('.plane'), still: $('.calm') };
  const rail = $$('.o-rail button'), clockB = $('.o-clock b');
  const show = (el, v, y = 0) => {
    if (!el) return; v = +v.toFixed(3); const on = v > 0.01;
    if (el._v !== v || el._y !== y) { el.style.opacity = v; el.style.transform = y ? `translate3d(0,${y.toFixed(1)}px,0)` : ''; el._v = v; el._y = y; }
    if (el._on !== on) { el._on = on; el.classList.toggle('on', on); el.inert = !on; }
  };
  const during = (x, a, b, c, d) => ease(a, b, x) * (1 - ease(c, d, x));

  /* ---------- stop the motion: one switch for the whole site (core.js keeps it) ---------- */
  let still = false;
  const stillText = () => {
    still = reduced || !!(window.EW && EW.moving === false); root.classList.toggle('is-still', still);
    if (ui.still) { ui.still.setAttribute('aria-pressed', String(still)); $('span', ui.still).textContent = still ? 'להפעיל תנועה' : 'לעצור תנועה'; }
  };
  ui.still && ui.still.addEventListener('click', () => { if (window.EW && EW.setMoving) EW.setMoving(!EW.moving); });
  window.EW && EW.onMove && EW.onMove(() => setTimeout(stillText)); stillText();

  /* ---------- the wish lantern ---------- */
  let wish = null; const form = $('.wish'), lanternPic = gl && gl.image(base + 'media/c/lantern.webp');
  const paper = async (text) => {
    const pic = await lanternPic, c = doc.createElement('canvas'); c.width = 512; c.height = 640; const x = c.getContext('2d');
    x.drawImage(pic, 0, 0, 512, 640); await doc.fonts.load('900 60px EWG', text);
    x.globalCompositeOperation = 'source-atop'; x.textAlign = 'center'; x.direction = 'rtl';
    let size = 118; do { size -= 4; x.font = `900 ${size}px EWG`; } while (size > 40 && x.measureText(text).width > 296);
    x.save(); x.translate(258, 262); x.rotate(-0.02); x.fillStyle = '#5a1f05'; x.globalAlpha = 0.82; x.fillText(text, 0, 0); x.restore(); return c;
  };
  form && form.addEventListener('submit', async (e) => {
    e.preventDefault(); const text = String(new FormData(form).get('w') || 'שקט').slice(0, 14);
    form.classList.add('sent'); const ok = $('.wish-ok'); if (ok) { ok.hidden = false; $('b', ok).textContent = text; }
    if (gl && ready) { water.wishTex(await paper(text)); wish = performance.now(); } root.dataset.wish = text;
    try { sessionStorage.ewWish = text; } catch {}
    dispatchEvent(new CustomEvent('ew:wish', { detail: text }));
  });

  /* ---------- where the visitor wants to be ---------- */
  const aim = (x) => x < HERO ? { k: 0, i: 0, p: clamp(x / (HERO - 0.1)) } : x < X0 ? { k: 1, i: 0, p: clamp((x - HERO) / (FLY - 0.12)) }
    : { k: 2, i: Math.min(N - 1, Math.floor((x - X0) / STEP)), p: clamp((x - X0) / STEP - Math.min(N - 1, Math.floor((x - X0) / STEP))) };
  $$('[data-seek]').forEach((b) => b.addEventListener('click', () => { leap = true; scrollTo({ top: top + (X0 + (+b.dataset.seek + 0.4) * STEP) * unit, behavior: 'instant' }); }));

  /* ---------- the same journey in pictures ---------- */
  const shots = doc.createElement('div'); shots.className = 'shots'; shots.setAttribute('aria-hidden', 'true'); $('.stage').insertBefore(shots, ui.hero);
  const big = !window.EWPACK && !small && innerWidth * Math.min(devicePixelRatio || 1, 1.5) > 1500, slide = [];
  const photo = (name, cls) => { const im = new Image(); im.alt = ''; im.decoding = 'async'; if (cls) im.className = cls; const u = base + 'media/' + name; im.onerror = () => { im.onerror = null; im.src = u + '.webp'; }; im.src = u + (window.EWPACK ? '.webp' : '.avif'); return im; };
  const setAt = (im, l, t, w, h) => { im.style.cssText = `left:${l.toFixed(1)}px;top:${t.toFixed(1)}px;width:${w.toFixed(1)}px;height:${h.toFixed(1)}px`; };
  /* sky, golden name, land: laid out by the numbers the film itself uses */
  const fit = (d) => {
    const a = layout[d.slug], m = small ? a.m : [0, 1, 0, 1], iw = (m[1] - m[0]) * a.iw, ih = (m[3] - m[2]) * a.ih, f = small ? a.mk : a.k;
    const k = Math.max(W * (small ? 1.02 : 1.042) / iw, H * f * 1.012 / ih), left = (W - iw * k) * ((small && a.mox) || 0.5), t = H * (1 - f) + (H * f - ih * k) * (small ? a.mpy : a.py);
    setAt(d.land, left, t, iw * k, ih * k);
    const base1 = t + (small ? a.mby : a.by) * ih * k, x0 = small ? a.mx0 : a.x0, x1 = small ? a.mx1 : a.x1, lines = small ? a.mln : 1;
    const em = Math.min(W * (x1 - x0) / (small ? a.madv : a.adv), (base1 - (small ? 170 : 108)) / ((small ? a.mcap : a.cap) + 0.8 * (lines - 1))), u = em / 21.44, gap = ((!small && a.gp) || 0.2) * em;
    const rows = lines === 2 ? a.t.map((w, i) => [i]) : [a.t.map((w, i) => i)];
    rows.forEach((row, r) => {
      const M = row.map((i) => words[wordId[a.t[i]]]), sum = M.reduce((q, v) => q + v.wid * u, 0) + gap * (row.length - 1);
      let x = small && a.mta === 'start' ? x1 * W : (x0 + x1) / 2 * W + sum / 2; const y = base1 - (lines - 1 - r) * 0.8 * em;
      row.forEach((i, j) => { const v = M[j]; x -= v.wid * u; setAt(d.names[i], x - (v.fw - v.wid) / 2 * u, y - (v.y0 + v.fh) * u, v.fw * u, v.fh * u); x -= gap; });
    });
  };
  const build = (j) => {
    if (j < 1 || j > N + 2 || slide[j]) return slide[j];
    const el = doc.createElement('div'), d = slide[j] = { el }; el.className = 'ps'; shots.append(el);
    const mv = doc.createElement('div'); mv.className = 'mv'; el.append(mv);
    if (j < 3) { el.classList.add(j === 1 ? 'eve' : 'dark'); mv.append(photo(small ? 'c/dawn-m' : 'c/dawn', 'full')); return d; } // the evening over the lagoon, then the night flight
    const s = d.slug = PLACES[j - 3], a = layout[s], fr = small ? a.mfr : a.fr;
    mv.append(photo(`c/${s}-${small ? 'ms' : 's'}`, 'full')); d.land = photo(`c/${s}-${small ? 'mf' : big ? 'f' : 'f2'}`, 'land');
    d.names = a.t.map((w, i) => { const im = photo(`c/w${wordId[w]}${small ? '-m' : ''}`, 'name'); if (fr === true || (Array.isArray(fr) && fr.includes(i))) im.classList.add('front'); mv.append(im); return im; });
    mv.append(d.land); fit(d); return d;
  };
  let pic = 0, words1 = 1, wait = 9, under = 0;
  const turn = (j) => {
    const old = slide[pic], d = build(j); clearTimeout(under); slide.forEach((q) => q && q !== old && q !== d && q.el.classList.remove('on', 'under'));
    if (old && old !== d) { old.el.classList.remove('on'); if (d) { old.el.classList.add('under'); under = setTimeout(() => old.el.classList.remove('under'), 1300); } }
    if (d) { d.el.classList.remove('under'); d.el.offsetWidth; d.el.classList.add('on'); }
    pic = j; build(j + 1); build(j - 1);
  };
  addEventListener('resize', () => slide.forEach((d) => d && d.slug && fit(d)));

  /* ---------- load the film ---------- */
  let ready = 0, taken = false, lost = false, land1 = false;
  if (gl) {
    water.load().then(() => {
      ready = performance.now();
      setTimeout(() => { earth = globe(gl, base, small); earth.load().catch(() => {}); }, 900);
      setTimeout(() => sky.warm(), 1200);
      setTimeout(() => { land = places(gl, base, small, layout, words, PLACES); }, 1600);
    }).catch((e) => console.warn(e));
    canvas.addEventListener('webglcontextlost', () => { lost = true; taken = false; canvas.classList.remove('on'); root.classList.remove('film-on'); root.classList.add('photo'); pic = -1; });
  }
  setTimeout(() => { if (!taken) root.classList.add('photo'); }, 2600); // the golden name does not wait for the film

  /* ---------- state ---------- */
  let cur = { k: 0, i: 0 }, J = 0, E = 0, s = 0.34, cover = 0, phase = 0 /* 0 rest, 1 closing, 2 opening */, held = 0, first = true, evening = 0, tone = 0;
  let time = 0, zc = 0, last = 0, mx = 0, my = 0, px = 0, py = 0, railAt = -1, clockT = '';
  let slowSum = 0, slowN = 0, raised = 0, rest = 9, leap = false;
  if (matchMedia('(hover:hover)').matches) addEventListener('pointermove', (e) => { px = e.clientX / innerWidth * 2 - 1; py = 1 - e.clientY / innerHeight * 2; }, { passive: true });
  const step = (v, to, max) => v + clamp((to - v), -max, max);               // walk, never jump
  const glide = (v, to, dt, max) => v + clamp((to - v) * Math.min(1, dt * 3.4), -max, max); // walk, and slow down at the end

  const DAY_A = [1.36, 1.16, 0.98], DAY_B = [0.66, 0.62, 0.68], DUSK_A = [1.16, 0.72, 0.44], DUSK_B = [0.3, 0.19, 0.23], FOG = [0.9, 0.84, 0.76];
  const blend = (a, b, q) => a.map((v, i) => mix(v, b[i], q));

  let byHand = false; // checks step the clock themselves
  function frame(now) {
    requestAnimationFrame(frame);
    if (!byHand) turnOver(now);
  }
  function turnOver(now) {
    if (taken) return draw(now);
    if (ready && !lost) { // the film takes over on the very place the visitor is looking at
      const at = clamp((scrollY - top) / unit, 0, TOTAL), to = aim(at); if (to.k === 2 && land) land.keep(to.i);
      if (to.k === 0 || (to.k === 1 ? earth && earth.ready : land && land.ready(to.i))) {
        taken = true; first = false; cur = { k: to.k, i: to.i }; J = to.k === 0 ? to.p : 1; E = to.k === 1 ? to.p : 0; s = 0.4; cover = 0; phase = 0; tone = to.k === 2 ? 1 : 0;
        ready = root.classList.contains('photo') || at > 0.1 ? now - 4000 : now;
        canvas.classList.add('on'); root.classList.add('film-on'); last = now; return draw(now);
      }
    }
    pictures(now);
  }
  function pictures(now) {
    const dt = clamp((now - last || 16) / 1000, 0, 0.08), at = (scrollY - top) / unit; last = now;
    if (at > TOTAL + 1.02 || at < -1) return;
    const x = clamp(at, 0, TOTAL), to = aim(x), goal = to.k === 0 ? (to.p < 0.42 ? 0 : 1) : to.k === 1 ? 2 : 3 + to.i;
    if (goal > 0 || x > 0.1) root.classList.add('photo');
    if (pic < 0) { turn(goal); words1 = 0; wait = -1; }
    const next = goal > 2 && pic > 2 && !leap && Math.abs(goal - pic) === 2 ? pic + Math.sign(goal - pic) : goal;
    if (next !== pic && (wait > HOLD_S || pic < 3)) { words1 = Math.max(0, words1 - dt / 0.35); if (words1 === 0) { turn(next); wait = still ? -0.2 : -0.6; } }
    else { wait += dt; if (wait > 0) words1 = Math.min(1, words1 + dt / 0.6); if (next === pic) leap = false; }
    const v = ease(0, 1, words1);
    show(ui.hero, pic === 0 ? v * (1 - ease(0.1, 0.34, to.k === 0 ? to.p : 1)) : 0, pic === 0 && to.k === 0 ? -ease(0.05, 0.36, to.p) * 40 : 0);
    show(ui.dusk, pic === 1 ? v : 0); show(ui.fly, pic === 2 ? v : 0); show(ui.wish, 0); show(ui.clock, 0);
    ui.dest.forEach((d, i) => show(d, pic === i + 3 ? v : 0));
    show(ui.skip, during(x, 0.5, 0.9, TOTAL - 0.3, TOTAL + 0.1)); show(ui.rail, to.k === 2 ? 1 - ease(TOTAL + 0.3, TOTAL + 0.7, at) : 0);
    mark(to);
  }

  function mark(to) {
    const want = to.k === 2 ? to.i : -1;
    if (want !== railAt) { railAt = want; rail.forEach((b, i) => b.setAttribute('aria-current', i === want ? 'true' : 'false')); root.style.setProperty('--stop', want); }
  }

  function draw(now) {
    const ms = clamp(now - last || 16, 0, 80); last = now;
    if (!ready || (doc.hidden && !window.__shot)) return;
    const y = scrollY, at = (y - top) / unit, inFilm = at < TOTAL + 1.02 && at > -1, inDawn = y + H > dawnTop - 40 && y < dawnTop + dawnH;
    canvas.style.visibility = inFilm || inDawn ? 'visible' : 'hidden';
    if (!inFilm && !inDawn) { first = true; return; }

    /* slower machines get a softer picture, never a slower page */
    slowSum += ms;
    if (++slowN === 45) {
      const avg = slowSum / slowN;
      if (avg > 23 && scale > 0.5) { scale = Math.max(0.5, scale * (avg > 34 ? 0.74 : 0.86)); measure(); if (scale < 0.9) root.classList.add('lite'); }
      else if (avg < 14 && scale < 1 && raised++ < 2) { scale = Math.min(1, scale * 1.12); measure(); }
      slowN = slowSum = 0;
    }

    const dt = ms / 1000, flow = still ? 0 : dt;
    time += flow; zc += flow * (0.02 + 0.085 * cover);
    const lean = still ? 0 : 1; mx += (px * lean * 0.7 - mx) * Math.min(1, dt * 1.8); my += (py * lean * 0.7 - my) * Math.min(1, dt * 1.8);
    const sway = small && !still ? Math.sin(time * 0.2) * 0.28 : 0;

    /* the closing section, over the same water */
    if (inDawn && !inFilm) {
      const q = clamp((y + H - dawnTop) / (dawnH + H * 0.2));
      water.draw({ T: mix(0.4, 0.19, ease(0.05, 0.75, q)), t: time, W, H, mx: mx + sway, my, rise: 1, z: mix(3, 4.5, q), bare: true });
      return;
    }

    /* ---- where to ---- */
    const x = clamp(at, 0, TOTAL), to = aim(x);
    if (cur.k === 2 && to.k === 2 && !leap && Math.abs(to.i - cur.i) <= 2 && Math.abs(to.i - cur.i) > 1) to.i = cur.i + Math.sign(to.i - cur.i);
    rest = phase === 0 ? rest + dt : 0;
    if (to.k === 2 && land) land.keep(phase === 1 || cur.k !== 2 ? to.i : cur.i);
    if (first) { first = false; cur = { k: to.k, i: to.i }; J = to.k === 0 ? to.p : 1; E = to.k === 1 ? to.p : 0; s = 0.34; cover = to.k === 2 ? 1 : 0; phase = to.k === 2 ? 2 : 0; }
    const same = cur.k === to.k && (cur.k !== 2 || cur.i === to.i);

    if (phase === 0 && !same && (cur.k !== 2 || rest > HOLD_S)) {
      if (cur.k === 0 && to.k === 1 && J > 0.985 && earth && earth.ready) { cur = { k: 1, i: 0 }; E = 0; }          // night sky to night sky
      else if (cur.k === 1 && to.k === 0 && E < 0.02) { cur = { k: 0, i: 0 }; J = 1; }
      else if (!(cur.k === 0 && to.k === 1 && J > 0.35) && !(cur.k === 1 && to.k === 0) && !(cur.k === 1 && to.k === 2 && to.i === 0 && E < 0.97)) phase = 1;
    }
    if (phase === 1) {
      cover = Math.min(1, cover + dt / CLOSE_S);
      if (cover === 1) {
        const okay = to.k === 0 || (to.k === 1 ? earth && earth.ready : land && land.ready(to.i)); held += dt;
        if (okay || (held > 6 && to.k !== 2)) { cur = { k: to.k, i: to.i }; phase = 2; held = 0; J = to.k === 0 ? to.p : 1; E = to.k === 1 ? to.p : 0; s = 0.06; }
      }
    } else if (phase === 2) {
      const okay = cur.k !== 2 || (land && land.ready(cur.i));
      if (okay) { cover = Math.max(0, cover - dt / OPEN_S); if (cover === 0) phase = 0; }
      else if (!same) cur = { k: to.k, i: to.i };
    }
    if (phase === 0 && same) leap = false;

    /* ---- walk inside the scene ---- */
    if (cur.k === 0) J = glide(J, to.k === 0 ? to.p : 1, dt, dt / LAGOON_S);
    if (cur.k === 1) E = glide(E, to.k === 1 ? to.p : to.k === 0 ? 0 : 1, dt, dt / FLIGHT_S);
    if (cur.k === 2) s = phase === 1 ? s : s < 0.33 ? s + (0.36 - s) * Math.min(1, dt * 2.4) : s + clamp((0.36 + 0.4 * to.p - s) * Math.min(1, flow * 0.9), -flow * 0.03, flow * 0.03);
    if (still && cur.k === 2) s = 0.42;
    tone = step(tone, cur.k === 2 ? 1 : 0, dt * 1.4);
    /* nobody scrolled: the evening comes by itself, slowly */
    evening = x < 0.06 ? Math.min(1, evening + flow / 26) : Math.max(0, evening - dt / 8);

    /* ---- words: they answer the scroll at once, the picture follows ---- */
    const c = ease(0, 1, cover), P0 = to.k === 0 ? to.p : 1, lagoonOn = cur.k === 0 ? 1 - ease(0.1, 0.6, cover) : 0;
    show(ui.hero, (1 - ease(0.05, 0.2, P0)) * (cur.k === 0 ? 1 : 0), -ease(0.03, 0.22, P0) * 40);
    show(ui.dusk, during(J, 0.24, 0.32, 0.44, 0.52) * (P0 > 0.12 ? 1 : 0) * lagoonOn, (0.38 - J) * 60);
    show(ui.wish, during(J, 0.68, 0.76, 1.2, 1.3) * (P0 > 0.5 ? 1 : 0) * lagoonOn);
    show(ui.clock, (1 - ease(0.6, 0.68, J)) * lagoonOn);
    show(ui.fly, cur.k === 1 ? during(E, 0.14, 0.28, 0.6, 0.72) * (1 - ease(0, 0.4, cover)) : 0);
    show(ui.skip, during(x, 0.5, 0.9, TOTAL - 0.3, TOTAL + 0.1) * (cur.k === 0 && J > 0.62 ? 0 : 1));
    ui.dest.forEach((d, i) => show(d, cur.k === 2 && cur.i === i && (phase !== 1 || cover < 1) ? 1 - ease(0.05, 0.5, cover) : 0));
    show(ui.rail, to.k === 2 ? 1 - ease(TOTAL + 0.3, TOTAL + 0.7, at) : 0);
    mark(to);

    /* ---- picture ---- */
    const covered = c > 0.995;
    if (cur.k === 0) {
      const rise = 1 - Math.pow(1 - clamp((now - ready) / 3000), 4), T = Math.max(mix(0, 1, ease(0.04, 0.74, J) * 0.98 + J * 0.02), evening * evening * (3 - 2 * evening) * 0.3);
      const z = ease(0.02, 0.78, J) * (small ? 1.8 : 5) + ease(0.6, 1, J) * 3, pitch = ease(0.56, 1, J) * 0.8;
      let fly = null, fa = 0;
      if (wish) { const u = (now - wish) / 1000, v = 0.3 + u * 0.95 + u * u * 0.05; fly = [Math.sin(u * 0.5) * 0.5, 1.05 + v, z + 6.6 + u * 0.55, 1.5]; fa = ease(0, 0.6, u) * (1 - ease(26, 34, u)); if (u > 34) wish = null; }
      if (!covered) water.draw({ T, t: time, W, H, mx: mx + sway, my, rise, z, pitch, sweep: -34 + (time * 0.09 % 1) * 120, wish: fly, wishA: fa, sink: 0 });
      const min = 1000 + Math.round(clamp(T / 0.98) * 262), txt = `${min / 60 | 0}:${String(min % 60).padStart(2, '0')}`;
      if (clockB && txt !== clockT) clockB.textContent = clockT = txt;
    } else if (cur.k === 1 && earth && earth.ready && !covered) flight(E);
    else if (cur.k === 2 && land && !covered) {
      const inn = ease(0, 0.34, s);
      land.draw({ i: cur.i, s, t: time, W, H, mx: mx + sway, my, dx: 0, dy: 0, z: mix(-1.5, 0, inn) + ease(0.25, 0.85, s) * 1.1 + c * (phase === 1 ? 0.5 : 0),
        f: Math.pow(1 - inn, 2.2) * 0.75 + (phase === 1 ? c * c * 0.6 : 0), fog: FOG, noise, top: small ? 170 : 108, sweep: (time * 0.12 % 1.9) - 0.45 });
    }
    if (cur.k !== 1 || cover > 0.3) [ui.a, ui.b, ui.plane].forEach((el) => { if (el) el.style.opacity = 0; });
    if (cover > 0.002 || (cur.k === 2 && !(land && land.ready(cur.i)))) {
      const m = cur.k === 2 && !(land && land.ready(cur.i)) ? 1.05 : c * 1.045;
      sky.draw({ W, H, t: time, m, z: zc * 8, a: blend(DUSK_A, DAY_A, tone), b: blend(DUSK_B, DAY_B, tone) });
    }
  }

  function flight(q) {
    const g = { lat: mix(-17, 9, ease(0.5, 1, q)), lon: mix(small ? 66 : 60, 99.5, ease(small ? 0.52 : 0.18, 0.96, q)),
      r: (small ? W * 0.86 : Math.max(W * 0.6, H * 0.92)) * mix(0.96, 1.1, q) * (1 + 1.5 * Math.pow(ease(0.66, 1.04, q), 2.2)), cx: W * 0.5, cy: 0, sun: mix(176, 150, q), sky: 0 };
    const rest = H * (small ? 0.45 : 0.33);
    g.cy = mix(H * 1.75, rest + g.r, ease(-0.05, 0.26, q)); g.cy = mix(g.cy, H * 0.62, ease(0.62, 1, q));
    const way = ease(0.2, 0.7, q);
    earth.draw({ W, H, t: time, g, mx: mx * 0.3, my: my * 0.3, noise, fly: way });
    const pin = (el, ll, o) => { if (!el) return; const p = earth.pt(g, ll[0], ll[1]); el.style.transform = `translate3d(${p[0].toFixed(1)}px,${p[1].toFixed(1)}px,0)`; el.style.opacity = p[2] > 0.04 ? o : 0; };
    pin(ui.a, TLV, during(q, 0.1, 0.18, 0.66, 0.74)); pin(ui.b, BKK, during(q, 0.56, 0.64, 0.92, 0.98));
    if (ui.plane) {
      const r = earth.route, f = way * (r.length - 1), i = Math.min(r.length - 2, f | 0), u = f - i, a = earth.pt(g, ...r[i]), b = earth.pt(g, ...r[i + 1]);
      ui.plane.style.transform = `translate3d(${mix(a[0], b[0], u).toFixed(1)}px,${mix(a[1], b[1], u).toFixed(1)}px,0) rotate(${Math.atan2(b[1] - a[1], b[0] - a[0]).toFixed(3)}rad)`;
      ui.plane.style.opacity = during(q, 0.17, 0.22, 0.7, 0.76);
    }
  }
  requestAnimationFrame(frame);

  /* for checks only */
  if (window.__shot) window.EWF = { at: (x) => { first = true; scrollTo({ top: top + x * unit, behavior: 'instant' }); }, go: (x) => scrollTo({ top: top + x * unit, behavior: 'instant' }),
    HERO, FLY, STEP, TOTAL, X0, PRE: 0, state: () => ({ k: cur.k, i: cur.i, J: +J.toFixed(3), E: +E.toFixed(3), s: +s.toFixed(3), cover: +cover.toFixed(2), phase, pic, taken }),
    tick: (ms, n = 1) => { byHand = true; for (let i = 0; i < n; i++) turnOver(last + ms); }, poster: (rise) => { byHand = true; water.draw({ T: 0, t: 7.3, W, H, mx: 0, my: 0, rise, z: 0, pitch: 0, sweep: 999, sink: 0 }); return canvas.toDataURL('image/png'); }, get land() { return land; }, get earth() { return earth; }, set q(v) { scale = v; measure(); } };
}
start();
