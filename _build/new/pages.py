"""The new pages: the hub of all cities, one page for every city, transfers and domestic flights, VIP. And the ten older attraction pages, refreshed."""
import re, json, html, math
from data import ROOT, REGIONS, city, cities
import parts as P
from parts import cta, wa, esc, plus, months, M12, WAI
from home import nav, assets, ver, cut
SITE = 'https://www.eastandwestltd2021.top/'
read = lambda p: (ROOT / p).read_text(encoding='utf-8')
MON = ['ינואר', 'פברואר', 'מרץ', 'אפריל', 'מאי', 'יוני', 'יולי', 'אוגוסט', 'ספטמבר', 'אוקטובר', 'נובמבר', 'דצמבר']
def chrome(depth):
    s = read('destinations/krabi-attractions.html' if depth else 'services.html'); a = s.index('<a class="skip"'); b = s.index('<main'); f = s.index('<footer'); g = s.index('</footer>') + 9
    return s[a:b], s[f:g]
def ldj(x): return f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>'
def crumbs(items): return ldj({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]})
def faqld(qs): return ldj({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub('<[^>]+>', '', a)}} for q, a in qs]})
def faq(qs, name='faq'): return ''.join(f'<details name="{name}"{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(qs))
def form(base, title, dest, msg, h='h2'):
    s = read('destinations/krabi-attractions.html') if base else read('services.html'); a = s.index('<section class="dawn'); t = s[a:s.index('</section>', a) + 10]
    t = re.sub(r'(<h2 class="h1 gt" id="plan-t">).*?(</h2>)', lambda m: m.group(1) + title + m.group(2), t, flags=re.S)
    t = re.sub(r'data-wa="[^"]*"', f'data-wa="{esc(msg)}"', t, count=1); t = re.sub(r'(name="destination"[^>]*value=")[^"]*"', lambda m: m.group(1) + esc(dest) + '"', t)
    return t.replace('<small>זמינים בין 08:00 ל־18:00</small>', '<small>בטלפון: 08:00 עד 18:00. מי שכבר בחופשה מקבל מענה 24/7.</small>')
def page(path, title, desc, main, ld='', og='media/og/home.jpg', js=('plus',), body='n in ink', pre=''):
    d = path.count('/'); b = '../' * d; head, foot = chrome(d); assert len(html.unescape(title)) <= 62, (len(html.unescape(title)), title); assert len(html.unescape(desc)) <= 158, (len(html.unescape(desc)), path)
    css = ''.join(f'<link rel="stylesheet" href="{b}w/{c}.css">' for c in ('site', 'film', 'home', 'dest', 'more', 'rooms', 'dark', 'plus'))
    scr = ''.join(f'<script src="{b}w/{j}.js" defer></script>' for j in ('core', 'night', 'map') + tuple(js) + ('forms', 'rooms'))
    u = SITE + path
    s = f'''<!doctype html>
<html lang="he" dir="rtl"><head><script>document.documentElement.classList.add("js")</script><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">
<meta name="google-site-verification" content="jbdfyqx05L6Dc3DEJvwRWzegS5uc-n772Xt03JmfX0M"><link rel="canonical" href="{u}">
<meta property="og:type" content="website"><meta property="og:site_name" content="East &amp; West"><meta property="og:locale" content="he_IL"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{u}"><meta property="og:image" content="{SITE}{og}"><meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#02131B"><link rel="icon" type="image/png" sizes="32x32" href="{b}favicon-32.png"><link rel="icon" type="image/png" sizes="512x512" href="{b}icon-512.png"><link rel="apple-touch-icon" href="{b}apple-touch-icon.png">
<link rel="preload" href="{b}w/f/serif-he.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="{b}w/f/sans-he.woff2" as="font" type="font/woff2" crossorigin>{pre}
{css}
<script type="speculationrules">{{"prefetch":[{{"where":{{"href_matches":"/*"}},"eagerness":"moderate"}}]}}</script>
{ld}</head><body class="{body}">
{head}<main id="main">
{main}
</main>
{foot}
{scr}
</body></html>
'''
    (ROOT / path).write_text(assets(nav(s, b)), encoding='utf-8'); return path

# ---------- pieces shared by the city pages ----------
def items(c, b):
    out = ''
    for a in c['attractions']:
        x = ''.join(f'<div><dt>{k}</dt><dd>{esc(v)}</dd></div>' for k, v in (('כמה זמן', a['time']), ('מתי', a['best']), ('טיפ', a['tip'])) if v)
        out += f'<li data-c="{a["cat"]}"><label><input type="checkbox" value="{esc(a["he"])}"><div><h3>{esc(a["he"])}</h3><small><bdi dir="ltr">{esc(a["en"])}</bdi>, {a["cat"]}</small></div><div class="pk-x"><p>{esc(a["why"])}{"" if a["why"].endswith((".", "?")) else "."}</p><dl>{x}</dl></div></label></li>'
    return out
def filters(c): return '<div class="pk-f" role="group" aria-label="סינון"><button type="button" aria-pressed="true">הכול</button>' + ''.join(f'<button type="button" aria-pressed="false" data-c="{k}">{k}</button>' for k in dict.fromkeys(a['cat'] for a in c['attractions'])) + '</div>'
def arrive(c, b): return f'<section class="aw" aria-labelledby="aw-t"><div class="wrap"><h2 class="t1 gt" id="aw-t">איך מגיעים ל{c["he"]}</h2>{board(c)}<p class="aw-p">את כל הדרך אפשר להזמין אצלנו יחד עם המלון. <a class="tl" href="{b}thailand-transfers.html#to-{c["slug"]}">עוד על העברות וטיסות פנים</a></p></div></section>'
HOW = {'טיס': 'M3 13.500l18-7.500-4.500 12-4-3.500-3 3v-4.500L17 9.500', 'מעבורת': 'M3 14.500h18l-2.500 4.500h-13zM6 14.500v-4h9l3 4M9 10.500V7h4v3.500', 'סירה': 'M3 14.500h18l-2.500 4.500h-13zM12 14.500V4l6 8h-6', 'רכבת': 'M7 4h10a2 2 0 0 1 2 2v9a3 3 0 0 1-3 3H8a3 3 0 0 1-3-3V6a2 2 0 0 1 2-2zM5 11h14M8 21l1.500-3M16 21l-1.500-3M9 14.500h.1M15 14.500h.1'}
CAR = 'M4 16v-3.500L6 7.500h12l2 5V16M3 16h18v2.500h-3M6 18.500H3V16M8 18.500h8M4.500 12.500h15'
def icon(how): return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + next((v for k, v in HOW.items() if k in how), CAR) + '"/></svg>'
def board(c):
    r = ''.join(f'<li><b>מ{esc(a["from"])}</b><span class="bh">{icon(a["how"])}{esc(a["how"])}</span><strong>{esc(a["time"])}</strong><small>{esc(a["note"])}</small></li>' for a in c['arrive'])
    return f'<ul class="wb" aria-label="דרכים להגיע ל{esc(c["he"])}">{r}</ul>'
NEXT = {'ayutthaya': ['bangkok', 'kanchanaburi', 'khao-yai'], 'kanchanaburi': ['bangkok', 'ayutthaya', 'hua-hin'], 'khao-yai': ['bangkok', 'ayutthaya', 'pattaya'], 'chiang-rai': ['chiang-mai', 'pai', 'phuket'], 'pai': ['chiang-mai', 'chiang-rai', 'bangkok'], 'sukhothai': ['chiang-mai', 'bangkok', 'ayutthaya'], 'khao-sok': ['khao-lak', 'krabi', 'phuket'], 'koh-lanta': ['krabi', 'phi-phi', 'koh-lipe'], 'koh-lipe': ['koh-lanta', 'krabi', 'phuket'], 'koh-tao': ['koh-samui', 'koh-phangan', 'bangkok'], 'koh-samet': ['pattaya', 'bangkok', 'koh-chang'], 'koh-chang': ['koh-kood', 'pattaya', 'bangkok'], 'koh-kood': ['koh-chang', 'pattaya', 'bangkok']}
def spot(c): return json.dumps({'xy': c['xy'], 'he': c['he'], 'near': [[o['he'], *o['xy']] for o in cities() if o['slug'] != c['slug'] and math.hypot(o['xy'][0] - c['xy'][0], o['xy'][1] - c['xy'][1]) < 130]}, ensure_ascii=False, separators=(',', ':'))
def tile(c, b, eager=False):
    pic = f'<img src="{b}{c["pic"]}" alt="{esc(c["alt"])}" loading="lazy" decoding="async">' if c.get('pic') else f'<svg class="gh-m" data-spot="{esc(spot(c))}" role="img" aria-label="{esc(c["he"])} על המפה"></svg>'
    top = ', '.join(a['he'] for a in c['attractions'][:3])
    return f'<li><a href="{b}{c["page"]}"><span class="cx-p">{pic}</span><b class="gt">{c["he"]}</b><span class="cx-h">{esc(c["hook"])}</span><small>{esc(c["days"])}. {esc(top)}</small></a></li>'
def season_he(ms):
    if len(ms) == 12: return 'כל השנה'
    return ', '.join(MON[m - 1] for m in ms)
def qs(c):
    he = c['he']; a = c['attractions']; r = c['arrive']
    kids = [x['he'] for x in a if 'משפחות' in (x.get('for') or [])]
    out = [(f'כמה ימים צריך ב{he}?', f'{c["days"]}. {c["hook"]}.'),
           (f'מתי כדאי להגיע ל{he}?', c['season'].rstrip('.') + '.'),
           (f'מה לא מפספסים ב{he}?', f'{a[0]["he"]}, {a[1]["he"]} ו{a[2]["he"]}. ' + a[0]['why'].rstrip('.') + '.'),
           (f'איך מגיעים ל{he}?', '. '.join(f'מ{x["from"]}: {x["how"]}, {x["time"]}' for x in r[:3]) + '. את ההעברות והכרטיסים מזמינים אצלנו יחד עם המלון.')]
    if len(kids) >= 2: out.append((f'{he} מתאים למשפחות עם ילדים?', f'כן. עם ילדים כדאי להתחיל מ{kids[0]} ומ{kids[1]}. כתבו לנו את הגילים, ונתאים מלון וקצב.'))
    return out
def city_page(slug):
    c = city(slug); b = '../'; he = c['he']; n = len(c['attractions']); Q = qs(c); path = c['page']
    pic = f'<picture><img src="{b}{c["pic"]}" alt="{esc(c["alt"])}" decoding="async" fetchpriority="high"></picture><span class="pcap">{esc(c["alt"])}</span>' if c.get('pic') else f'<svg class="gh-m" data-spot="{esc(spot(c))}" role="img" aria-label="{esc(he)} על המפה"></svg>'
    note = f'<dt>חשוב לדעת</dt><dd>{esc(c["note"])}</dd>' if c.get('note') else ''
    seen = []; tips = ''
    main = f'''<header class="ah nw"><div class="ah-t"><h1>מה עושים ב{he}</h1><p class="lead">{esc(c["hook"])}.</p><dl class="ah-f"><div><dt>כמה זמן</dt><dd>{esc(c["days"])}</dd></div><div><dt>מתי</dt><dd>{esc(c["season"])}</dd></div></dl>{months(c["best_months"])}<div class="acts">{cta('הצעה ל' + he, f'היי, נשמח להצעה לחופשה ב{he}.', 'עמוד ' + he, skip='where')}<a class="ob" href="{b}thailand-attractions.html">כל הערים</a></div></div><div class="ah-p">{pic}</div></header>
<section class="pk" data-name="{he}"><div class="wrap"><h2 class="t2">סמנו מה שאהבתם, ונבנה סביבו את הטיול</h2>{filters(c)}<ul class="pk-l">{items(c, b)}</ul></div></section>
{arrive(c, b)}
<section class="know" id="faq"><div class="wrap know-in"><div class="tips"><h2 class="t2" style="margin-bottom:26px">כדאי לדעת</h2><dl>{note}<dt>העונה</dt><dd>{esc(c["season"])}</dd><dt>הדרך לשם</dt><dd>{esc(c["arrive"][0]["note"] or c["arrive"][0]["how"] + ", " + c["arrive"][0]["time"])}</dd><dt>לפני שיוצאים</dt><dd>שעות הפתיחה והשיט משתנות לפי עונה וחגים. מי שמזמין אצלנו מקבל לפני הטיסה מה פתוח בתאריכים שלו.</dd></dl></div><div class="faq"><h2 class="t2" style="margin-bottom:22px">שאלות ששואלים אותנו</h2>{faq(Q)}</div></div></section>
<section class="cx" aria-labelledby="ct-t"><div class="wrap"><h2 class="t1 gt" id="ct-t">לאן ממשיכים מ{he}</h2><ul class="cx-l by3">{''.join(tile(city(k), b) for k in NEXT[slug])}</ul></div></section>
<div class="bar" role="region" aria-label="המקומות שסימנתם" inert><div class="wrap"><b></b><a class="gb s" target="_blank" rel="noopener" href="{wa()}">{WAI}לשלוח לנו את הרשימה</a></div></div>
{form(b, f'נתכנן לכם את {he}', f'{he}, תאילנד', f'היי, אשמח להצעה ל{he}:')}'''
    title = f'מה לעשות ב{he}: {n} מקומות, מתי להגיע ואיך | East &amp; West'
    if len(html.unescape(title)) > 62: title = f'מה לעשות ב{he}: {n} מקומות וטיפים | East &amp; West'
    desc = f'{c["hook"]}. {n} מקומות ב{he} עם זמן, עונה וטיפ, ואיך מגיעים לשם. מסמנים מה שאהבתם ומקבלים הצעה.'
    if len(desc) > 158: desc = f'{n} מקומות ב{he} עם זמן, עונה וטיפ לכל אחד, ואיך מגיעים לשם. מסמנים מה שאהבתם ומקבלים הצעה תוך 24 שעות.'
    ld = crumbs([('דף הבית', ''), ('מה עושים בתאילנד', 'thailand-attractions.html'), (f'מה עושים ב{he}', path)]) + faqld(Q) + ldj({"@context": "https://schema.org", "@type": "ItemList", "name": f"מה עושים ב{he}", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": a['he']} for i, a in enumerate(c['attractions'])]})
    return page(path, title, esc(desc), main, ld, js=('dest', 'plus'))

# ---------- the ten older attraction pages: same page, better list ----------
def refresh(slug):
    c = city(slug); p = ROOT / c['page']; s = p.read_text(encoding='utf-8'); b = '../'; n = len(c['attractions'])
    a = s.index('<div class="pk-f"'); s = cut(s, a); s = s[:a] + filters(c) + s[a:]
    a = s.index('<ul class="pk-l">'); s = cut(s, a); s = s[:a] + f'<ul class="pk-l">{items(c, b)}</ul>' + s[a:]
    if 'class="aw"' in s: a = s.index('<section class="aw"'); s = cut(s, a)
    a = s.index('<section class="know"'); s = s[:a] + arrive(c, b) + s[a:]
    s = re.sub(r'(<title>[^<]*?)\d+ מקומות', lambda m: f'{m.group(1)}{n} מקומות', s, count=1); s = re.sub(r'(<meta property="og:title" content="[^"]*?)\d+ מקומות', lambda m: f'{m.group(1)}{n} מקומות', s, count=1)
    def il(m):
        d = json.loads(m.group(1))
        if d.get('@type') == 'ItemList': d['itemListElement'] = [{"@type": "ListItem", "position": i + 1, "name": x['he']} for i, x in enumerate(c['attractions'])]
        if d.get('@type') == 'BreadcrumbList' and len(d['itemListElement']) == 3 and d['itemListElement'][1]['name'] != 'מה עושים בתאילנד': pass
        return ldj(d)
    s = re.sub(r'<script type="application/ld\+json">(.*?)</script>', il, s, flags=re.S)
    if 'w/plus.css' not in s: s = s.replace('w/dark.css', 'w/dark.css', 1); s = re.sub(r'(<link rel="stylesheet" href="\.\./w/dark\.css[^>]*>)', r'\1<link rel="stylesheet" href="../w/plus.css">', s, count=1)
    if 'w/plus.js' not in s: s = re.sub(r'(<script src="\.\./w/rooms\.js[^>]*></script>)', r'<script src="../w/map.js" defer></script>\1<script src="../w/plus.js" defer></script>' if 'w/map.js' not in s else r'\1<script src="../w/plus.js" defer></script>', s, count=1)
    if 'thailand-attractions.html">כל הערים' not in s: s = re.sub(r'(<p class="crumb">.*?</p>)', lambda m: m.group(1) + f'<p class="crumb"><a href="{b}thailand-attractions.html">כל הערים בתאילנד</a></p>', s, count=1, flags=re.S)
    p.write_text(s, encoding='utf-8'); return c['page'], n

# ---------- the hub ----------
def hub():
    C = cities(); n = sum(len(c['attractions']) for c in C)
    g = P.guide('phuket').replace('<div class="cg-g">', '<h2 class="vh">בוחרים עיר</h2><div class="cg-g">').replace('<h2 class="h1 gt" id="gd-t">מה עושים בתאילנד, עיר אחרי עיר</h2>', '<h1 class="h1 gt" id="gd-t">מה עושים בתאילנד, עיר אחרי עיר</h1>').replace('class="cg"', 'class="cg top1"')
    Q = [('כמה ימים צריך לטיול ראשון בתאילנד?', 'בין 12 ל־16 לילות. זה מספיק לבנגקוק, לצפון ולחוף אחד, בלי לארוז כל יום. בתשעה לילות בוחרים עיר אחת וחוף אחד.'),
         ('איזה חוף מתאים לחודש שלנו?', 'בחוף המערבי, בפוקט, בקרבי ובפי פי, הכי נעים מנובמבר עד אפריל. במפרץ, בקו סמוי, בקו פאנגאן ובקו טאו, מינואר עד ספטמבר.'),
         ('צריך להזמין אטרקציות מראש?', 'חלק כן. ימי שיט לאיי סימילאן, מקלטי פילים וסדנאות בישול מתמלאים בעונה. מי שמזמין אצלנו מקבל אותם סגורים לפני הטיסה.'),
         ('מה עושים עם הרשימה שסימנתי?', 'שולחים אותה אלינו בוואטסאפ בלחיצה אחת. אנחנו מסדרים אותה למסלול עם מלונות, העברות וטיסות פנים, ושולחים הצעה תוך 24 שעות.')]
    grid = ''.join(f'<h3 class="cx-r">{r}</h3><ul class="cx-l">{"".join(tile(city(k), "") for k in ks)}</ul>' for r, ks in REGIONS)
    main = f'''{g}
<section class="cx" aria-labelledby="ct-t"><div class="wrap"><h2 class="t1 gt" id="ct-t">כל {len(C)} הערים והאיים</h2>{grid}</div></section>
<section class="know" id="faq"><div class="wrap know-in"><div class="tips"><h2 class="t2" style="margin-bottom:26px">לפני שמתחילים לסמן</h2><dl><dt>שלושה מקומות ביום, לא יותר</dt><dd>החום והמרחקים מאטים. מקום בבוקר, מנוחה בצהריים ומקום לפנות ערב.</dd><dt>מקדשים</dt><dd>כתפיים וברכיים מכוסות, ונעליים שקל לחלוץ. זה נכון בכל הארץ.</dd><dt>פילים</dt><dd>אנחנו ממליצים רק על מקומות בלי רכיבה ובלי מופעים.</dd><dt>ים</dt><dd>בעונת הגשמים שייטים מתבטלים. משאירים יום גמיש בתוכנית.</dd></dl></div><div class="faq"><h2 class="t2" style="margin-bottom:22px">שאלות ששואלים אותנו</h2>{faq(Q)}</div></div></section>
{P.LIST}
{form('', 'מהרשימה שלכם למסלול', 'תאילנד', 'היי, אשמח להצעה לתאילנד:')}'''
    ld = crumbs([('דף הבית', ''), ('מה עושים בתאילנד', 'thailand-attractions.html')]) + faqld(Q) + ldj({"@context": "https://schema.org", "@type": "ItemList", "name": "מה עושים בתאילנד, עיר אחרי עיר", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": c['he'], "url": SITE + c['page']} for i, c in enumerate(C)]})
    return page('thailand-attractions.html', f'מה לעשות בתאילנד: {n} המלצות ב־{len(C)} ערים ואיים | East &amp; West', f'המדריך לאטרקציות בתאילנד, עיר אחרי עיר: בנגקוק, פוקט, צ׳יאנג מאי, קו סמוי ועוד 19. לכל מקום כמה זמן, מתי להגיע וטיפ, ורשימה ששולחים בוואטסאפ.', main, ld)

# ---------- transfers and domestic flights ----------
AIR = {'bkk': ('בנגקוק', 13.75, 100.5), 'hkt': ('פוקט', 8.11, 98.32), 'kbv': ('קרבי', 8.10, 98.99), 'usm': ('קו סמוי', 9.55, 100.06), 'cnx': ('צ׳יאנג מאי', 18.77, 98.96), 'cei': ('צ׳יאנג ראי', 19.95, 99.88), 'urt': ('סוראט תאני', 9.13, 99.14), 'utp': ('פאטאיה', 12.68, 101.0)}
FLY = [('bkk', 'hkt', 'כשעה ו־25 דקות'), ('bkk', 'kbv', 'כשעה ו־20 דקות'), ('bkk', 'usm', 'כשעה ורבע'), ('bkk', 'cnx', 'כשעה ורבע'), ('bkk', 'cei', 'כשעה ו־20 דקות'), ('bkk', 'urt', 'כשעה ורבע'), ('cnx', 'hkt', 'כשעתיים'), ('cnx', 'usm', 'כשעה ו־50 דקות'), ('hkt', 'usm', 'כשעה'), ('utp', 'usm', 'כשעה'), ('utp', 'hkt', 'כשעה וארבעים')]
def transfers():
    pts = {k: [n, round(47.6748407 * lo - 4618.4096558, 1), round(-48.41207935 * la + 1075.13480176, 1)] for k, (n, la, lo) in AIR.items()}
    fl = ''.join(f'<li data-f="{a}-{b}"><b>{AIR[a][0]}</b><i aria-hidden="true"></i><b>{AIR[b][0]}</b><strong>{t}</strong></li>' for a, b, t in FLY)
    chips = ''.join(f'<div role="group" aria-label="{r}"><h3>{r}</h3>' + ''.join(f'<button type="button" data-to="{k}" aria-pressed="{"true" if k == "phuket" else "false"}">{city(k)["he"]}</button>' for k in ks) + '</div>' for r, ks in REGIONS)
    boards = ''.join(f'<article id="to-{c["slug"]}"{"" if c["slug"] == "phuket" else " hidden"}><h3 class="t2">ל{c["he"]}</h3>{board(c)}<div class="al-c">{cta("הצעה עם כל הדרך ל" + c["he"], "היי, נשמח להצעה לחופשה ב" + c["he"] + ", כולל העברות וטיסות פנים.", "העברות", skip="where")}<a class="tl" href="{c["page"]}">מה עושים ב{c["he"]}</a></div></article>' for c in cities())
    Q = [('מי אוסף אותנו משדה התעופה?', 'נהג פרטי, עם שלט שעליו השם שלכם. הרכב רק שלכם, וממשיכים בו ישר למלון. בהצעה כתוב מי אוסף אתכם, מאיפה ומתי.'),
         ('ומה קורה אם הטיסה מתאחרת?', 'כותבים לאיש הקשר שלכם. הוא מכיר את ההזמנה, מעדכן את הנהג ובודק אם צריך להזיז טיסת פנים או מעבורת.'),
         ('אפשר להזמין רק העברות, בלי מלון?', 'כן. גם מי שכבר קנה טיסה או מלון יכול לסגור אצלנו העברות, טיסות פנים ומעבורות.'),
         ('נוסעים עם תינוק או ילדים?', 'כתבו לנו את הגילים ואת מספר המזוודות. נתאים את גודל הרכב, ונבדוק כיסא מתאים מול חברת ההסעות ביעד.'),
         ('כמה זמן להשאיר בין טיסה לטיסה בבנגקוק?', 'כשהכרטיסים נפרדים, לפחות שלוש שעות. בבנגקוק שני שדות תעופה, ומי שעובר ביניהם צריך לפחות ארבע.')]
    tips = [('שני שדות תעופה בבנגקוק', 'סוברנבומי ודון מואנג רחוקים זה מזה. לפני שקונים טיסת המשך בודקים מאיזה מהם היא יוצאת.'), ('מזוודות', 'בחברות זולות כלול לרוב רק תיק יד קטן. את המזוודה מוסיפים מראש, וזה כתוב בהצעה שלנו.'), ('הים קובע', 'במערב ייתכנו ביטולי שיט ממאי עד אוקטובר, ובמפרץ מאוקטובר עד דצמבר. לא קובעים מעבורת ביום של הטיסה הביתה.'), ('חגים ועונה', 'בסוף דצמבר, בראש השנה הסיני ובאפריל הכול מתמלא. טיסות פנים ומעבורות סוגרים מוקדם.')]
    main = f'''<header class="tf"><div class="wrap al-g"><div class="tf-t"><h1 class="h1 gt">העברות וטיסות פנים בתאילנד</h1><p class="sub">מהמטוס לרכב, מהרכב למעבורת ומהמעבורת למלון. אנחנו מתאמים את כל הדרך, ואתם רק עולים.</p><ul class="vp-l"><li>נהג פרטי עם השם שלכם</li><li>טיסות פנים לפי שעת הנחיתה</li><li>מעבורות וסירות לאיים</li><li>איש קשר אחד בעברית</li></ul><div class="al-c">{cta('לקבל הצעה עם כל ההעברות', 'היי, נשמח להצעה לחופשה בתאילנד, כולל העברות וטיסות פנים.', 'העברות')}</div></div>{P.sign('')}</div></header>
<section class="to" aria-labelledby="to-t"><div class="wrap"><div class="hd"><h2 class="h1 gt" id="to-t">לאן אתם צריכים להגיע?</h2><p class="sub">בוחרים יעד ורואים את כל הדרכים אליו. הזמנים משוערים, ותלויים בתנועה, בים ובלוח הטיסות.</p></div><div class="cg-c to-c">{chips}</div><div class="to-b" aria-live="polite">{boards}</div></div></section>
<section class="ax" aria-labelledby="ar-t"><div class="wrap ax-g"><div class="ax-m"><svg data-air='{json.dumps({"p": pts, "f": [[a, b] for a, b, _ in FLY]}, ensure_ascii=False)}' role="img" aria-label="מפת טיסות הפנים בתאילנד"></svg></div><div><h2 class="h1 gt" id="ar-t">שעה בטיסה, במקום יום בכביש</h2><p class="sub">זמן הטיסה עצמה, בערך. חברות התעופה והלוחות משתנים, ולכן הטיסה המדויקת, עם השעות והכבודה, כתובה בהצעה שלכם.</p><ul class="fl-l">{fl}</ul></div></div></section>
<section class="know" id="faq"><div class="wrap know-in"><div class="tips"><h2 class="t2" style="margin-bottom:26px">כדאי לדעת</h2><dl>{''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in tips)}</dl></div><div class="faq"><h2 class="t2" style="margin-bottom:22px">שאלות ששואלים אותנו</h2>{faq(Q)}</div></div></section>
{form('', 'נתאם לכם את כל הדרך', 'תאילנד', 'היי, אשמח להצעה כולל העברות וטיסות פנים:')}'''
    ld = crumbs([('דף הבית', ''), ('העברות וטיסות פנים', 'thailand-transfers.html')]) + faqld(Q)
    return page('thailand-transfers.html', 'העברות וטיסות פנים בתאילנד: נהג פרטי ומעבורות | East &amp; West', 'נהג פרטי עם שלט בשדה התעופה, טיסות פנים, מעבורות וסירות בין היעדים בתאילנד. כמה זמן לוקחת כל דרך ל־23 ערים ואיים, והצעה אחת לכול.', main, ld)

# ---------- VIP ----------
def vip():
    steps = [('בבית', 'שיחה אחת', 'מספרים לנו מה חשוב לכם: מושב, מיטה, אוכל, קצב, חגיגה. את זה לא תצטרכו להסביר שוב.'), ('באוויר', 'מחלקת עסקים או ראשונה', 'בוחרים יחד חברה, מסלול ושעות. אם יש עצירה, בודקים מה מחכה לכם בה.'), ('בנחיתה', 'השם שלכם על השלט', 'נהג פרטי מחכה, המזוודות עולות לרכב, ואתם נוסעים ישר לווילה או לטיסת הפנים.'), ('במלון', 'וילה או סוויטה', 'עם בריכה פרטית, מול הים או בלב בנגקוק. שולחים לכם כמה אפשרויות, ואת ההבדל ביניהן.'), ('בים', 'סירה רק שלכם', 'יוצאים מוקדם, לפני הסירות של הטיולים, ובוחרים איפה עוצרים. כשהים לא מתאים, יש תוכנית אחרת.'), ('כל הזמן', 'מישהו אחד לכתוב לו', 'שולחן לערב, טיפול בספא, שינוי בתוכנית. כותבים בעברית לאיש הקשר, 24/7 כל עוד אתם בחופשה.')]
    li = ''.join(f'<li><small>{a}</small><h3 class="h3">{b}</h3><p>{c}</p></li>' for a, b, c in steps)
    Q = [('מה כלול בשירות VIP?', 'אתם מרכיבים אותו. מחלקת עסקים או ראשונה, נהג ורכב פרטי, טיסות פנים, וילה או סוויטה, סירה פרטית וליווי 24/7. מה שבחרתם כתוב בהצעה, עם המחיר, לפני שמאשרים.'),
         ('אפשר לקחת רק חלק מהשירותים?', 'כן. יש מי שטס במחלקת תיירים ומשקיע בווילה, ויש מי שרוצה רק נהג וסירה פרטית. אין חבילת חובה.'),
         ('אפשר מסלול מהיר בשדה התעופה, מסוק או שף פרטי?', 'תלוי ביעד ובתאריך. כתבו לנו מה אתם רוצים, ונבדוק זמינות מול הספק המקומי לפני שאנחנו מבטיחים.'),
         ('זה מתאים גם לנסיעת עסקים או לקבוצה?', 'כן. לנסיעות עסקים, לחגיגות משפחתיות ולקבוצות אנחנו מתאמים טיסות, רכבים, אירוח וארוחות ביחד.')]
    pk = re.search(r'<li class="pc">(?:(?!<li class="pc">).)*?תאילנד בשירות VIP.*?</li>(?=<li class="pc">|</ul>)', P.packs(), re.S).group(0)
    main = f'''<header class="vp vh1"><div class="vp-pic" aria-hidden="true"><picture><source type="image/avif" srcset="media/p2/biz-suite-1600.avif" media="(min-width:900px)"><source type="image/avif" srcset="media/p2/biz-suite-1100.avif"><img src="media/p2/biz-suite-1100.webp" alt="" fetchpriority="high" decoding="async"></picture></div><div class="wrap vp-in"><p class="vp-w gt" aria-hidden="true">VIP</p><h1 class="h2">חופשת VIP בתאילנד, מהמטוס ועד הווילה</h1><p class="sub">אדם אחד מכיר את הבקשות שלכם, ומתאם כל שלב לפני שהגעתם אליו.</p><div class="al-c">{cta('לתכנן חופשת VIP', 'היי, נשמח להצעה לחופשת VIP בתאילנד.', 'עמוד VIP')}<a class="ob" href="#how">איך זה נראה</a></div></div></header>
<section class="vs2" id="how" aria-labelledby="vs-t"><div class="wrap"><h2 class="h1 gt" id="vs-t">שישה רגעים שלא תצטרכו לחשוב עליהם</h2><ol class="vs-l">{li}</ol></div></section>
<section class="vk" aria-labelledby="vk-t"><div class="wrap vk-g"><div><h2 class="h1 gt" id="vk-t">מסלול VIP לדוגמה</h2><p class="sub">עשרה לילות, שלושה יעדים, ונהג בכל אחד מהם. משנים הכול: ימים, מקומות, סדר ורמה.</p><p class="sub">מחפשים קצב אחר? ראו את <a class="tl" href="index.html#packs">כל המסלולים המוכנים</a>, וכתבו לנו שאתם רוצים אותו ברמת VIP.</p></div><ul class="vk-c">{pk}</ul></div></section>
<section class="know" id="faq"><div class="wrap know-in"><div class="tips"><h2 class="t2" style="margin-bottom:26px">מה בודקים בשבילכם</h2><dl><dt>המושב</dt><dd>לא כל מחלקת עסקים נפתחת למיטה. בודקים את סוג המטוס לפני שמציעים.</dd><dt>הווילה</dt><dd>מרחק מהים, פרטיות, ואם הבריכה באמת רק שלכם.</dd><dt>הסירה</dt><dd>מצב הים באותו חודש, ומה קורה אם לא יוצאים.</dd></dl></div><div class="faq"><h2 class="t2" style="margin-bottom:22px">שאלות ששואלים אותנו</h2>{faq(Q)}</div></div></section>
{form('', 'ספרו לנו מה חשוב לכם', 'תאילנד, VIP', 'היי, אשמח להצעה לחופשת VIP בתאילנד:')}'''
    ld = crumbs([('דף הבית', ''), ('שירות VIP', 'vip.html')]) + faqld(Q)
    return page('vip.html', 'חופשת VIP בתאילנד: עסקים, וילה ונהג פרטי | East &amp; West', 'חופשת VIP בתאילנד בתפירה אישית: מחלקת עסקים או ראשונה, נהג פרטי, וילה עם בריכה, סירה פרטית ואיש קשר אחד בעברית 24/7.', main, ld)
def build():
    made = [hub(), transfers(), vip()] + [city_page(s) for s in NEXT]
    old = [refresh(s) for s in ('bangkok', 'chiang-mai', 'phuket', 'krabi', 'phi-phi', 'khao-lak', 'koh-samui', 'koh-phangan', 'hua-hin', 'pattaya')]
    return made, old
if __name__ == '__main__':
    m, o = build(); print(len(m), m); print(o)
