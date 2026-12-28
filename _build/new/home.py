"""Builds index.html from base/index.html (the home page as it was on 26 Dec) plus the parts in parts.py."""
import re, json, hashlib, subprocess, html
from data import ROOT, city, write_json
import parts as P
def ver(p): return hashlib.md5((ROOT / p).read_bytes()).hexdigest()[:8]
def one(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:90]); return s.replace(a, b)
def cut(s, start):
    """remove the balanced element that starts at index start"""
    tag = re.match(r'<(\w+)', s[start:]).group(1); d = 0
    for t in re.finditer(r'<(/?)%s\b[^>]*>' % tag, s[start:]):
        d += -1 if t.group(1) else 1
        if d == 0: return s[:start] + s[start + t.end():]
    raise SystemExit('unbalanced')
NAV = [('destinations/', 'כל היעדים', ' data-index'), ('thailand-attractions.html', 'מה עושים בתאילנד', ''), ('thailand-transfers.html', 'העברות וטיסות פנים', ''), ('vip.html', 'VIP', ''), ('services.html', 'חבילות וטיולים', ''), ('special.html', 'מיוחדות', ''), ('destinations/europe.html', 'אירופה', ''), ('contact.html', 'צור קשר', '')]
def nav(s, base=''):
    s = re.sub(r'(<nav class="nav"[^>]*>).*?(</nav>)', lambda m: m.group(1) + ''.join(f'<a href="{base}{h}"{x}>{t}</a>' for h, t, x in NAV) + m.group(2), s, count=1, flags=re.S)
    side = f'<a href="{base}thailand-attractions.html">מה עושים בתאילנד, עיר אחרי עיר</a><a href="{base}thailand-transfers.html">העברות וטיסות פנים</a><a href="{base}vip.html">שירות VIP</a>'
    if 'thailand-attractions.html">מה עושים בתאילנד, עיר' not in s:
        s = re.sub(r'(<nav class="index-side"[^>]*>)', lambda m: m.group(1) + side, s, count=1)
        foot = ''.join(f'<li><a href="{base}{h}">{t}</a></li>' for h, t in [('thailand-attractions.html', 'מה עושים בתאילנד'), ('thailand-transfers.html', 'העברות וטיסות פנים'), ('vip.html', 'שירות VIP')])
        s = re.sub(r'(<h2>מתכננים</h2><ul>)', lambda m: m.group(1) + foot, s, count=1)
    if 'special.html">חופשות מיוחדות' not in s:  # the special trips: once in the side menu, once in the footer
        s = re.sub(r'(<nav class="index-side"[^>]*>)', lambda m: m.group(1) + f'<a href="{base}special.html">חופשות מיוחדות</a>', s, count=1)
        s = re.sub(r'(<h2>מתכננים</h2><ul>)', lambda m: m.group(1) + f'<li><a href="{base}special.html">חופשות מיוחדות</a></li>', s, count=1)
    return s.replace('© 2021 East', '© 2026 East')
def assets(s):
    """every css and js link carries the hash of its file, because /w/ is cached for a year"""
    return re.sub(r'((?:\.\./)*)(w/[\w-]+\.(?:css|js))(?:\?v=\w+)?(?=")', lambda m: f'{m.group(1)}{m.group(2)}?v={ver(m.group(2))}', s)
