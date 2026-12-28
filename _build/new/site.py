"""Site-wide upkeep: the menu and footer on every page, checked corrections, file versions, sitemap."""
import re, json, glob, pathlib, datetime
from data import ROOT, cities
from home import nav, assets
SITE = 'https://www.eastandwestltd2021.top/'
PAGES = [p for p in sorted(ROOT.glob('*.html')) + sorted((ROOT / 'destinations').glob('*.html')) if not p.name.startswith('google') and p.name not in ('how.html', 'logo-options.html')]
def fixes():
    """corrections that came out of the fact check of 28 Dec 2026: [file, old text, new text]"""
    out = []; F = json.load(open(ROOT / '_build/data/fixes.json', encoding='utf-8'))
    for f, a, b in F:
        p = ROOT / f; s = p.read_text(encoding='utf-8'); n = 0 if a in b and b in s else s.count(a)  # once only: some new texts begin with the old one
        if n: p.write_text(s.replace(a, b), encoding='utf-8')
        out.append((f, n, a[:40], b[:30] if not n and s.count(b) else ''))
    return out
def all_pages():
    n = 0
    for p in PAGES:
        s = p.read_text(encoding='utf-8'); b = '../' * (len(p.relative_to(ROOT).parts) - 1)
        if p.name == '404.html': b = '/'
        t = assets(nav(s, b)).replace('זמינים בין 08:00 ל־18:00</small>', 'בטלפון: 08:00 עד 18:00. מי שכבר בחופשה מקבל מענה 24/7.</small>')
        if t != s: p.write_text(t, encoding='utf-8'); n += 1
    return n
def sitemap():
    p = ROOT / 'sitemap.xml'; s = p.read_text(encoding='utf-8'); have = set(re.findall(r'<loc>([^<]+)</loc>', s)); day = '2026-12-28'; add = ''
    for q in PAGES:
        u = SITE + str(q.relative_to(ROOT)); 
        if q.name in ('404.html', 'index.html') or u in have or 'noindex' in q.read_text(encoding='utf-8')[:3000]: continue
        add += f'  <url><loc>{u}</loc><lastmod>{day}</lastmod></url>\n'
    if add: s = s.replace('</urlset>', add + '</urlset>'); p.write_text(s, encoding='utf-8')
    return add.count('<url>'), len(re.findall('<loc>', s))
TITLES = {'index.html': 'חופשה בתאילנד: טיסות, מלונות, העברות ו־VIP | East &amp; West', 'ski.html': 'חופשות סקי באירופה: אתרים, עונה ומה כלול | East &amp; West',
          'destinations/europe.html': 'יעדים באירופה: פריז, רומא, ברצלונה ופראג | East &amp; West', 'destinations/index.html': 'חופשה בתאילנד: כל היעדים, מפוקט עד צ׳יאנג מאי | East &amp; West',
          'destinations/phi-phi.html': 'איי פי פי: מלונות, מאיה ביי ואיך מגיעים | East &amp; West'}
LONG = 'רשימת המקומות, טיולי יום וטיפים, עם אפשרות לסמן מה שאהבתם ולקבל הצעה.'
def seo():
    """titles up to 60 characters and descriptions up to 155, so search results show them whole"""
    n = 0
    for p in PAGES:
        s = t = p.read_text(encoding='utf-8'); k = str(p.relative_to(ROOT)); m = re.search(r'<title>(.*?)</title>', s, re.S)
        if k in TITLES and m: t = t.replace(m[1], TITLES[k])
        t = t.replace(LONG, 'מקומות, טיולי יום וטיפים, ואפשר לבקש הצעה.').replace(' מסמנים מה שאהבתם ומקבלים הצעה."', ' מסמנים ומקבלים הצעה."')
        if t != s: p.write_text(t, encoding='utf-8'); n += 1
    return n