FAQ = [
 ('איך עובדת ההצעה?', 'כותבים לנו לאן, מתי ומי נוסע. איש קשר אחד שואל מה שחסר, ותוך 24 שעות שולח הצעה כתובה עם טיסות, מלונות, העברות ואטרקציות, והמחיר לתאריך שלכם. רוצים מלון אחר או עוד לילה? משנים, ורק אז מחליטים.'),
 ('כמה עולה חופשה בתאילנד?', 'תלוי בתאריך, בטיסה ובמלון. כתבנו על זה <a class="tl" href="thailand-cost.html">מדריך שלם</a>, ומחיר לתאריך שלכם מקבלים בהצעה. אפשר לחלק עד 6 תשלומים ללא ריבית.'),
 ('מי אוסף אותנו משדה התעופה?', 'נהג פרטי, עם שלט שעליו השם שלכם. הרכב רק שלכם, וממשיכים בו ישר למלון. אפשר להוסיף העברות גם בין מלונות, למזח של המעבורת ובחזרה לשדה. בהצעה כתוב מי אוסף אתכם, מאיפה ומתי.'),
 ('מי מזמין את טיסות הפנים?', 'אנחנו, יחד עם שאר החופשה. לפוקט, לקו סמוי ולצ׳יאנג מאי טסים בדרך כלל מבנגקוק, ולפאטאיה ולהואה הין נוסעים ברכב. בוחרים את הטיסה לפי שעת הנחיתה שלכם, והכבודה של כל נוסע כתובה בהצעה. <a class="tl" href="thailand-transfers.html">כל הדרכים בין היעדים</a>.'),
 ('מה כולל שירות VIP?', 'אתם מרכיבים אותו: מחלקת עסקים או ראשונה, נהג ורכב פרטי, טיסות פנים, וילה או סוויטה. איש קשר אחד מתאם את הכול, ועונה לכם בעברית 24/7 כשאתם בחופשה.'),
 ('מתי הכי כדאי לטוס?', 'בפוקט, בקרבי ובפי פי הכי נעים מנובמבר עד אפריל. בקו סמוי ובקו פאנגאן, מינואר עד ספטמבר. לכן כמעט בכל חודש יש חוף רגוע.'),
 ('מה צריך כדי להיכנס לתאילנד?', 'לישראלים יש שהייה של 30 יום בלי ויזה. לפני הטיסה ממלאים טופס הגעה דיגיטלי, TDAC, חינם באתר הרשמי של תאילנד, עד שלושה ימים לפני הנחיתה. כדאי שיהיו גם כרטיס יציאה ודרכון בתוקף. הכללים משתנים, ולכן בודקים אותם שוב לפני הטיסה.'),
 ('אפשר לבטל?', 'אפשר להוסיף להצעה ביטול מכל סיבה: עד 6 שעות לפני הטיסה, עם החזר של 80%. בלי התוספת חלים תנאי הביטול של חברת התעופה והמלונות, והם כתובים בהצעה, לצד זכויות הביטול שלכם לפי החוק.'),
 ('מה אם משהו משתבש שם?', 'כותבים לאיש הקשר שלכם. הוא מכיר את ההזמנה, עונה בעברית וזמין מסביב לשעון עד שחזרתם.'),
]
def build():
    write_json()
    subprocess.run(['/home/claude/work/node_modules/.bin/esbuild', str(ROOT / '_build/src/film.js'), '--bundle', '--format=esm', '--minify', '--charset=utf8', f'--outfile={ROOT}/w/film.js', '--log-level=error'], check=True)
    s = (ROOT / '_build/new/base/index.html').read_text(encoding='utf-8')
    # head
    s = re.sub(r'<link rel="preload" as="image"[^>]*seat-[^>]*>', '', s)
    pre = '<link rel="preload" as="image" type="image/avif" href="media/c/lagoon-0.avif" media="(min-width:761px)" fetchpriority="high"><link rel="preload" as="image" type="image/avif" href="media/c/lagoon-0-m.avif" media="(max-width:760px)" fetchpriority="high">'
    s = one(s, '<script>if(window.WebGL2RenderingContext', pre + '<script>if(window.WebGL2RenderingContext')
    s = one(s, '<link rel="stylesheet" href="w/rooms.css?v=249b2dc5">', '<link rel="stylesheet" href="w/rooms.css"><link rel="stylesheet" href="w/plus.css"><link rel="stylesheet" href="w/ideas.css">')
    T = 'חופשה בתאילנד: טיסות, מלונות, העברות ושירות VIP | East &amp; West'; DESC = 'חופשה בתאילנד בהתאמה אישית: טיסות, מלונות, העברות פרטיות, טיסות פנים, אטרקציות ושירות VIP. איש קשר אחד בעברית והצעה תוך 24 שעות.'
    old_t = re.search(r'<title>(.*?)</title>', s).group(1); old_d = re.search(r'<meta name="description" content="([^"]*)"', s).group(1)
    s = s.replace(old_t, T).replace(old_d, DESC)
    ld = {"@context": "https://schema.org", "@type": "TravelAgency", "@id": "https://www.eastandwestltd2021.top/#agency", "name": "East & West", "url": "https://www.eastandwestltd2021.top/", "logo": "https://www.eastandwestltd2021.top/icon-512.png", "image": "https://www.eastandwestltd2021.top/media/og/home.jpg", "telephone": "+972555635730", "email": "eastandwestltd2021@gmail.com", "areaServed": "IL", "availableLanguage": "he", "description": html.unescape(DESC), "sameAs": ["https://www.instagram.com/eastandwest2021/", "https://www.facebook.com/profile.php?id=61570224022534", "https://www.tiktok.com/@eastandwestltd"], "openingHours": "Mo-Su 08:00-18:00"}
    fq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub('<[^>]+>', '', a)}} for q, a in FAQ]}
    ld.pop('openingHours')
    s = one(s, '</head>', ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld, fq)) + '</head>')
    # film
    s = re.sub(r'<script>if\(window\.WebGL2RenderingContext.*?</script>', '<script>document.documentElement.classList.add("has-film")</script>', s, count=1, flags=re.S)  # the full-screen scroll is always there; film.js decides between film and pictures
    s = one(s, '<canvas id="film" data-base="" data-open="2"', '<canvas id="film" data-base=""')
    a = s.index('<section class="film seat"'); b = s.index('</section>', a); f = s[a:b]
    f = one(f, '<section class="film seat"', '<section class="film"')
    while True:
        m = re.search(r'<picture class="poster[^"]*"', f)
        if not m: break
        f = cut(f, m.start())
    m = re.search(r'<button[^>]*class="blind"', f); f = cut(f, m.start())
    m = re.search(r'<div class="o o-hero"', f); f = cut(f, m.start())
    pic = lambda n, c, alt, more: f'<picture class="poster {c}"><source media="(max-width:760px)" type="image/avif" srcset="media/c/lagoon-{n}-m.avif"><source media="(max-width:760px)" srcset="media/c/lagoon-{n}-m.webp"><source type="image/avif" srcset="media/c/lagoon-{n}.avif"><img src="media/c/lagoon-{n}.webp" alt="{alt}" {more} decoding="async"></picture>'
    # first the quiet lagoon, exactly as the film begins; the golden name is in the picture only when there is no film
    poster = pic(0, 'dim', '', 'fetchpriority="high"') + pic(1, 'lit', 'לגונת פילה בקו פי פי: מים בצבע טורקיז בין שני צוקים, והמילה תאילנד באותיות זהב שעומדות בתוך המים', 'loading="lazy"')
    f = one(f, '<div class="stage">', '<div class="stage">' + poster + P.HERO + P.CALM)
    for slug in P.HITS:
        he = city(slug)['he']; mm = re.search(r'<a class="ob" href="destinations/%s\.html">[^<]*</a></div></article>' % slug, f); assert mm, slug
        art = f.rfind('<article', 0, mm.start()); body = f[art:mm.end()]
        body = body.replace('<div class="acts">', P.hits(slug) + '<div class="acts">', 1)
        body = re.sub(r'<a class="gb" href="https://wa\.me/[^"]*"[^>]*>.*?</a>', lambda m: P.cta(f'הצעה ל{he}', f'היי, נשמח להצעה לחופשה ב{he}.', 'סרט היעדים', skip='where'), body, count=1, flags=re.S)
        body = re.sub(r'<a class="ob" href="[^"]*">[^<]*</a>', f'<a class="ob" href="destinations/{slug}-attractions.html">מה עושים ב{he}</a>', body, count=1)
        f = f[:art] + body + f[mm.end():]
    s = s[:a] + f + '</section>' + P.services() + P.packs() + P.ideas() + P.vip() + P.guide() + s[b + len('</section>'):]
    # questions
    a = s.index('<div class="fq-l">'); b = s.index('</div></div></section>', a)
    s = s[:a] + '<div class="fq-l">' + ''.join(f'<details name="faq"{" open" if i == 0 else ""}><summary>{q}<i aria-hidden="true"></i></summary><p>{t}</p></details>' for i, (q, t) in enumerate(FAQ)) + s[b:]
    # end of page
    s = one(s, '<nav class="dock"', P.LIST + '<nav class="dock"')
    s = one(s, '<script src="w/rooms.js?v=d3d56e49" defer></script>', '<script src="w/rooms.js" defer></script><script src="w/plus.js" defer></script>')
    s = s.replace('<small>זמינים בין 08:00 ל־18:00</small>', '<small>בטלפון: 08:00 עד 18:00. מי שכבר בחופשה מקבל מענה 24/7.</small>')
    s = assets(nav(s))
    (ROOT / 'index.html').write_text(s, encoding='utf-8'); return len(s)
if __name__ == '__main__': print('index.html', build())