ARROWS = '<div class="wrap deck-f"><button class="arr" type="button" data-prev aria-label="לעיר הקודמת"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button><button class="arr" type="button" data-next aria-label="לעיר הבאה"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button></div>'
def repairs():
    """defects confirmed in the check of 28 Dec 2026 that live in the page text itself"""
    n = 0
    for p in PAGES:
        s = t = p.read_text(encoding='utf-8'); k = str(p.relative_to(ROOT))
        t = t.replace('type="tel" inputmode="tel" minlength="8" maxlength="24" required', 'type="tel" inputmode="tel" pattern="[0-9+\\(\\)\\-\\s]{9,24}" title="מספר טלפון, לפחות 9 ספרות" maxlength="24" required')
        t = t.replace('placeholder="איך קוראים לכם" required', 'placeholder="איך קוראים לכם" pattern=".*\\S.*" title="איך קוראים לכם" required')
        if k == 'destinations/europe.html' and 'data-prev' not in t: t = t.replace('</a></li></ul></section><section class="sec" id="short">', '</a></li></ul>' + ARROWS + '</section><section class="sec" id="short">', 1)
        if k == 'ski.html' and '</header><canvas class="snow"' in t: t = t.replace('</header><canvas class="snow" aria-hidden="true"></canvas>', '</header>', 1).replace('<div class="stg">', '<div class="stg"><canvas class="snow" aria-hidden="true"></canvas>', 1)
        if k == 'why.html' and 'טיסה מתל אביב, לפי אורך' not in t: t = t.replace('<h3>עד שלוש שעות טיסה', '<h2 class="vh">טיסה מתל אביב, לפי אורך</h2><h3>עד שלוש שעות טיסה', 1)
        if t != s: p.write_text(t, encoding='utf-8'); n += 1
    return n
def forms():
    """a form that is sent before the scripts run opens WhatsApp, and never puts a name or a phone in the page address"""
    n = 0
    for p in PAGES:
        s = t = p.read_text(encoding='utf-8')
        t = re.sub(r'<form class="fm" data-wa="([^"]*)"', r'<form class="fm" action="https://wa.me/972555635730" method="get" data-wa="\1"', t)
        t = re.sub(r'(<form class="fm" action[^>]*>)(?!<input type="hidden")', r'\1<input type="hidden" name="text" value="היי, אשמח להצעה לטיול.">', t)
        t = t.replace('<span>מאשר/ת שימוש בפרטים ליצירת קשר בלבד, לפי <a', '<span>מאשר/ת להעביר את הפרטים בוואטסאפ ל־East &amp; West כדי שיחזרו אליי, לפי <a')
        if t != s: p.write_text(t, encoding='utf-8'); n += 1
    return n
def security():
    """headers for every answer of the server; the allowed inline scripts are listed by their hash, taken from the pages themselves"""
    import hashlib, base64
    hs = set()
    for p in PAGES:
        for a, b in re.findall(r'<script\b([^>]*)>(.*?)</script>', p.read_text(encoding='utf-8'), flags=re.S):
            if 'src=' in a or not b.strip() or 'application/' in a: continue
            hs.add("'sha256-" + base64.b64encode(hashlib.sha256(b.encode()).digest()).decode() + "'")
    csp = ("default-src 'self'; script-src 'self' " + ' '.join(sorted(hs)) + "; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self'; connect-src 'self'; "
           "media-src 'self'; worker-src 'self'; object-src 'none'; frame-src 'none'; base-uri 'self'; form-action https://wa.me https://api.whatsapp.com; frame-ancestors 'self'; upgrade-insecure-requests")
    H = [('Content-Security-Policy', csp), ('X-Content-Type-Options', 'nosniff'), ('X-Frame-Options', 'SAMEORIGIN'), ('Referrer-Policy', 'strict-origin-when-cross-origin'),
         ('Permissions-Policy', 'camera=(), microphone=(), geolocation=(), payment=(), usb=()'), ('Cross-Origin-Opener-Policy', 'same-origin-allow-popups'),
         ('Strict-Transport-Security', 'max-age=63072000')]
    p = ROOT / 'vercel.json'; v = json.loads(p.read_text(encoding='utf-8')); v['headers'] = [h for h in v['headers'] if h['source'] != '/(.*)']
    v['headers'].insert(0, {'source': '/(.*)', 'headers': [{'key': k, 'value': x} for k, x in H]})
    p.write_text(json.dumps(v, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    v['redirects'] = [{'source': '/how.html', 'destination': '/contact.html', 'permanent': True}]
    v = {'redirects': v['redirects'], 'headers': v['headers'], **{k: x for k, x in v.items() if k not in ('redirects', 'headers')}}
    p.write_text(json.dumps(v, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (ROOT / '.vercelignore').write_text('\n'.join(['# working files and leftovers: kept here, never served to visitors', '_build', '*.md', 'how.html', 'logo-options', 'logo-options.html', 'logo.webp', 'media/photos', 'media/p', 'media/*.mp4', 'media/card-family.jpg', 'media/card-world.jpg', 'ew.css', 'ew.js', 'fonts']) + '\n', encoding='utf-8')
    return len(hs)
if __name__ == '__main__': print(fixes()); print('pages updated', all_pages()); print('titles', seo()); print('repairs', repairs()); print('forms', forms()); print('sitemap', sitemap()); print('inline scripts allowed', security())
