#!/usr/bin/env python3
"""One-off rebuild of the East & West site into the new design system.
Reads the pages as they were at commit SRC and writes new HTML in place."""
import re, subprocess, html, json, os, sys, urllib.parse, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import imglib

SRC = "5cfc96c"
WA = "https://wa.me/972555635730"
TRAVELOR = "https://www.travelor.com/he?fid=77472"

def src(path):
    return subprocess.run(["git", "show", f"{SRC}:{path}"], capture_output=True, text=True, check=True).stdout

def wa(text=None):
    return WA + ("?text=" + urllib.parse.quote(text) if text else "")

def strip(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip()

def fix(s):
    s = s.replace("ווואט", "וואט").replace(" — ", " – ")
    for a, b in (("ים אנדמן, בחוף המערבי", "החוף המערבי של תאילנד"), ("על ים אנדמן", "בחוף המערבי של תאילנד"),
                 ("בים אנדמן", "בחוף המערבי"), ("לים אנדמן", "לחוף המערבי"), ("ים אנדמן", "החוף המערבי")):
        s = s.replace(a, b)
    return s

TH = [("bangkok","בנגקוק"),("phuket","פוקט"),("koh-samui","קו סמוי"),("krabi","קרבי"),("chiang-mai","צ'יאנג מאי"),
      ("pattaya","פאטאיה"),("hua-hin","הואה הין"),("koh-phangan","קו פאנגאן"),("khao-lak","קאו לאק"),("phi-phi","פי פי")]
EU = [("paris","פריז"),("rome","רומא"),("barcelona","ברצלונה"),("london","לונדון"),("prague","פראג")]

# ------------------------------------------------------------------ head / chrome
def meta_of(path):
    s = src(path)
    g = lambda pat: (re.search(pat, s, re.S) or [None, ""])[1]
    return {
        "title": g(r"<title>(.*?)</title>").strip(),
        "desc": g(r'<meta name="description" content="([^"]*)"'),
        "canonical": g(r'<link rel="canonical" href="([^"]*)"'),
        "ogimg": g(r'<meta property="og:image" content="([^"]*)"'),
        "noindex": 'name="robots" content="noindex"' in s,
        "ld": re.findall(r'<script type="application/ld\+json" data-ew>.*?</script>', s, re.S),
    }

_AV = {}
def asset(name):
    if name not in _AV:
        _AV[name] = hashlib.md5(open(name, "rb").read()).hexdigest()[:8]
    return f"{name}?v={_AV[name]}"

SPEC = '<script type="speculationrules">{"prerender":[{"where":{"href_matches":"/*"},"eagerness":"moderate"}]}</script>'

def head(m, R, preload=None):
    t = m["title"] if "&amp;" in m["title"] else m["title"].replace("&", "&amp;")
    d = m["desc"] if "&amp;" in m["desc"] else m["desc"].replace("&", "&amp;")
    out = f'''<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<script>document.documentElement.className="js";window.__rv=setTimeout(function(){{document.documentElement.classList.add("rv-all")}},5000)</script>
<meta name="description" content="{d}">
'''
    if m["noindex"]:
        out += '<meta name="robots" content="noindex">\n'
    out += f'''<link rel="canonical" href="{m["canonical"]}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="East &amp; West">
<meta property="og:locale" content="he_IL">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{m["canonical"]}">
<meta property="og:image" content="{m["ogimg"]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#08272E">
<link rel="icon" type="image/png" sizes="32x32" href="{R}favicon-32.png">
<link rel="icon" type="image/png" sizes="512x512" href="{R}icon-512.png">
<link rel="apple-touch-icon" href="{R}apple-touch-icon.png">
<link rel="preload" href="{R}fonts/karantina-hebrew-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{R}fonts/karantina-latin-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{R}fonts/assistant-hebrew-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{R}fonts/assistant-hebrew-800.woff2" as="font" type="font/woff2" crossorigin>
'''
    if preload:
        prefix = preload[:preload.index("media/photos/")]
        st = os.path.basename(preload).rsplit(".", 1)[0]
        c = imglib.info(st)
        ss = ", ".join(f"{prefix}media/p/{st}-{w}.avif {w}w" for w in c["widths"])
        out += f'<link rel="preload" as="image" type="image/avif" imagesrcset="{ss}" imagesizes="100vw" fetchpriority="high">\n'
    out += f'<link rel="stylesheet" href="{R}{asset("ew.css")}">\n'
    out += SPEC + "\n"
    out += "<noscript><style>.hero-media img{opacity:1!important}</style></noscript>\n"
    out += "\n".join(m["ld"]) + ("\n" if m["ld"] else "")
    out += "</head>\n<body>\n"
    return out

NAV = [("destinations/", "יעדים בתאילנד", "th"), ("destinations/europe.html", "יעדים באירופה", "eu"),
       ("services.html", "טיולים וחבילות", "services"), ("why.html", "למה אנחנו", "why"),
       ("contact.html", "צור קשר", "contact"), ("destinations/agents.html", "דרושים", "agents")]

WA_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h16v12H10l-6 5z"/></svg>'

def chrome_top(R, current=None):
    cur = ' aria-current="page"'
    links = "".join(f'<a href="{R}{h}"{cur if k == current else ""}>{t}</a>' for h, t, k in NAV)
    return f'''<a class="skip" href="#main">דילוג לתוכן</a>
<header class="site-head">
  <div class="wrap">
    <a class="brand" href="{R if R else "./"}" aria-label="East and West, לדף הבית"><img src="{R}logo-120.webp" alt="" width="52" height="52"><span>EAST AND WEST</span></a>
    <nav class="site-nav" id="site-nav" aria-label="תפריט ראשי">{links}</nav>
    <a class="btn btn-gold head-cta" href="{WA}" target="_blank" rel="noopener">דברו איתנו בוואטסאפ</a>
    <button class="burger" type="button" aria-label="פתיחת תפריט" aria-expanded="false" aria-controls="site-nav"><span></span><span></span><span></span></button>
  </div>
</header>
'''

def chrome_bottom(R, extra_scripts=""):
    th = "".join(f'<li><a href="{R}destinations/{s}.html">{n}</a></li>' for s, n in TH)
    eu = "".join(f'<li><a href="{R}destinations/{s}.html">{n}</a></li>' for s, n in EU)
    return f'''<footer class="site-foot">
  <div class="wrap">
    <div class="foot-top">
      <div class="foot-brand">
        <span class="word">EAST AND WEST</span>
        <p>סוכנות נסיעות שמתכננת חופשות בתאילנד, באירופה ובעולם, עם איש קשר אחד שמלווה אתכם לאורך כל הדרך.</p>
      </div>
      <div><h2>יעדים בתאילנד</h2><ul class="two">{th}</ul></div>
      <div><h2>יעדים באירופה</h2><ul>{eu}</ul>
        <h2 style="margin-top:26px">עוד באתר</h2><ul>
        <li><a href="{R}thailand.html">המדריך לתאילנד</a></li>
        <li><a href="{R}organized-tours.html">טיולים מאורגנים</a></li>
        <li><a href="{R}ski.html">חופשות סקי</a></li></ul></div>
      <div><h2>יצירת קשר</h2><ul>
        <li><a href="{WA}" target="_blank" rel="noopener">וואטסאפ</a></li>
        <li><a href="tel:+972555635730" dir="ltr">055-563-5730</a></li>
        <li><a href="mailto:eastandwestltd2021@gmail.com">אימייל</a></li>
        <li><a href="https://www.instagram.com/eastandwest2021/" target="_blank" rel="noopener">אינסטגרם</a></li>
        <li><a href="https://www.facebook.com/profile.php?id=61570224022534" target="_blank" rel="noopener">פייסבוק</a></li>
        <li><a href="https://www.tiktok.com/@eastandwestltd" target="_blank" rel="noopener">טיקטוק</a></li>
        <li><a href="{R}destinations/agents.html">דרושים סוכנים</a></li>
      </ul></div>
    </div>
    <div class="foot-base">
      <p>© 2021 East &amp; West. כל הזכויות שמורות. מחירים והצעות מוצגים לפי תאריך ויעד, וכפופים לאישור בזמן ההזמנה.</p>
      <p><a href="{R}privacy.html">מדיניות פרטיות</a> · <a href="{R}terms.html">תנאי שימוש</a> · <a href="{R}accessibility.html">הצהרת נגישות</a></p>
    </div>
  </div>
</footer>
<a class="wa" href="{WA}" target="_blank" rel="noopener" aria-label="שליחת הודעה בוואטסאפ">{WA_ICON}<span>וואטסאפ</span></a>
<script src="{R}{asset("ew.js")}" defer></script>
{extra_scripts}</body>
</html>
'''

def hero(img, alt, h1, lead="", buttons="", crumbs="", size="", sentence=False, extra="", name=False, coords="", slides=()):
    cr = f'<nav class="crumbs" aria-label="מיקום באתר">{crumbs}</nav>' if crumbs else ""
    ld = f'<p class="lead">{lead}</p>' if lead else ""
    bt = f'<div class="btn-row">{buttons}</div>' if buttons else ""
    lq = imglib.info(os.path.basename(img).rsplit(".", 1)[0])["lqip"]
    media = pic(img, alt, S_FULL, eager=True, cls="slide is-on")
    ticks = ""
    if slides:
        media += "".join(pic(p, a, S_FULL, lazy_src=True, cls="slide") for p, a in slides)
        ticks = '<div class="hero-ticks" aria-hidden="true"><i class="is-on"></i>' + "<i></i>" * len(slides) + "</div>"
    co = f'<span class="hero-coords" aria-hidden="true">{coords}</span>' if coords else ""
    return f'''<section class="hero {size}">
  <div class="hero-media" style="background-image:url({lq})">{media}</div>
  <div class="wrap hero-body">
    {cr}
    <h1{' class="sentence"' if sentence else (' class="name"' if name else '')}>{h1}</h1>
    {ld}
    {bt}{extra}
  </div>{co}{ticks}
</section>
'''

def tile(href, img, name, text, go="לעמוד היעד"):
    return f'<a class="tile" href="{href}"><img src="{img}" alt="" loading="lazy" decoding="async"><span class="tile-body"><span class="tile-name">{name}</span><span class="tile-text">{text}</span><span class="tile-go">{go}</span></span></a>'

def band(img, h2, p, buttons, small=""):
    sm = f"<small>{small}</small>" if small else ""
    return f'''<section class="band">
  <img src="{img}" alt="" loading="lazy" decoding="async">
  <div class="wrap">
    <h2>{h2}</h2>
    <p>{p}</p>
    <div class="btn-row">{buttons}</div>{sm}
  </div>
</section>
'''

S_FULL = "100vw"
S_TILE = "(max-width:560px) 100vw, (max-width:900px) 50vw, 42vw"
S_SPLIT = "(max-width:860px) 100vw, 46vw"
S_GAL = "(max-width:700px) 100vw, 44vw"

def pic(path, alt, sizes, eager=False, lazy_src=False, cls=""):
    """Responsive <picture> for a photo given as [prefix]media/photos/<stem>.jpg"""
    prefix = path[:path.index("media/photos/")]
    st = os.path.basename(path).rsplit(".", 1)[0]
    c = imglib.info(st)
    ss = ", ".join(f"{prefix}media/p/{st}-{w}.avif {w}w" for w in c["widths"])
    fb = f"{prefix}media/p/{st}-{c['fallback']}.webp"
    k = f' class="{cls}"' if cls else ""
    if lazy_src:   # hydrated later by the script (hero slideshow)
        return f'<picture{k}><source type="image/avif" data-srcset="{ss}" sizes="{sizes}"><img data-src="{fb}" alt="{alt}" width="{c["w"]}" height="{c["h"]}"></picture>'
    load = 'fetchpriority="high" onload="this.classList.add(\'is-in\')"' if eager else 'loading="lazy" decoding="async"'
    return f'<picture{k}><source type="image/avif" srcset="{ss}" sizes="{sizes}"><img src="{fb}" alt="{alt}" width="{c["w"]}" height="{c["h"]}" {load} style="background-color:{c["color"]}"></picture>'

_IMG = re.compile(r'<img src="([^"]*?media/photos/[^"./]+\.(?:jpg|webp))" alt="([^"]*)"[^>]*>')
def _imgs(s):
    def sub(m):
        ctx = s[max(0, m.start() - 170):m.start()]
        sizes = S_TILE if 'class="tile"' in ctx else S_FULL if 'class="band"' in ctx else S_GAL if "g-item" in ctx else S_SPLIT
        return pic(m.group(1).replace(".webp", ".jpg"), m.group(2), sizes)
    return _IMG.sub(sub, s)

PAGES = []   # (path, priority) for the sitemap
def write(path, s, prio=None):
    s = _imgs(s)
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)
    if prio is not None:
        PAGES.append((path, prio))

# ------------------------------------------------------------------ shared data
def region_texts(path):
    s = src(path)
    return dict((m[0][:-5], strip(m[1])) for m in re.findall(r'<a class="region" href="([^"]+)">.*?<p>(.*?)</p>', s, re.S))

TH_TXT = region_texts("destinations/index.html")
EU_TXT = region_texts("destinations/europe.html")

SERVICES = [
    ("destinations/", "media/photos/phuket-boats-shore.jpg", "נופש משפחתי", "חבילות הכול כלול, מלונות עם פארק מים לילדים, וטיסה כלולה.", "ליעדי תאילנד"),
    ("organized-tours.html", "media/photos/rome.jpg", "טיולים מאורגנים", "ליחידים, למשפחות ולקבוצות: טיסות, מלונות, העברות ומסלול יומי לכל יעד.", "לטיולים המאורגנים"),
    ("ski.html", "media/photos/ski-alps.jpg", "חופשות סקי", "מלונות ליד המסלולים באלפים, ספא, גורמה, וציוד לפי הצורך.", "לחופשות הסקי"),
    ("index.html#plan", "media/photos/business-cabin.jpg", "טיסות במחלקת עסקים", "מחלקת עסקים ומחלקה ראשונה ליעדים באירופה, באסיה ובארה\"ב.", "לבקשת הצעה"),
    ("destinations/prague.html", "media/photos/prague.jpg", "שווקי חג וחופשות קצרות", "חופשה של ארבעה ימים לאתונה, לבאקו או לשווקי חג המולד באירופה.", "לעמוד פראג"),
    ("index.html#plan", "media/photos/sports-stadium.jpg", "אירועי ספורט בחו\"ל", "כרטיס למשחק, טיסה ומלון, בדיוק כמו שתרצו.", "לבקשת הצעה"),
]

def services_tiles(R, home=False):
    out = []
    for href, img, name, text, go in SERVICES:
        if home and href.startswith("index.html#"):
            href = href[len("index.html"):]
        else:
            href = R + href
        out.append(tile(href, R + img, name, text, go))
    return "".join(out)

STEPS = '''<ol class="steps">
      <li><h3>ספרו לנו מה אתם רוצים</h3><p>יעד, תאריכים, מספר נוסעים ותקציב משוער.</p></li>
      <li><h3>נבנה לכם הצעה</h3><p>נחזור אליכם עם אפשרויות ומחירים מעודכנים לתאריך שלכם.</p></li>
      <li><h3>נוסעים, ואנחנו מלווים</h3><p>איש קשר אישי זמין לכם 24/7 עד שתחזרו הביתה.</p></li>
    </ol>'''

# ------------------------------------------------------------------ home
def build_home():
    s = src("index.html")
    m = meta_of("index.html")
    hs = re.search(r'(<form id="hotel-search-form".*?</form>\s*<div id="hotel-inline-results".*?</iframe></div>)', s, re.S).group(1)
    hs_script = re.search(r'<script id="ew-hotel-search-script">.*?</script>', s, re.S).group(0)
    lead_form = re.search(r'<form id="lead" class="lb-form">.*?</form>', s, re.S).group(0)
    lead_script = re.search(r"<script>\s*// The form opens WhatsApp.*?</script>", s, re.S).group(0)
    rail = "".join(tile(f"destinations/{sl}.html", f"media/photos/{sl}.jpg", n, TH_TXT[sl]) for sl, n in TH)
    eu = "".join(tile(f"destinations/{sl}.html", f"media/photos/{sl}.jpg", n, EU_TXT[sl]) for sl, n in EU)
    body = head(m, "", preload="media/photos/andaman-karsts.jpg").replace('<link rel="canonical"', '<meta name="google-site-verification" content="jbdfyqx05L6Dc3DEJvwRWzegS5uc-n772Xt03JmfX0M">\n<link rel="canonical"', 1) + chrome_top("") + '<main id="main">\n'
    body += hero("media/photos/andaman-karsts.jpg", "צוקי אבן גיר ואיים ירוקים מעל הים בדרום תאילנד",
                 "חופשה בתאילנד, מתוכננת עד הפרט האחרון",
                 "מהמלון הנכון ועד הטיול הבא: מתכננים איתכם כל פרט, ואיש קשר אחד מלווה אתכם עד שחוזרים הביתה.",
                 '<a class="btn btn-gold" href="#plan">לתכנון החופשה שלכם</a><a class="btn btn-line" href="destinations/">לכל יעדי תאילנד</a>',
                 sentence=True, slides=(("media/photos/phuket-boats-shore.jpg", "סירות לונגטייל על חוף בפוקט"), ("media/photos/phi-phi.jpg", "מפרץ טורקיז באיי פי פי")))
    body += '''<div class="facts"><div class="wrap"><ul>
  <li><strong>מענה עד 24 שעות</strong>כל פנייה נענית בתוך יום עסקים, בוואטסאפ או בטלפון.</li>
  <li><strong>עד 9 תשלומים ללא ריבית על מלונות</strong>אפשרויות תשלום נוחות, לפי ההצעה שתקבלו.</li>
  <li><strong>איש קשר אחד</strong>מכיר את הנסיעה שלכם מהשיחה הראשונה ועד החזרה.</li>
</ul></div></div>

<section class="section" id="thailand" aria-labelledby="th-title">
  <div class="wrap"><div class="sec-head"><h2 id="th-title">עשרה יעדים בתאילנד</h2><p>לכל יעד אזורי הלינה שלו, מלונות נבחרים ומה שכדאי לעשות בו. בחרו אחד, או ספרו לנו מה אתם אוהבים ונתאים לכם.</p></div></div>
  <div class="rail" tabindex="0" role="group" aria-label="יעדים בתאילנד, גלילה לצדדים">''' + rail + '''</div>
  <div class="wrap"><div class="rail-foot">
    <div class="rail-bar" aria-hidden="true"><i></i></div>
    <p class="rail-hint"><a class="more" href="destinations/">כל היעדים בעמוד אחד</a> &nbsp; לא בטוחים מתי ולאן? <a class="more" href="thailand.html">המדריך לתאילנד</a></p>
    <div class="rail-ctl"><button class="rail-btn" type="button" data-dir="prev" aria-label="היעדים הקודמים"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 4l8 8-8 8"/></svg></button><button class="rail-btn" type="button" data-dir="next" aria-label="היעדים הבאים"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 4l-8 8 8 8"/></svg></button></div>
  </div></div>
</section>

<section class="section tight bg-foam on-light" id="hotel-search" aria-labelledby="hotel-search-title">
  <div class="wrap">
    <div class="hs-top"><div><h2 id="hotel-search-title">מצאו את המלון שלכם</h2><p>יעדים נבחרים. זמינות ומחירים בזמן החיפוש.</p></div><a class="more" href="''' + TRAVELOR + '''" target="_blank" rel="noopener">לכל היעדים ולחיפוש לפי שם מלון</a></div>
    ''' + hs + '''
    <p class="hotel-search-note">תוצאות המלונות מוצגות כאן. בחירת חדר וההזמנה נפתחות בחלון נפרד.</p>
    <noscript><p><a href="''' + TRAVELOR + '''">פתיחת מנוע חיפוש המלונות</a></p></noscript>
  </div>
</section>

<section class="section" id="why" aria-labelledby="why-title">
  <div class="wrap split">
    <div>
      <h2 id="why-title">לא עוד סוכנות נסיעות רגילה</h2>
      <p class="lead muted">אנחנו בונים לכל לקוח את הנסיעה שמתאימה לו, ולא מוכרים חבילה אחת לכולם.</p>
      <ul class="ruled one" style="margin-top:36px">
        <li><h3>מקשיבים לכם</h3><p>אין שני מטיילים זהים. כל מסלול נבנה לפי הצרכים, התקציב והקצב שלכם.</p></li>
        <li><h3>הכול במקום אחד</h3><p>טיסות, מלונות, העברות ואטרקציות. אתם לא צריכים לחפש בעשרה אתרים.</p></li>
        <li><h3>ליווי 24/7</h3><p>מהתכנון בארץ ועד החזרה הביתה, איש קשר אחד שזמין לכם בכל שאלה או שינוי.</p></li>
        <li><h3>מכירים את היעדים</h3><p>צוות שמכיר את היעדים, את המלונות ואת הדברים שלא מופיעים בגוגל.</p></li>
      </ul>
      <p style="margin-top:28px"><a class="more" href="why.html">הכירו את מזרח ומערב</a></p>
    </div>
    <div class="split-pic"><img src="media/photos/phuket-boats-shore.jpg" alt="סירות לונגטייל על חוף בתאילנד" loading="lazy" decoding="async"></div>
  </div>
</section>

<section class="section bg-foam" id="services" aria-labelledby="svc-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="svc-title">מה נוכל לתכנן עבורכם</h2><p>כל חבילה מותאמת אישית. ספרו לנו מה אתם מחפשים, ונחזור עם הצעה.</p></div>
    <div class="mosaic six">''' + services_tiles("", home=True) + '''</div>
  </div>
</section>

<section class="section" id="how" aria-labelledby="how-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="how-title">שלושה צעדים פשוטים</h2><p>בלי להתחייב לשום דבר בהתחלה.</p></div>
    ''' + STEPS + '''
  </div>
</section>

<section class="section bg-ink" id="plan" aria-labelledby="plan-title">
  <div class="wrap plan">
    <div class="plan-copy">
      <h2 id="plan-title">תכננו לי את החופשה</h2>
      <p>מלאו את הפרטים והמשיכו לוואטסאפ לשליחת הבקשה. נחזור עם הצעה שמתאימה לכם.</p>
      <div class="direct"><span>מעדיפים לדבר? <a href="tel:+972555635730" dir="ltr">055-563-5730</a></span><span>שעות פעילות: 08:00–18:00</span></div>
    </div>
    ''' + lead_form + '''
  </div>
</section>

<section class="section bg-foam" id="guides" aria-labelledby="guides-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="guides-title">מתכננים חכם</h2><p>מדריכים קצרים שעונים על השאלות שכולם שואלים לפני שסוגרים חופשה בתאילנד.</p></div>
    <div class="mosaic quad">''' + "".join(tile(h, img, n, txt, "למדריך") for h, n, txt, img in GUIDES if h != "thailand-cost.html") + '''</div>
  </div>
</section>

<section class="section" id="europe" aria-labelledby="eu-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="eu-title">וגם אירופה</h2><p>חמישה יעדים מובילים באירופה, עם אזורי לינה, מלונות ומה לעשות בכל עיר.</p></div>
    <div class="mosaic">''' + eu + '''</div>
  </div>
</section>
</main>
'''
    body += chrome_bottom("", lead_script + "\n" + hs_script + "\n")
    write("index.html", fix(body))

# ------------------------------------------------------------------ destination pages
BASE = "https://www.eastandwestltd2021.top"
EXTRA_FAQ = {
 "bangkok": [("איך מגיעים לבנגקוק מישראל?", "יש טיסות ישירות מתל אביב לבנגקוק, ומשך הטיסה כ-11 שעות. בנגקוק היא גם נקודת היציאה לטיסות פנים קצרות לפוקט, לקרבי, לקו סמוי ולצ'יאנג מאי."),
             ("מתי העונה הטובה לבקר בבנגקוק?", "החודשים נובמבר עד פברואר יבשים ונעימים יחסית. מרץ עד מאי חמים מאוד, ובין יוני לאוקטובר יורדים גשמים, בדרך כלל בממטרים קצרים אחר הצהריים.")],
 "phuket": [("איך מגיעים לפוקט מישראל?", "בפוקט יש שדה תעופה בינלאומי. בעונה פועלות טיסות ישירות מתל אביב, ומשך הטיסה כ-11 שעות. אפשר גם לנחות בבנגקוק ולהמשיך בטיסת פנים של כשעה וחצי."),
            ("אילו יעדים כדאי לשלב עם פוקט?", "פי פי וקרבי נמצאים במרחק שיט קצר, וקאו לאק כשעה עד שעה וחצי נסיעה צפונה משדה התעופה. שילוב נפוץ הוא כמה לילות בבנגקוק ואחריהם פוקט.")],
 "koh-samui": [("איך מגיעים לקו סמוי?", "בקו סמוי יש שדה תעופה, וטיסת פנים מבנגקוק אורכת קצת יותר משעה. אפשר להגיע גם במעבורת מהיבשת, דרך סוראט תאני."),
               ("מתי העונה הטובה בקו סמוי?", "קו סמוי נמצא במפרץ תאילנד, ומזג האוויר בו שונה מזה של פוקט. החודשים ינואר עד ספטמבר נוחים בדרך כלל, והגשמים החזקים יורדים בעיקר בין אוקטובר לדצמבר. זו הסיבה שקו סמוי הוא בחירה טובה לקיץ.")],
 "krabi": [("איך מגיעים לקרבי?", "בקרבי יש שדה תעופה עם טיסות פנים מבנגקוק, כשעה ועשרים דקות. אפשר להגיע גם ביבשה או בשיט מפוקט, ומשם להמשיך לאיי פי פי."),
           ("מתי העונה הטובה בקרבי?", "קרבי נמצאת על ים אנדמן, והעונה היבשה בה היא בערך מנובמבר עד אפריל. בין מאי לאוקטובר יש יותר גשם והים סוער יותר, וחלק מהשייטים לאיים מושפעים מכך.")],
 "chiang-mai": [("איך מגיעים לצ'יאנג מאי?", "טיסת פנים מבנגקוק אורכת קצת יותר משעה. יש גם רכבת לילה מבנגקוק, למי שרוצה חוויה אחרת."),
                ("מתי העונה הטובה בצ'יאנג מאי?", "נובמבר עד פברואר הם החודשים הנעימים, עם בקרים קרירים. במרץ ובאפריל יש באזור עשן משריפות חקלאיות, וכדאי להביא זאת בחשבון.")],
 "pattaya": [("איך מגיעים לפאטאיה?", "פאטאיה נמצאת כשעתיים נסיעה מבנגקוק, ולכן קל לשלב אותה עם כמה לילות בעיר. אפשר להגיע בהסעה פרטית ישירות משדה התעופה."),
             ("מתי העונה הטובה בפאטאיה?", "נובמבר עד פברואר יבשים ונעימים. בעונת הגשמים, בערך מיוני עד אוקטובר, הממטרים בדרך כלל קצרים.")],
 "hua-hin": [("איך מגיעים להואה הין?", "הואה הין נמצאת כשלוש שעות נסיעה דרומית לבנגקוק. מגיעים בהסעה פרטית, ברכבת או באוטובוס."),
             ("למי מתאימה הואה הין?", "למשפחות ולזוגות שמחפשים חופשת חוף שקטה בלי טיסת פנים, בשילוב עם בנגקוק.")],
 "koh-phangan": [("איך מגיעים לקו פאנגאן?", "בקו פאנגאן אין שדה תעופה. מגיעים במעבורת מקו סמוי, שיט של כחצי שעה עד שלושת רבעי שעה, או מהיבשת דרך סוראט תאני."),
                 ("מתי העונה הטובה בקו פאנגאן?", "כמו בקו סמוי השכן, ינואר עד ספטמבר נוחים בדרך כלל, והגשמים החזקים יורדים בעיקר בין אוקטובר לדצמבר.")],
 "khao-lak": [("איך מגיעים לקאו לאק?", "נוחתים בשדה התעופה של פוקט ונוסעים צפונה כשעה עד שעה וחצי."),
              ("מתי העונה הטובה בקאו לאק?", "נובמבר עד אפריל. הפארק הימי של איי סימילאן פתוח רק בעונה היבשה ונסגר בחודשי המונסון, בערך מאמצע מאי עד אמצע אוקטובר.")],
 "phi-phi": [("איך מגיעים לאיי פי פי?", "אין שדה תעופה באיים. מגיעים בשיט מפוקט או מקרבי, בין שעה לשעתיים לפי סוג הסירה."),
             ("כדאי ללון בפי פי או להגיע לטיול יום?", "טיול יום מפוקט או מקרבי מספיק כדי לראות את המפרצים. לינה של לילה או שניים מאפשרת ליהנות מהאיים בשעות השקטות, לפני ואחרי סירות טיולי היום.")],
}
COMBINE = {"bangkok": ["pattaya", "hua-hin", "chiang-mai"], "phuket": ["phi-phi", "khao-lak", "krabi"], "koh-samui": ["koh-phangan", "bangkok", "phuket"],
           "krabi": ["phi-phi", "phuket", "khao-lak"], "chiang-mai": ["bangkok", "phuket", "koh-samui"], "pattaya": ["bangkok", "hua-hin", "koh-samui"],
           "hua-hin": ["bangkok", "pattaya", "koh-samui"], "koh-phangan": ["koh-samui", "bangkok", "krabi"], "khao-lak": ["phuket", "krabi", "phi-phi"],
           "phi-phi": ["phuket", "krabi", "khao-lak"]}
TH_NAME = dict(TH)
ALL_NAME = dict(TH + EU)
ALL_TXT = dict(TH_TXT); ALL_TXT.update(EU_TXT)
RELATED = dict(COMBINE)
RELATED.update({"paris": ["london", "rome", "barcelona"], "rome": ["paris", "barcelona", "prague"], "barcelona": ["paris", "rome", "london"],
                "london": ["paris", "prague", "barcelona"], "prague": ["rome", "paris", "london"]})
import content as C

def build_dest(slug, name, is_th):
    path = f"destinations/{slug}.html"
    s = src(path)
    m = meta_of(path)
    R = "../"
    hero_sec = re.search(r'<section class="photo-hero".*?</section>', s, re.S).group(0)
    bg = re.search(r"url\('([^']+)'\)", hero_sec)
    hero_img = bg.group(1) if bg else f"../media/photos/{slug}.jpg"
    if not os.path.exists(os.path.join("destinations", hero_img)):
        hero_img = f"../media/photos/{slug}.jpg"
    lead = strip(re.search(r'<p class="lead">(.*?)</p>', hero_sec, re.S).group(1))
    sections = re.findall(r"<section class=\"section\".*?</section>", s, re.S)
    def sec(pred):
        for x in sections:
            h = re.search(r"<h2[^>]*>(.*?)</h2>", x, re.S)
            if h and pred(strip(h.group(1))):
                return x
        return ""
    about = sec(lambda h: h.startswith("על "))
    about_ps = [strip(p) for p in re.findall(r"<p[^>]*>(.*?)</p>", about, re.S)]
    acts_sec = sec(lambda h: h.startswith("הפרוגרם") or h.startswith("מה לעשות"))
    acts = [(strip(a), strip(b)) for a, b in re.findall(r'<div class="act">.*?<h3>(.*?)</h3><p>(.*?)</p>', acts_sec, re.S)]
    areas_sec = sec(lambda h: h.startswith("אזורי לינה"))
    areas = [(strip(t), strip(a), strip(b)) for t, a, b in re.findall(r'<span class="tag">(.*?)</span><h3>(.*?)</h3><p>(.*?)</p>', areas_sec, re.S)]
    gal = re.findall(r"class=\"gal-item\" style=\"background-image:url\('([^']+)'\)", s)
    strip_imgs = re.findall(r'<img src="([^"]+)" alt="([^"]*)"', (re.search(r'<div class="photo-strip">.*?</div>', s, re.S) or [""])[0] if 'photo-strip' in s else "")
    hotels_sec = sec(lambda h: h.startswith("מלונות נבחרים"))
    hotels = [(strip(t), strip(n), strip(p)) for t, n, p in re.findall(r'<span class="tag">(.*?)</span><h3>(.*?)</h3></div><div class="body"><p>(.*?)</p>', hotels_sec, re.S)]
    faq = [(strip(q), strip(a)) for q, a in re.findall(r"<details><summary>(.*?)</summary><p>(.*?)</p></details>", s, re.S)]
    cta = re.search(r'<div class="cta">\s*<h2>(.*?)</h2>\s*<p>(.*?)</p>', s, re.S)
    for q, a in EXTRA_FAQ.get(slug, []):
        key = q.split()[0]
        if not any(x[0].startswith(key) for x in faq):
            faq.append((q, a))
    m["ld"] = [x for x in m["ld"] if '"FAQPage"' not in x]
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    m["ld"].append('<script type="application/ld+json" data-ew>' + json.dumps(faq_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>")
    assert about_ps and acts and areas and len(gal) == 4 and hotels and faq and cta, (slug, len(about_ps), len(acts), len(areas), len(gal), len(hotels), len(faq))

    parent = ("index.html", "יעדים בתאילנד") if is_th else ("europe.html", "יעדים באירופה")
    crumbs = f'<a href="../">דף הבית</a> / <a href="{parent[0]}">{parent[1]}</a> / {name}'
    prep = "ל" + name
    quote = wa(f"שלום, אשמח להצעה לחופשה ב{name}")
    days, season, arrive, fits = C.FACTS[slug]
    out = head(m, R, preload=hero_img) + chrome_top(R, "th" if is_th else "eu") + '<main id="main">\n'
    out += hero(hero_img, f"נוף מ{name}", name, lead,
                f'<a class="btn btn-gold" href="{quote}" target="_blank" rel="noopener">בקשו הצעה {prep}</a><a class="btn btn-line" href="#hotels">למלונות נבחרים</a>',
                crumbs=crumbs, name=True, coords=C.COORDS[slug])
    pic_ = strip_imgs[1] if len(strip_imgs) > 1 else (gal[0], f"{name}, תמונה מהיעד")
    top = C.ATTR[slug][:6]
    out += f"""<nav class="subnav" aria-label="בעמוד זה"><div class="wrap">
  <a href="#about">על {name}</a><a href="#program">מה לעשות</a><a href="#areas">אזורי לינה</a><a href="#hotels">מלונות</a><a href="#faq">שאלות נפוצות</a>
  <a class="btn btn-gold" href="{quote}" target="_blank" rel="noopener">בקשו הצעה</a>
</div></nav>

<section class="section tight on-light" aria-label="{name} בקצרה">
  <div class="wrap">
    <dl class="dfacts">
      <div><dt>כמה ימים</dt><dd>{days}</dd></div>
      <div><dt>העונה המומלצת</dt><dd>{season}</dd></div>
      <div><dt>איך מגיעים</dt><dd>{arrive}</dd></div>
      <div><dt>למי זה מתאים</dt><dd>{fits}</dd></div>
    </dl>
  </div>
</section>

<section class="section" id="about" aria-labelledby="about-title" style="padding-top:0">
  <div class="wrap split center">
    <div class="prose"><h2 id="about-title">על {name}</h2>{"".join(f"<p>{p}</p>" for p in about_ps)}</div>
    <div class="split-pic"><img src="{pic_[0]}" alt="{pic_[1]}" loading="lazy" decoding="async"></div>
  </div>
</section>

<section class="section bg-foam on-light" id="program" aria-labelledby="do-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="do-title">מה לעשות ב{name}</h2><p>המקומות המרכזיים ביעד. שעות פתיחה, מחירים ותנאי כניסה משתנים, ולכן כדאי לבדוק לפני הביקור.</p></div>
    <ul class="ruled">{"".join(f'<li><span class="kicker">{c}</span><h3>{n}</h3><p>{t}</p></li>' for c, n, e, t in top)}</ul>
    <p class="sec-cta"><a class="btn btn-line" href="{slug}-attractions.html">לכל האטרקציות וטיולי היום ב{name}</a></p>
  </div>
</section>

<section class="section tight" id="gallery" aria-label="{name} בתמונות">
  <div class="wrap"><div class="gallery">{"".join(f'<button class="g-item" type="button" aria-label="הגדלת תמונה {i + 1} מתוך {len(gal)}"><img src="{g}" alt="{name}, תמונה מהיעד" loading="lazy" decoding="async"></button>' for i, g in enumerate(gal))}</div></div>
</section>

<section class="section" id="areas" aria-labelledby="areas-title" style="padding-top:0">
  <div class="wrap">
    <div class="sec-head"><h2 id="areas-title">אזורי לינה</h2><p>איפה כדאי לישון ב{name}, לפי סוג החופשה שאתם מחפשים.</p></div>
    <ul class="ruled">{"".join(f'<li>{"" if t in ("אזור", "") else f"<span class=kicker>{t}</span>"}<h3>{a}</h3><p>{b}</p></li>' for t, a, b in areas)}</ul>
  </div>
</section>

<section class="section bg-foam on-light" id="hotels" aria-labelledby="hotels-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="hotels-title">מלונות נבחרים ב{name}</h2><p>ההמלצה הסופית נקבעת לפי התאריכים, התקציב ומספר הנוסעים.</p></div>
    <ul class="hotels">{"".join(f'<li><span class="area">{t}</span><div><h3>{n}</h3><p>{p}</p></div><a class="btn btn-line" href="{TRAVELOR}" target="_blank" rel="noopener">לבדיקה והזמנה</a></li>' for t, n, p in hotels)}</ul>
    <p class="note">זמינות ומחירים עדכניים מוצגים במנוע ההזמנות, שנפתח בחלון נפרד.</p>
  </div>
</section>

<section class="section" id="faq" aria-labelledby="faq-title">
  <div class="wrap split">
    <h2 id="faq-title">שאלות נפוצות על {name}</h2>
    <div class="faq">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faq)}</div>
  </div>
</section>
"""
    rel = RELATED[slug]
    ct = "".join(tile(f"{c}.html", f"../media/photos/{c}.jpg", ALL_NAME[c], ALL_TXT[c]) for c in rel)
    if is_th:
        hd = f'<h2 id="combine-title">משלבים עם {name}</h2><p>יעדים שנוח לחבר לאותה חופשה. לתמונה המלאה, <a class="more" href="../thailand.html">המדריך לתאילנד</a>.</p>'
    else:
        hd = '<h2 id="combine-title">עוד יעדים באירופה</h2><p>ערים נוספות שאנחנו מתכננים, כל אחת עם אזורי הלינה והאטרקציות שלה.</p>'
    out += f"""<section class="section bg-foam" aria-labelledby="combine-title">
  <div class="wrap">
    <div class="sec-head">{hd}</div>
    <div class="mosaic trio">{ct}</div>
  </div>
</section>
"""
    band_img = strip_imgs[0][0] if strip_imgs else gal[3]
    out += band(band_img, strip(cta.group(1)), strip(cta.group(2)),
                f'<a class="btn btn-gold" href="{quote}" target="_blank" rel="noopener">שלחו הודעה בוואטסאפ</a><a class="btn btn-line" href="{parent[0]}">לעוד {parent[1]}</a>')
    out += "</main>\n" + chrome_bottom(R)
    write(path, fix(out).replace("<span class=kicker>", '<span class="kicker">'))
    build_attractions(slug, name, is_th, gal)

# ------------------------------------------------------------------ listings
def build_listing(path, items, txt, cur, img, alt, h1, lead, crumbs, other, cta):
    m = meta_of(path)
    R = "../"
    out = head(m, R, preload=img) + chrome_top(R, cur) + '<main id="main">\n'
    btn = '<a class="btn btn-gold" href="../thailand.html">מתי לטוס ולאן: המדריך לתאילנד</a>' if cur == "th" else ""
    out += hero(img, alt, h1, lead, btn, crumbs=crumbs, size="is-mid", name=True)
    tiles = "".join(tile(f"{sl}.html", f"../media/photos/{sl}.jpg", n, txt[sl]) for sl, n in items)
    out += f'''<section class="section" aria-label="{h1}">
  <div class="wrap"><div class="mosaic">{tiles}</div></div>
</section>

<section class="section bg-foam on-light" aria-labelledby="other-title">
  <div class="wrap split">
    <div><h2 id="other-title">{other[0]}</h2><p class="lead muted">{other[1]}</p><p style="margin-top:28px"><a class="btn btn-line" href="{other[2]}">{other[3]}</a></p></div>
    <div class="split-pic wide"><img src="{other[4]}" alt="{other[5]}" loading="lazy" decoding="async"></div>
  </div>
</section>
'''
    out += band(cta[0], cta[1], cta[2], f'<a class="btn btn-gold" href="{cta[3]}" target="_blank" rel="noopener">שלחו הודעה בוואטסאפ</a>')
    out += "</main>\n" + chrome_bottom(R)
    write(path, fix(out))

# ------------------------------------------------------------------ services
def build_services():
    m = meta_of("services.html")
    img = "media/photos/andaman-longtail-kayaks.jpg"
    out = head(m, "", preload=img) + chrome_top("", "services") + '<main id="main">\n'
    out += hero(img, "סירות לונגטייל וקיאקים על חוף בתאילנד", "מה נוכל לתכנן עבורכם",
                "כל חבילה מותאמת אישית. ספרו לנו מה אתם מחפשים, ונחזור עם הצעה.",
                '<a class="btn btn-gold" href="index.html#plan">בקשו הצעה</a>',
                crumbs='<a href="./">דף הבית</a> / טיולים וחבילות', size="is-mid", sentence=True)
    out += f'''<section class="section" aria-label="סוגי החופשות">
  <div class="wrap"><div class="mosaic six">{services_tiles("")}</div></div>
</section>

<section class="section bg-foam" aria-labelledby="how-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="how-title">איך זה עובד</h2><p>שלושה צעדים, בלי להתחייב לשום דבר בהתחלה.</p></div>
    {STEPS}
  </div>
</section>
'''
    out += band("media/photos/phuket-aerial-coast.jpg", "בואו נתכנן את הטיול הבא", "שלחו לנו הודעה בוואטסאפ או השאירו פרטים, ונחזור אליכם בהקדם.",
                f'<a class="btn btn-gold" href="index.html#plan">בקשו הצעה עכשיו</a><a class="btn btn-line" href="{WA}" target="_blank" rel="noopener">שלחו הודעה בוואטסאפ</a>')
    out += "</main>\n" + chrome_bottom("")
    write("services.html", fix(out))

# ------------------------------------------------------------------ why
def build_why():
    m = meta_of("why.html")
    img = "media/photos/phuket-boats-shore.jpg"
    out = head(m, "", preload=img) + chrome_top("", "why") + '<main id="main">\n'
    out += hero(img, "סירות לונגטייל על חוף בתאילנד", "העולם גדול. היחס אישי.",
                "יש חופשות שזוכרים בגלל המקום, ויש כאלה שזוכרים כי הכול פשוט הרגיש נכון. אנחנו כאן כדי לתכנן לכם אחת כזאת.",
                '<a class="btn btn-gold" href="index.html#plan">בואו נתכנן את החופשה שלכם</a><a class="btn btn-line" href="#our-way">הדרך שלנו</a>',
                crumbs='<a href="./">דף הבית</a> / למה אנחנו', sentence=True)
    out += '''<div class="facts"><div class="wrap"><ul>
  <li><strong>מענה עד 24 שעות</strong>כל פנייה נענית בתוך יום עסקים, בוואטסאפ או בטלפון.</li>
  <li><strong>עד 9 תשלומים ללא ריבית על מלונות</strong>אפשרות תשלום נוחה, שלא קיימת בכל מערכת.</li>
  <li><strong>יחס אישי מהשיחה הראשונה ועד החזרה</strong>איש קשר אחד שמכיר את הנסיעה שלכם מההתחלה.</li>
</ul></div></div>

<section class="section" id="our-way" aria-labelledby="story-title">
  <div class="wrap split flip">
    <div class="prose">
      <h2 id="story-title">לפני שבוחרים יעד, מכירים את מי שנוסע</h2>
      <p>בוקר שקט מול הים? ימים מלאים בחוויות עם הילדים? או כמה לילות בעיר שתמיד רציתם לגלות? החופשה מתחילה במה שחשוב לכם.</p>
      <p>אנחנו מקשיבים, שואלים ובונים את החלקים יחד: היעד, המלון, המעברים והחוויות שבדרך. כך כל בחירה מתאימה לתמונה הגדולה, ולכם.</p>
      <p class="promise">אתם בחופשה. אנחנו בפרטים.</p>
      <p><a class="more" href="contact.html">בואו נדבר על מה שאתם אוהבים</a></p>
    </div>
    <div class="split-pic"><img src="media/photos/koh-samui.jpg" alt="חוף וים בקו סמוי" loading="lazy" decoding="async"></div>
  </div>
</section>

<section class="section bg-ink" aria-labelledby="benefits-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="benefits-title">מה זה אומר לטוס איתנו?</h2><p>פחות התעסקות בתכנון, יותר מקום לצפות לחופשה.</p></div>
    <ul class="ruled">
      <li><h3>מקשיבים למה שחשוב לכם</h3><p>ההרכב, התקציב, הקצב והדברים שלא תרצו לפספס. ההצעה נבנית סביבכם, עם אפשרויות שמתאימות לסגנון שלכם.</p></li>
      <li><h3>בוחרים מתוך היכרות עם היעד</h3><p>מיקום המלון, זמני המעבר והאיזון בין טיול למנוחה. אנחנו מחברים את הפרטים כדי שהמסלול יהיה נעים גם בפועל.</p></li>
      <li><h3>מרכזים את התכנון עבורכם</h3><p>טיסות, מלונות, העברות ואטרקציות, בהתאם להצעה שתבחרו. כתובת אחת שמכירה את החופשה ואת כל החלקים שלה.</p></li>
      <li><h3>ממשיכים ללוות גם אחרי ההזמנה</h3><p>לשאלה לפני הטיסה או לשינוי במהלך הנסיעה, יש לכם למי לפנות. איש קשר אישי שמכיר את המסלול שלכם מההתחלה.</p></li>
    </ul>
  </div>
</section>

<section class="section" aria-labelledby="included-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="included-title">אתם בוחרים את החלום. אנחנו מחברים את הדרך.</h2><p>מחופשה זוגית ועד מסע משפחתי, בוחרים יחד את השירותים והחוויות שמתאימים לכם.</p></div>
    <div class="mosaic" style="grid-template-columns:repeat(3,1fr)">
      <a class="tile" style="grid-column:auto" href="destinations/"><img src="media/photos/phuket-hill-view.jpg" alt="" loading="lazy" decoding="async"><span class="tile-body"><span class="tile-name">המקום לעצור בו</span><span class="tile-text">מלונות ופתרונות לינה לפי האווירה, המיקום והרכב הנוסעים שלכם.</span><span class="tile-go">לגלות את תאילנד</span></span></a>
      <a class="tile" style="grid-column:auto" href="services.html"><img src="media/photos/andaman-longtail-kayaks.jpg" alt="" loading="lazy" decoding="async"><span class="tile-body"><span class="tile-name">הרגעים לצאת אליהם</span><span class="tile-text">טיולים ואטרקציות שמשאירים מקום גם להרפתקה וגם למנוחה.</span><span class="tile-go">טיולים וחוויות</span></span></a>
      <a class="tile" style="grid-column:auto" href="destinations/europe.html"><img src="media/photos/paris.jpg" alt="" loading="lazy" decoding="async"><span class="tile-body"><span class="tile-name">היעד הבא להתאהב בו</span><span class="tile-text">חופשות עירוניות, נופים וטעמים חדשים, בקצב שנכון לכם.</span><span class="tile-go">להכיר את אירופה</span></span></a>
    </div>
    <ul class="chips"><li>אפשרויות תשלום לפי ההצעה</li><li>התאמה אישית להרכב הנוסעים</li><li>ליווי לפני הנסיעה ובמהלכה</li></ul>
  </div>
</section>
'''
    out += band("media/photos/andaman-karsts.jpg", "ספרו לנו על החופשה שלכם", "יש לכם יעד בראש, או רק חשק לצאת? נתחיל משיחה ונבנה יחד את ההמשך.",
                f'<a class="btn btn-gold" href="index.html#plan">אני רוצה הצעה אישית</a><a class="btn btn-line" href="{WA}" target="_blank" rel="noopener">נדבר בוואטסאפ</a>',
                small="ההצעה מותאמת לתאריכים, להרכב ולתקציב שלכם.")
    out += "</main>\n" + chrome_bottom("")
    write("why.html", fix(out))

# ------------------------------------------------------------------ contact
def build_contact():
    s = src("contact.html")
    m = meta_of("contact.html")
    form = re.search(r'<form id="contact-lead" class="lb-form">.*?</form>', s, re.S).group(0)
    script = re.search(r"<script>\s*document\.getElementById\('contact-lead'\).*?</script>", s, re.S).group(0)
    form = form.replace("כתובת מייל — לא חובה", "כתובת מייל (לא חובה)")
    img = "media/photos/hua-hin.jpg"
    out = head(m, "", preload=img) + chrome_top("", "contact") + '<main id="main">\n'
    out += hero(img, "חוף שקט עם מים צלולים בתאילנד", "נשמח לשמוע מכם", "ספרו לנו על החופשה שאתם רוצים, ונחזור אליכם בהקדם.",
                f'<a class="btn btn-gold" href="{WA}" target="_blank" rel="noopener">שלחו הודעה בוואטסאפ</a><a class="btn btn-line" href="#details">השאירו פרטים</a>',
                crumbs='<a href="./">דף הבית</a> / צור קשר', size="is-mid", sentence=True)
    out += f'''<section class="section tight" aria-label="דרכי יצירת קשר">
  <div class="wrap">
    <div class="ways">
      <a href="{WA}" target="_blank" rel="noopener"><span class="how">וואטסאפ</span><span class="what">שלחו הודעה</span><span class="sub">הדרך המהירה ביותר לקבל מענה</span></a>
      <a href="tel:+972555635730"><span class="how">טלפון</span><span class="what" dir="ltr" style="text-align:right">055-563-5730</span><span class="sub">זמינים בשעות הפעילות, 08:00–18:00</span></a>
      <a href="mailto:eastandwestltd2021@gmail.com"><span class="how">אימייל</span><span class="what">כתבו לנו</span><span class="sub">לשאלות, הצעות ומסמכים</span></a>
    </div>
  </div>
</section>

<section class="section bg-ink" id="details" aria-labelledby="lead-title">
  <div class="wrap plan">
    <div class="plan-copy">
      <h2 id="lead-title">תנו לנו לתכנן עבורכם את החופשה</h2>
      <p>מלאו את הפרטים והמשיכו לוואטסאפ לשליחת הבקשה. נחזור עם הצעה שמתאימה לכם.</p>
    </div>
    {form}
  </div>
</section>
</main>
'''
    out += chrome_bottom("", script + "\n")
    write("contact.html", fix(out))

# ------------------------------------------------------------------ agents
def build_agents():
    m = meta_of("destinations/agents.html")
    R = "../"
    img = "../media/photos/koh-samui.jpg"
    join = wa("שלום, אני מעוניין/ת להצטרף כסוכן/ת")
    out = head(m, R, preload=img) + chrome_top(R, "agents") + '<main id="main">\n'
    out += hero(img, "חוף וים בקו סמוי", "מחפשים סוכני נסיעות",
                "אם יש לכם ניסיון או תשוקה לתכנון חופשות, נשמח להכיר אתכם. מצטרפים אלינו כסוכנים, עם מערך מקצועי שמלווה אתכם לאורך הדרך.",
                f'<a class="btn btn-gold" href="{join}" target="_blank" rel="noopener">שלחו פרטים בוואטסאפ</a><a class="btn btn-line" href="#how">איך זה עובד</a>',
                crumbs='<a href="../">דף הבית</a> / דרושים', size="is-mid", sentence=True)
    out += f'''<section class="section" aria-labelledby="who-title">
  <div class="wrap split">
    <h2 id="who-title">את מי אנחנו מחפשים</h2>
    <ul class="ruled one">
      <li><p>אנשים עם רקע בתיירות או בשירות לקוחות, או כאלה שרוצים להתחיל</p></li>
      <li><p>יכולת הקשבה לצרכים של לקוחות ותכנון חופשה לפי מה שחשוב להם</p></li>
      <li><p>נכונות ללמוד יעדים, מלונות וספקים באופן שוטף</p></li>
      <li><p>זמינות לתקשורת עם לקוחות בוואטסאפ ובטלפון</p></li>
    </ul>
  </div>
</section>

<section class="section bg-foam" id="how" aria-labelledby="how-title">
  <div class="wrap">
    <div class="sec-head solo"><h2 id="how-title">איך זה עובד</h2></div>
    <ol class="steps">
      <li><h3>שיחת היכרות</h3><p>נכיר אתכם, את הניסיון שלכם ואת מה שאתם מחפשים בעבודה.</p></li>
      <li><h3>הכשרה והיכרות עם היעדים</h3><p>תכירו את היעדים, את סוגי המלונות ואת האפשרויות שאנחנו עובדים איתן.</p></li>
      <li><h3>מתחילים לעבוד</h3><p>תתחילו לבנות הצעות לחופשות, ונלווה אתכם בכל שלב.</p></li>
    </ol>
  </div>
</section>
'''
    out += '<div id="apply"></div>' + band("../media/photos/phuket-aerial-coast.jpg", "רוצים להצטרף?", "שלחו לנו הודעה קצרה עם שמכם, ניסיונכם והיעדים שאתם מכירים, ונחזור אליכם.",
                f'<a class="btn btn-gold" href="{join}" target="_blank" rel="noopener">שלחו הודעה בוואטסאפ</a>')
    out += "</main>\n" + chrome_bottom(R)
    write("destinations/agents.html", fix(out))

# ------------------------------------------------------------------ legal
def build_legal(path, img):
    s = src(path)
    m = meta_of(path)
    main = re.search(r"<main>(.*?)</main>", s, re.S).group(1)
    h1 = strip(re.search(r"<h1>(.*?)</h1>", main, re.S).group(1))
    main = re.sub(r"<h1>.*?</h1>", "", main, count=1, flags=re.S)
    out = head(m, "", preload=img) + chrome_top("") + '<main id="main">\n'
    out += hero(img, "נוף חוף בתאילנד", h1, crumbs=f'<a href="./">דף הבית</a> / {h1}', size="is-short", sentence=True)
    out += f'<div class="wrap narrow legal">{main.strip()}</div>\n</main>\n' + chrome_bottom("")
    write(path, fix(out))

# ------------------------------------------------------------------ run
def run_core():
    build_home()
    for sl, n in TH: build_dest(sl, n, True)
    for sl, n in EU: build_dest(sl, n, False)
    build_listing("destinations/index.html", TH, TH_TXT, "th", "../media/photos/phi-phi.jpg", "מפרץ טורקיז באיי פי פי",
                  "יעדים בתאילנד", "עשרה יעדים, מהעיר ועד הים. לכל אחד אזורי הלינה המרכזיים, סוגי המלונות ומה לעשות שם. אחר כך נבנה לכם את ההצעה הנכונה.",
                  '<a href="../">דף הבית</a> / יעדים בתאילנד',
                  ("וגם אירופה", "חמישה יעדים מובילים באירופה, עם אזורי לינה, מלונות ומה לעשות בכל עיר.", "europe.html", "ליעדים באירופה", "../media/photos/paris.jpg", "מגדל אייפל ונהר הסן בפריז"),
                  ("../media/photos/phuket-aerial-coast.jpg", "לא בטוחים איזה יעד מתאים?", "ספרו לנו על הנסיעה שאתם חולמים עליה, ונמליץ על השילוב הנכון.", wa("שלום, אני רוצה עזרה בבחירת יעד בתאילנד")))
    build_listing("destinations/europe.html", EU, EU_TXT, "eu", "../media/photos/paris.jpg", "מגדל אייפל ונהר הסן בפריז",
                  "יעדים באירופה", "חמש ערים שכדאי לחוות, עם אזורי לינה, סוגי מלונות ומה לעשות בכל אחת.",
                  '<a href="../">דף הבית</a> / יעדים באירופה',
                  ("ומה עם תאילנד?", "עשרה יעדים בתאילנד, מבנגקוק ועד האיים, עם אזורי לינה, מלונות ומה לעשות בכל אחד.", "index.html", "ליעדים בתאילנד", "../media/photos/andaman-longtail-kayaks.jpg", "סירות לונגטייל על חוף בתאילנד"),
                  ("../media/photos/rome.jpg", "מתכננים טיול באירופה?", "ספרו לנו על הטיול שאתם חולמים עליו, ונבנה לכם מסלול מותאם.", wa("שלום, אני מתכנן/ת טיול באירופה")))
    build_services(); build_why(); build_contact(); build_agents()
    build_legal("privacy.html", "media/photos/khao-lak.jpg")
    build_legal("terms.html", "media/photos/khao-lak.jpg")
    build_legal("accessibility.html", "media/photos/khao-lak.jpg")
    print("built")

# ------------------------------------------------------------------ Thailand guide (new page)
def L(slug):
    return f'<a href="destinations/{slug}.html">{TH_NAME[slug]}</a>'

GUIDE_FAQ = [
 ("מתי הכי כדאי לטוס לתאילנד?", "לרוב היעדים, נובמבר עד אפריל הם החודשים היבשים והנוחים. היוצאים מן הכלל הם קו סמוי וקו פאנגאן שבמפרץ תאילנד: שם נוח בדרך כלל מינואר עד ספטמבר, ולכן הם מתאימים במיוחד לחופשת קיץ."),
 ("כמה זמן צריך לחופשה בתאילנד?", "שבוע מספיק ליעד חוף אחד, עם או בלי שני לילות בבנגקוק. עשרה ימים עד שבועיים מאפשרים לשלב עיר, אי אחד או שניים, ולפעמים גם את הצפון."),
 ("האם ישראלים צריכים ויזה לתאילנד?", "נכון לדצמבר 2026, בעלי דרכון ישראלי נכנסים לתאילנד ללא ויזה לשהייה של עד 30 יום. לפני ההגעה ממלאים טופס כניסה דיגיטלי (TDAC) באתר רשות ההגירה של תאילנד, ללא תשלום. הכללים משתנים מעת לעת, ולכן חשוב לוודא אותם מול הגורמים הרשמיים לפני הטיסה."),
 ("כמה זמן נמשכת הטיסה מישראל לתאילנד?", "טיסה ישירה מתל אביב לבנגקוק או לפוקט נמשכת כ-11 שעות."),
 ("איזה יעד בתאילנד מתאים למשפחות עם ילדים?", "פוקט, קאו לאק, קו סמוי והואה הין מציעים חופים נוחים ומלונות משפחתיים. הבחירה ביניהם תלויה בעיקר בעונה ובכמה מעברים אתם רוצים במהלך החופשה."),
 ("פוקט או קו סמוי?", "שני האיים מתאימים לחופשת חוף, וההבדל המרכזי הוא העונה. פוקט נמצאת על ים אנדמן ובשיאה בין נובמבר לאפריל. קו סמוי נמצא במפרץ תאילנד, ונוח בו גם בחודשי הקיץ."),
]

def build_guide():
    title = "תאילנד: המדריך לחופשה. מתי לטוס, לאן ולכמה זמן | East &amp; West"
    desc = "מדריך תאילנד בעברית: מתי העונה הטובה בכל אזור, איזה יעד מתאים לכם, כמה ימים צריך, איך עוברים בין האיים ומה צריך לדעת על הכניסה למדינה."
    url = BASE + "/thailand.html"
    ld = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "דף הבית", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "המדריך לתאילנד", "item": url}]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in GUIDE_FAQ]},
        {"@context": "https://schema.org", "@type": "Article", "headline": "תאילנד: המדריך לחופשה", "inLanguage": "he",
         "dateModified": "2026-12-15", "datePublished": "2026-12-15", "mainEntityOfPage": url,
         "image": BASE + "/media/photos/andaman-longtail-kayaks.jpg",
         "author": {"@type": "Organization", "name": "East & West", "url": BASE + "/"},
         "publisher": {"@type": "Organization", "name": "East & West", "logo": {"@type": "ImageObject", "url": BASE + "/icon-512.png"}}},
    ]
    m = {"title": title, "desc": desc, "canonical": url, "ogimg": BASE + "/media/photos/andaman-longtail-kayaks.jpg", "noindex": False,
         "ld": ['<script type="application/ld+json" data-ew>' + json.dumps(x, ensure_ascii=False).replace("</", "<\\/") + "</script>" for x in ld]}
    img = "media/photos/andaman-longtail-kayaks.jpg"
    out = head(m, "", preload=img) + chrome_top("", "th") + '<main id="main">\n'
    out += hero(img, "סירות לונגטייל צבעוניות על חוף בדרום תאילנד", "תאילנד",
                "המדריך לחופשה: מתי לטוס, איזה יעד מתאים לכם, כמה ימים צריך ואיך מחברים בין העיר, האיים והצפון.",
                '<a class="btn btn-gold" href="index.html#plan">בקשו הצעה לתאילנד</a><a class="btn btn-line" href="destinations/">לכל עשרת היעדים</a>',
                crumbs='<a href="./">דף הבית</a> / המדריך לתאילנד', name=True)
    out += f'''<section class="section tight" aria-label="תאילנד בקצרה">
  <div class="wrap">
    <dl class="keyfacts">
      <div><dt>טיסה ישירה</dt><dd>כ-11 שעות</dd><small>מתל אביב לבנגקוק או לפוקט</small></div>
      <div><dt>כניסה לישראלים</dt><dd>עד 30 יום</dd><small>ללא ויזה, עם טופס כניסה דיגיטלי שממלאים מראש</small></div>
      <div><dt>הפרש שעות</dt><dd>4 עד 5 שעות</dd><small>תאילנד מקדימה את ישראל: 5 בחורף, 4 בקיץ</small></div>
      <div><dt>מטבע</dt><dd>באט תאילנדי</dd><small>כרטיסי אשראי מתקבלים במלונות ובקניונים, ובשווקים עדיף מזומן</small></div>
    </dl>
    <p class="asof">המידע על הכניסה והטיסות נכון לדצמבר 2026. לפני הזמנה כדאי לוודא אותו מול חברת התעופה ורשות ההגירה של תאילנד.</p>
  </div>
</section>

<section class="section bg-foam" id="when" aria-labelledby="when-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="when-title">מתי לטוס לתאילנד</h2><p>לתאילנד אין עונה אחת. לשני החופים שלה מזג אוויר שונה, ולכן יש יעד טוב כמעט בכל חודש בשנה.</p></div>
    <table class="seasons">
      <thead><tr><th scope="col">אזור</th><th scope="col">החודשים הנוחים</th><th scope="col">כדאי לדעת</th></tr></thead>
      <tbody>
        <tr><th scope="row">ים אנדמן: {L("phuket")}, {L("krabi")}, {L("phi-phi")}, {L("khao-lak")}</th><td data-l="החודשים הנוחים">נובמבר עד אפריל</td><td data-l="כדאי לדעת">בין מאי לאוקטובר יש יותר גשם והים סוער יותר. הפארק הימי של איי סימילאן סגור בחודשי המונסון.</td></tr>
        <tr><th scope="row">מפרץ תאילנד: {L("koh-samui")}, {L("koh-phangan")}</th><td data-l="החודשים הנוחים">ינואר עד ספטמבר</td><td data-l="כדאי לדעת">הגשמים החזקים יורדים בעיקר בין אוקטובר לדצמבר. בחירה טובה לחופשת קיץ.</td></tr>
        <tr><th scope="row">מרכז: {L("bangkok")}, {L("pattaya")}, {L("hua-hin")}</th><td data-l="החודשים הנוחים">נובמבר עד פברואר</td><td data-l="כדאי לדעת">מרץ עד מאי חמים מאוד. בעונת הגשמים הממטרים בדרך כלל קצרים, ואפשר לטייל גם בה.</td></tr>
        <tr><th scope="row">צפון: {L("chiang-mai")}</th><td data-l="החודשים הנוחים">נובמבר עד פברואר</td><td data-l="כדאי לדעת">בקרים קרירים ונעימים. במרץ ובאפריל יש באזור עשן משריפות חקלאיות.</td></tr>
      </tbody>
    </table>
  </div>
</section>

<section class="section" id="where" aria-labelledby="where-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="where-title">איזה יעד מתאים לכם</h2><p>נקודת פתיחה לפי סוג החופשה. את הבחירה הסופית עושים לפי התאריכים, ההרכב והתקציב שלכם.</p></div>
    <ul class="ruled">
      <li><h3>משפחות עם ילדים</h3><p>{L("phuket")}, {L("khao-lak")}, {L("koh-samui")} ו{L("hua-hin")}: חופים נוחים, מלונות משפחתיים ומעט מעברים.</p></li>
      <li><h3>זוגות וירח דבש</h3><p>{L("koh-samui")}, {L("krabi")} ו{L("phi-phi")}: מפרצים שקטים, נופים של צוקים וים, ומלונות עם פרטיות.</p></li>
      <li><h3>חברים וחיי לילה</h3><p>{L("bangkok")}, {L("pattaya")}, אזור פטונג ב{L("phuket")} ו{L("koh-phangan")}.</p></li>
      <li><h3>טבע ותרבות</h3><p>{L("chiang-mai")} בצפון, עם הרים, מקדשים ושווקים, בשילוב כמה ימים ב{L("bangkok")}.</p></li>
      <li><h3>חופשה קצרה בלי טיסת פנים</h3><p>{L("bangkok")} עם {L("pattaya")} או {L("hua-hin")}, שתיהן במרחק נסיעה מהעיר.</p></li>
      <li><h3>פעם ראשונה בתאילנד</h3><p>{L("bangkok")} לכמה לילות, ואחריה {L("phuket")} או {L("koh-samui")}, לפי העונה.</p></li>
    </ul>
  </div>
</section>

<section class="section bg-ink" id="routes" aria-labelledby="routes-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="routes-title">כמה ימים צריך, ומסלולים לדוגמה</h2><p>שלוש דוגמאות לחלוקת ימים. כל מסלול נבנה מחדש לפי מי שנוסע.</p></div>
    <ul class="ruled">
      <li><h3>שבוע: עיר וחוף</h3><p>שני לילות ב{L("bangkok")}, ואחריהם חמישה לילות ב{L("phuket")} או ב{L("koh-samui")}.</p></li>
      <li><h3>עשרה ימים: ים אנדמן</h3><p>{L("bangkok")}, אחריה {L("krabi")}, ומשם בשיט ל{L("phi-phi")} ול{L("phuket")}.</p></li>
      <li><h3>שבועיים: צפון ואיים</h3><p>{L("bangkok")}, {L("chiang-mai")}, ואז {L("koh-samui")} ו{L("koh-phangan")}.</p></li>
      <li><h3>שבוע במקום אחד</h3><p>מלון אחד ב{L("khao-lak")} או ב{L("hua-hin")}, למי שרוצה לנוח בלי לארוז מזוודה באמצע.</p></li>
    </ul>
  </div>
</section>

<section class="section" id="moving" aria-labelledby="moving-title">
  <div class="wrap split">
    <div class="prose">
      <h2 id="moving-title">איך עוברים בין היעדים</h2>
      <p>טיסות הפנים מבנגקוק ל{L("phuket")}, ל{L("krabi")}, ל{L("koh-samui")} ול{L("chiang-mai")} קצרות: בין שעה לשעה וחצי.</p>
      <p>ל{L("phi-phi")} מגיעים בשיט מפוקט או מקרבי, בין שעה לשעתיים. ל{L("koh-phangan")} אין שדה תעופה, ומגיעים אליו במעבורת מקו סמוי, כחצי שעה עד שלושת רבעי שעה.</p>
      <p>{L("pattaya")} נמצאת כשעתיים נסיעה מבנגקוק ו{L("hua-hin")} כשלוש שעות. {L("khao-lak")} נמצא כשעה עד שעה וחצי צפונית לשדה התעופה של פוקט.</p>
      <p>את ההעברות, המעבורות וטיסות הפנים אנחנו מתאמים כחלק מההצעה, כך שכל מעבר מחובר לזה שלפניו.</p>
    </div>
    <div class="split-pic"><img src="media/photos/phi-phi.jpg" alt="סירה במפרץ טורקיז באיי פי פי" loading="lazy" decoding="async"></div>
  </div>
</section>

<section class="section bg-foam" id="entry" aria-labelledby="entry-title">
  <div class="wrap split">
    <h2 id="entry-title">כניסה לתאילנד לבעלי דרכון ישראלי</h2>
    <div>
      <ul class="ruled one">
        <li><h3>פטור מוויזה עד 30 יום</h3><p>מאז ספטמבר 2026 הפטור לתיירים ישראלים הוא ל-30 יום. לשהייה ארוכה יותר צריך להסדיר ויזה מראש.</p></li>
        <li><h3>טופס כניסה דיגיטלי (TDAC)</h3><p>כל נוסע, כולל ילדים, ממלא את הטופס באתר רשות ההגירה של תאילנד בשלושת הימים שלפני ההגעה. המילוי אינו כרוך בתשלום.</p></li>
        <li><h3>דרכון וכרטיס יציאה</h3><p>מומלץ שהדרכון יהיה בתוקף לשישה חודשים לפחות. בביקורת הגבולות עשויים לבקש כרטיס טיסה ליציאה מהמדינה.</p></li>
      </ul>
      <p class="asof">נכון לדצמבר 2026. הכללים משתנים, ולכן יש לוודא אותם מול הגורמים הרשמיים לפני הטיסה.</p>
    </div>
  </div>
</section>

<section class="section" aria-labelledby="gfaq-title">
  <div class="wrap split">
    <h2 id="gfaq-title">שאלות נפוצות על חופשה בתאילנד</h2>
    <div class="faq">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in GUIDE_FAQ)}</div>
  </div>
</section>
'''
    out += more_guides("thailand.html")
    out += band("media/photos/andaman-karsts.jpg", "נבנה לכם את החופשה בתאילנד", "ספרו לנו מתי אתם רוצים לטוס, מי נוסע ומה חשוב לכם. נחזור עם הצעה מותאמת.",
                f'<a class="btn btn-gold" href="index.html#plan">בקשו הצעה</a><a class="btn btn-line" href="{wa("שלום, אשמח להצעה לחופשה בתאילנד")}" target="_blank" rel="noopener">שלחו הודעה בוואטסאפ</a>')
    out += "</main>\n" + chrome_bottom("")
    write("thailand.html", fix(out))

def build_404():
    m = {"title": "העמוד לא נמצא | East &amp; West", "desc": "העמוד שחיפשתם לא נמצא.", "canonical": BASE + "/", "ogimg": BASE + "/media/photos/phuket-aerial-coast.jpg", "noindex": True, "ld": []}
    out = head(m, "/").replace('href="/ew.css"', 'href="/ew.css"') + chrome_top("/") + '<main id="main">\n'
    out += hero("/media/photos/phi-phi.jpg", "מפרץ טורקיז באיי פי פי", "העמוד הזה יצא לחופשה",
                "לא מצאנו את העמוד שחיפשתם. אפשר לחזור לדף הבית או לעבור ליעדים.",
                '<a class="btn btn-gold" href="/">לדף הבית</a><a class="btn btn-line" href="/destinations/">ליעדים בתאילנד</a>', sentence=True)
    out += "</main>\n" + chrome_bottom("/")
    write("404.html", fix(out))

def run_guide():
    build_guide(); build_404()

# ------------------------------------------------------------------ extra guides
GUIDES = [("thailand.html", "המדריך לתאילנד", "מתי לטוס, לאן ולכמה זמן", "media/photos/andaman-longtail-kayaks.jpg"),
          ("thailand-with-kids.html", "תאילנד עם ילדים", "יעדים, עונות לפי חופשות בית הספר ומה חשוב במלון", "media/photos/khao-lak.jpg"),
          ("thailand-honeymoon.html", "ירח דבש בתאילנד", "היעדים השקטים, שילובים ומתי לטוס", "media/photos/koh-samui.jpg"),
          ("phuket-or-koh-samui.html", "פוקט או קו סמוי", "ההבדלים בעונה, באווירה ובדרך להגיע", "media/photos/phuket.jpg"),
          ("thailand-cost.html", "כמה עולה חופשה בתאילנד", "ממה מורכב המחיר ואיפה אפשר לחסוך", "media/photos/hua-hin.jpg")]

def more_guides(current):
    t = "".join(tile(h, img, n, txt, "למדריך") for h, n, txt, img in GUIDES if h != current)
    return f'''<section class="section bg-foam" aria-labelledby="more-title">
  <div class="wrap">
    <div class="sec-head solo"><h2 id="more-title">עוד מדריכים לתאילנד</h2></div>
    <div class="mosaic quad">{t}</div>
  </div>
</section>
'''

def article(slug, title, desc, h1, lead, img, alt, crumb, body, faq, cta_h2, wa_text):
    url = BASE + "/" + slug
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "דף הבית", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "המדריך לתאילנד", "item": BASE + "/thailand.html"},
            {"@type": "ListItem", "position": 3, "name": crumb, "item": url}]},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in faq]},
          {"@context": "https://schema.org", "@type": "Article", "headline": crumb, "inLanguage": "he", "dateModified": "2026-12-15", "datePublished": "2026-12-15",
           "mainEntityOfPage": url, "image": BASE + "/" + img, "author": {"@type": "Organization", "name": "East & West", "url": BASE + "/"},
           "publisher": {"@type": "Organization", "name": "East & West", "logo": {"@type": "ImageObject", "url": BASE + "/icon-512.png"}}}]
    m = {"title": title, "desc": desc, "canonical": url, "ogimg": BASE + "/" + img, "noindex": False,
         "ld": ['<script type="application/ld+json" data-ew>' + json.dumps(x, ensure_ascii=False).replace("</", "<\\/") + "</script>" for x in ld]}
    out = head(m, "", preload=img) + chrome_top("", "th") + '<main id="main">\n'
    out += hero(img, alt, h1, lead, '<a class="btn btn-gold" href="index.html#plan">בקשו הצעה</a><a class="btn btn-line" href="thailand.html">למדריך המלא לתאילנד</a>',
                crumbs=f'<a href="./">דף הבית</a> / <a href="thailand.html">המדריך לתאילנד</a> / {crumb}', size="is-mid", sentence=True)
    out += body
    out += f'''<section class="section" aria-labelledby="afaq-title">
  <div class="wrap split">
    <h2 id="afaq-title">שאלות נפוצות</h2>
    <div class="faq">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faq)}</div>
  </div>
</section>
'''
    out += more_guides(slug)
    out += band("media/photos/andaman-karsts.jpg", cta_h2, "ספרו לנו מתי אתם רוצים לטוס, מי נוסע ומה חשוב לכם. נחזור עם הצעה מותאמת.",
                f'<a class="btn btn-gold" href="index.html#plan">בקשו הצעה</a><a class="btn btn-line" href="{wa(wa_text)}" target="_blank" rel="noopener">שלחו הודעה בוואטסאפ</a>')
    out += "</main>\n" + chrome_bottom("")
    write(slug, fix(out))

def sec(h2, lead, inner, bg="", sid=""):
    cls = "section" + (" " + bg if bg else "")
    return f'''<section class="{cls}"{f' id="{sid}"' if sid else ''}>
  <div class="wrap">
    <div class="sec-head"><h2>{h2}</h2><p>{lead}</p></div>
    {inner}
  </div>
</section>
'''

def build_articles():
    # ---- kids
    body = sec("היעדים שמתאימים למשפחות", "ארבעה יעדים עם חופים נוחים, מלונות משפחתיים ומעט מעברים.",
        f'''<ul class="ruled">
      <li><h3>{L("phuket")}</h3><p>שדה תעופה בינלאומי, מבחר גדול של מלונות משפחתיים והרבה מה לעשות ביום בלי ים. באזורים כמו קמאלה ומאי קאו שקט יותר מאשר בפטונג.</p></li>
      <li><h3>{L("khao-lak")}</h3><p>חוף ארוך ורגוע, כשעה עד שעה וחצי נסיעה משדה התעופה של פוקט. מתאים למי שרוצה ריזורט אחד ומנוחה.</p></li>
      <li><h3>{L("koh-samui")}</h3><p>אי במפרץ תאילנד עם שדה תעופה משלו. הבחירה הטבעית לחופשת הקיץ, כי העונה בו הפוכה מזו של פוקט.</p></li>
      <li><h3>{L("hua-hin")}</h3><p>עיירת נופש שקטה כשלוש שעות נסיעה מבנגקוק, בלי טיסת פנים. נוח לשלב עם כמה לילות בעיר.</p></li>
    </ul>''')
    body += sec("מתי לטוס, לפי חופשות בית הספר", "העונה בתאילנד משתנה בין החופים, ולכן היעד הנכון תלוי בחופשה שבה אתם טסים.",
        f'''<table class="seasons">
      <thead><tr><th scope="col">חופשה</th><th scope="col">היעד המומלץ</th><th scope="col">כדאי לדעת</th></tr></thead>
      <tbody>
        <tr><th scope="row">חנוכה (דצמבר)</th><td data-l="היעד המומלץ">{L("phuket")}, {L("khao-lak")}, {L("krabi")}</td><td data-l="כדאי לדעת">שיא העונה בים אנדמן. הביקוש גבוה, ולכן כדאי להזמין מוקדם.</td></tr>
        <tr><th scope="row">פסח (מרץ או אפריל)</th><td data-l="היעד המומלץ">{L("phuket")}, {L("khao-lak")}, {L("koh-samui")}</td><td data-l="כדאי לדעת">עדיין יבש בשני החופים, וחם מאוד בבנגקוק ובמרכז.</td></tr>
        <tr><th scope="row">החופש הגדול (יולי ואוגוסט)</th><td data-l="היעד המומלץ">{L("koh-samui")}, {L("koh-phangan")}</td><td data-l="כדאי לדעת">בים אנדמן זו עונת המונסון. במפרץ תאילנד מזג האוויר נוח בדרך כלל.</td></tr>
        <tr><th scope="row">סוכות (ספטמבר או אוקטובר)</th><td data-l="היעד המומלץ">{L("koh-samui")} בתחילת העונה, או {L("bangkok")} עם {L("hua-hin")}</td><td data-l="כדאי לדעת">תקופת מעבר עם יותר גשם ברוב האזורים. כדאי להתייעץ לפי התאריכים המדויקים.</td></tr>
      </tbody>
    </table>''', "bg-foam")
    body += sec("מה חשוב בבחירת מלון עם ילדים", "הפרטים הקטנים שקובעים אם החופשה תהיה נוחה.",
        '''<ul class="ruled">
      <li><h3>חדרים שמתאימים להרכב</h3><p>חדר משפחתי, חדרים מחוברים או וילה. לא כל מלון מאפשר ארבעה או חמישה בחדר אחד, ולכן בודקים זאת לפני ההזמנה.</p></li>
      <li><h3>בריכות ופעילות לילדים</h3><p>בריכת ילדים, מגלשות או מועדון ילדים, לפי הגילים. יש מלונות עם פארק מים בתוך המתחם.</p></li>
      <li><h3>חוף שנוח לשחייה</h3><p>לא בכל חוף הים רגוע בכל עונה. בוחרים אזור לפי החודש שבו אתם טסים.</p></li>
      <li><h3>מעט מעברים</h3><p>עם ילדים קטנים עדיף יעד אחד או שניים, והעברות פרטיות ישירות משדה התעופה למלון.</p></li>
    </ul>''')
    article("thailand-with-kids.html", "תאילנד עם ילדים: יעדים, עונות ומלונות למשפחות | East &amp; West",
            "חופשה משפחתית בתאילנד: אילו יעדים מתאימים לילדים, לאן לטוס בכל חופשת בית ספר, ומה חשוב לבדוק במלון לפני שמזמינים.",
            "תאילנד עם ילדים", "אילו יעדים מתאימים למשפחות, לאן לטוס בכל חופשה, ומה חשוב לבדוק במלון.",
            "media/photos/khao-lak.jpg", "חוף ירוק ומים צלולים בקאו לאק מהאוויר", "תאילנד עם ילדים", body,
            [("לאיזה יעד בתאילנד כדאי לטוס עם ילדים בקיץ?", "בחודשי יולי ואוגוסט קו סמוי הוא הבחירה הנפוצה, כי במפרץ תאילנד מזג האוויר נוח בדרך כלל בזמן שבים אנדמן יש מונסון."),
             ("כמה ימים צריך לחופשה משפחתית בתאילנד?", "בגלל טיסה של כ-11 שעות לכל כיוון, עשרה ימים עד שבועיים נותנים זמן להתאושש וליהנות. אפשר גם שבוע ביעד אחד."),
             ("כדאי לשלב בנגקוק בחופשה עם ילדים?", "שניים או שלושה לילות בבנגקוק מספיקים לרוב המשפחות, בתחילת החופשה או בסופה. מי שמעדיף בלי עיר גדולה יכול לנחות ישירות בפוקט בעונה שבה פועלות טיסות ישירות."),
             ("האם צריך ויזה לילדים?", "נכון לדצמבר 2026 בעלי דרכון ישראלי נכנסים ללא ויזה עד 30 יום, וגם לילדים ממלאים טופס כניסה דיגיטלי לפני ההגעה. יש לוודא את הכללים מול הגורמים הרשמיים לפני הטיסה.")],
            "נבנה לכם חופשה משפחתית בתאילנד", "שלום, אשמח להצעה לחופשה משפחתית בתאילנד")

    # ---- honeymoon
    body = sec("היעדים לזוגות", "מקומות שקטים עם נוף, פרטיות ומלונות שמתאימים לחופשה זוגית.",
        f'''<ul class="ruled">
      <li><h3>{L("koh-samui")}</h3><p>מפרצים רגועים, ריזורטים עם וילות ובריכות פרטיות, ושיט קצר לקו פאנגאן.</p></li>
      <li><h3>{L("krabi")}</h3><p>צוקי אבן גיר מעל הים, חופים שמגיעים אליהם בסירה, ואווירה רגועה יותר מזו של פוקט.</p></li>
      <li><h3>{L("phi-phi")}</h3><p>לילה או שניים על האי מאפשרים ליהנות מהמפרצים בשעות השקטות, אחרי שסירות טיולי היום עוזבות.</p></li>
      <li><h3>{L("khao-lak")}</h3><p>חוף ארוך ושקט, למי שרוצה מנוחה אמיתית בלי המולה.</p></li>
      <li><h3>{L("phuket")}</h3><p>באזורים כמו מאי קאו ופאנווה יש ריזורטים מפנקים ושקט, עם כל היתרונות של אי גדול.</p></li>
      <li><h3>{L("chiang-mai")}</h3><p>תוספת של כמה ימים בצפון, בין הרים ומקדשים, למי שרוצה יותר מחוף.</p></li>
    </ul>''')
    body += sec("שילובים שעובדים", "דוגמאות לחלוקת ימים. כל מסלול נבנה לפי התאריכים והקצב שלכם.",
        f'''<ul class="ruled">
      <li><h3>עשרה ימים בים אנדמן</h3><p>{L("krabi")}, {L("phi-phi")} ו{L("phuket")}, עם מעברים קצרים בשיט. מתאים מנובמבר עד אפריל.</p></li>
      <li><h3>עשרה ימים במפרץ</h3><p>{L("bangkok")} לשני לילות, ואחריה {L("koh-samui")} ו{L("koh-phangan")}. מתאים במיוחד לחתונות קיץ.</p></li>
      <li><h3>שבועיים: צפון ואי</h3><p>{L("bangkok")}, {L("chiang-mai")}, ולסיום שבוע על חוף אחד.</p></li>
      <li><h3>שבוע במלון אחד</h3><p>וילה עם בריכה פרטית ב{L("koh-samui")} או ב{L("khao-lak")}, בלי לארוז באמצע.</p></li>
    </ul>''', "bg-ink")
    body += sec("מתי לטוס", "התאריך של החתונה קובע לא מעט.",
        f'''<div class="prose"><p>לזוגות שמתחתנים בסתיו ובחורף, ים אנדמן ({L("phuket")}, {L("krabi")}, {L("phi-phi")}, {L("khao-lak")}) בעונה היבשה מנובמבר עד אפריל.</p>
      <p>לזוגות שמתחתנים באביב המאוחר ובקיץ, {L("koh-samui")} ו{L("koh-phangan")} נוחים בדרך כלל עד ספטמבר.</p>
      <p>לפירוט לפי אזור, ראו את <a href="thailand.html#when">טבלת העונות במדריך לתאילנד</a>.</p></div>''')
    article("thailand-honeymoon.html", "ירח דבש בתאילנד: יעדים, מסלולים ומתי לטוס | East &amp; West",
            "ירח דבש בתאילנד: היעדים השקטים לזוגות, שילובים של איים וצפון, ואיך לבחור יעד לפי תאריך החתונה.",
            "ירח דבש בתאילנד", "היעדים השקטים, השילובים שעובדים, ואיך בוחרים לפי תאריך החתונה.",
            "media/photos/koh-samui.jpg", "חוף וים בקו סמוי", "ירח דבש בתאילנד", body,
            [("כמה זמן כדאי לירח דבש בתאילנד?", "עשרה ימים עד שבועיים מאפשרים לשלב שניים או שלושה יעדים בלי למהר. אפשר גם שבוע במלון אחד, למי שרוצה בעיקר לנוח."),
             ("איזה אי הכי מתאים לזוגות?", "קו סמוי וקרבי הם הבחירות הנפוצות, והבחירה ביניהם תלויה בעיקר בעונה: קרבי בחורף, קו סמוי בקיץ."),
             ("אפשר לשלב תאילנד עם יעד נוסף?", "כן. מי שרוצה לשלב עיר או מדינה נוספת בדרך יכול לבנות מסלול עם עצירה. ספרו לנו מה אתם מחפשים ונבדוק את האפשרויות."),
             ("מתי כדאי להזמין?", "לתאריכים של שיא העונה, ובמיוחד סביב דצמבר ותחילת ינואר, כדאי להזמין מוקדם ככל האפשר, כי המלונות המבוקשים מתמלאים.")],
            "נבנה לכם ירח דבש בתאילנד", "שלום, אשמח להצעה לירח דבש בתאילנד")

    # ---- phuket vs samui
    body = sec("ההבדלים בקצרה", "שני איים, שני חופים שונים של תאילנד.",
        f'''<table class="seasons">
      <thead><tr><th scope="col"></th><th scope="col">{L("phuket")}</th><th scope="col">{L("koh-samui")}</th></tr></thead>
      <tbody>
        <tr><th scope="row">איפה</th><td data-l="פוקט">ים אנדמן, בחוף המערבי</td><td data-l="קו סמוי">מפרץ תאילנד, בחוף המזרחי</td></tr>
        <tr><th scope="row">החודשים הנוחים</th><td data-l="פוקט">נובמבר עד אפריל</td><td data-l="קו סמוי">ינואר עד ספטמבר</td></tr>
        <tr><th scope="row">איך מגיעים</th><td data-l="פוקט">שדה תעופה בינלאומי, עם טיסות ישירות מתל אביב בעונה</td><td data-l="קו סמוי">טיסת פנים מבנגקוק, קצת יותר משעה</td></tr>
        <tr><th scope="row">האווירה</th><td data-l="פוקט">אי גדול ומגוון: מחיי לילה בפטונג ועד מפרצים שקטים</td><td data-l="קו סמוי">אי קטן ורגוע יותר, שקל להתמצא בו</td></tr>
        <tr><th scope="row">טיולים מסביב</th><td data-l="פוקט">{L("phi-phi")}, מפרץ פאנג נגה, {L("khao-lak")} ואיי סימילאן</td><td data-l="קו סמוי">{L("koh-phangan")}, קו טאו והפארק הימי אנג תונג</td></tr>
      </tbody>
    </table>''')
    body += sec("אז מה לבחור", "ברוב המקרים התאריך מכריע.",
        f'''<ul class="ruled">
      <li><h3>טסים בין נובמבר לאפריל</h3><p>{L("phuket")}. זו העונה היבשה בים אנדמן, ואפשר לצאת ממנה בשיט ל{L("phi-phi")} ול{L("krabi")}.</p></li>
      <li><h3>טסים בקיץ</h3><p>{L("koh-samui")}. בזמן שבפוקט עונת המונסון, במפרץ תאילנד נוח בדרך כלל.</p></li>
      <li><h3>רוצים מגוון ובילויים</h3><p>{L("phuket")}, עם מבחר גדול יותר של אזורים, מסעדות ואטרקציות.</p></li>
      <li><h3>רוצים שקט ואי קטן</h3><p>{L("koh-samui")}, ואפשר להוסיף כמה לילות ב{L("koh-phangan")}.</p></li>
    </ul>''', "bg-foam")
    article("phuket-or-koh-samui.html", "פוקט או קו סמוי? ההבדלים ומה לבחור | East &amp; West",
            "פוקט או קו סמוי: השוואה לפי עונה, דרך ההגעה, אווירה וטיולים מסביב, ואיך בוחרים ביניהם לפי התאריך שבו אתם טסים.",
            "פוקט או קו סמוי?", "שני האיים הפופולריים של תאילנד, וההבדל שמכריע ברוב המקרים: העונה.",
            "media/photos/phuket.jpg", "מפרץ וחוף בפוקט", "פוקט או קו סמוי", body,
            [("אפשר לשלב את פוקט וקו סמוי באותה חופשה?", "אפשר, בטיסת פנים בין שני האיים. בפועל, מכיוון שהעונות שלהם שונות, רוב המטיילים בוחרים אחד מהם ומשלבים אותו עם יעד סמוך."),
             ("איפה הים יפה יותר?", "בשני האיים יש חופים יפים. מה שקובע הוא העונה: בחודשים הנכונים הים רגוע וצלול בכל אחד מהם."),
             ("איזה אי מתאים יותר למשפחות?", "שניהם מתאימים. בחנוכה ובפסח בוחרים בדרך כלל בפוקט, ובחופש הגדול בקו סמוי.")],
            "נעזור לכם לבחור בין פוקט לקו סמוי", "שלום, אני מתלבט/ת בין פוקט לקו סמוי ואשמח להצעה")

    # ---- cost (no price figures: they change by date; the agency quotes per request)
    body = sec("ממה מורכב המחיר", "חמישה מרכיבים קובעים כמה תעלה החופשה.",
        '''<ul class="ruled">
      <li><h3>הטיסה</h3><p>המרכיב הגדול ביותר ברוב החופשות. טיסה ישירה נוחה יותר, וטיסה עם עצירת ביניים זולה יותר לעיתים. המחיר משתנה מאוד לפי התאריך וכמה זמן מראש מזמינים.</p></li>
      <li><h3>המלונות</h3><p>בתאילנד יש מבחר רחב בכל רמה, ממלונות פשוטים ונוחים ועד וילות עם בריכה פרטית. רמת המלון והאזור הם ההחלטה שמשפיעה הכי הרבה על התקציב.</p></li>
      <li><h3>העונה</h3><p>בשיא העונה, ובעיקר בדצמבר ובינואר ובחגי ישראל, המחירים גבוהים יותר. בחודשי המעבר אפשר למצוא מחירים נוחים יותר.</p></li>
      <li><h3>המעברים</h3><p>כל יעד נוסף מוסיף טיסת פנים, מעבורת או העברה. מסלול עם פחות תחנות זול יותר, וגם רגוע יותר.</p></li>
      <li><h3>טיולים ואטרקציות</h3><p>שיט לאיים, טיולי יום וכניסות לאתרים. אפשר לסגור מראש או להחליט במקום.</p></li>
      <li><h3>ההוצאות במקום</h3><p>אוכל, תחבורה מקומית וקניות. אלה תלויים בעיקר בסגנון החופשה שלכם.</p></li>
    </ul>''')
    body += sec("איפה אפשר לחסוך", "בלי לוותר על החופשה שרציתם.",
        f'''<ul class="ruled">
      <li><h3>גמישות בתאריכים</h3><p>הזזה של כמה ימים, או יציאה מחוץ לחגים, משנה לפעמים את מחיר הטיסה באופן משמעותי.</p></li>
      <li><h3>יעד שמתאים לעונה</h3><p>בקיץ, {L("koh-samui")} בעונה ואילו {L("phuket")} מחוצה לה. בחירה נכונה נותנת גם מזג אוויר טוב וגם תמורה טובה יותר.</p></li>
      <li><h3>פחות תחנות</h3><p>שני יעדים במקום ארבעה חוסכים טיסות פנים והעברות.</p></li>
      <li><h3>פריסת תשלומים</h3><p>על מלונות אפשר לשלם עד 9 תשלומים ללא ריבית, לפי ההצעה שתקבלו.</p></li>
    </ul>''', "bg-foam")
    body += '''<section class="section tight"><div class="wrap narrow prose"><p>מחירי הטיסות והמלונות משתנים מיום ליום, ולכן אנחנו לא מפרסמים כאן מחירון. שלחו לנו תאריכים, הרכב נוסעים ותקציב משוער, ונחזור עם הצעה מעודכנת לתאריך שלכם.</p></div></section>
'''
    article("thailand-cost.html", "כמה עולה חופשה בתאילנד? ממה מורכב המחיר | East &amp; West",
            "כמה עולה חופשה בתאילנד: מה משפיע על המחיר, איך העונה והמסלול משנים את התקציב, ואיפה אפשר לחסוך בלי לוותר.",
            "כמה עולה חופשה בתאילנד?", "ממה מורכב המחיר, מה משפיע עליו הכי הרבה, ואיפה אפשר לחסוך.",
            "media/photos/hua-hin.jpg", "חוף שקט עם מים צלולים בתאילנד", "כמה עולה חופשה בתאילנד", body,
            [("מה המרכיב היקר ביותר בחופשה בתאילנד?", "ברוב המקרים הטיסה מישראל. המלונות והאוכל בתאילנד נוחים יחסית ליעדים רבים אחרים, ולכן מחיר הטיסה משפיע מאוד על התקציב הכולל."),
             ("מתי הכי זול לטוס לתאילנד?", "מחוץ לחגים ולשיא העונה. המחירים משתנים לפי התאריך המדויק, ולכן כדאי לבדוק כמה אפשרויות."),
             ("אפשר לשלם בתשלומים?", "כן. על מלונות אפשר לשלם עד 9 תשלומים ללא ריבית, לפי ההצעה שתקבלו.")],
            "נשלח לכם הצעת מחיר לתאריכים שלכם", "שלום, אשמח להצעת מחיר לחופשה בתאילנד")

def run_articles():
    build_articles()

# ================================================================== December 16: attractions, ski, organized tours
def ld_script(x):
    return '<script type="application/ld+json" data-ew>' + json.dumps(x, ensure_ascii=False).replace("</", "<\\/") + "</script>"

def crumb_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}

def faq_ld(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in faq]}

def faq_html(faq):
    return "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faq)

def build_attractions(slug, name, is_th, gal):
    path = f"destinations/{slug}-attractions.html"
    R = "../"
    url = f"{BASE}/{path}"
    attrs, trips, tips, faq = C.ATTR[slug], C.TRIPS[slug], C.TIPS[slug], C.AFAQ[slug]
    parent = ("index.html", "יעדים בתאילנד", BASE + "/destinations/") if is_th else ("europe.html", "יעדים באירופה", BASE + "/destinations/europe.html")
    hero_img = gal[1]
    ld = [crumb_ld([("דף הבית", BASE + "/"), (parent[1], parent[2]), (name, f"{BASE}/destinations/{slug}.html"), (f"אטרקציות ב{name}", url)]),
          faq_ld(faq),
          {"@context": "https://schema.org", "@type": "ItemList", "name": f"אטרקציות ב{name}",
           "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {"@type": "TouristAttraction", "name": n, "description": t}} for i, (c, n, e, t) in enumerate(attrs)]}]
    m = {"title": f"אטרקציות ב{name}: מה לעשות, טיולי יום וטיפים | East &amp; West",
         "desc": f"מה לעשות ב{name}: {len(attrs)} מקומות שכדאי להכיר, טיולי יום מומלצים וטיפים מעשיים לפני הנסיעה.",
         "canonical": url, "ogimg": BASE + "/" + hero_img.replace("../", ""), "noindex": False, "ld": [ld_script(x) for x in ld]}
    quote = wa(f"שלום, אשמח להצעה לחופשה ב{name}")
    out = head(m, R, preload=hero_img) + chrome_top(R, "th" if is_th else "eu") + '<main id="main">\n'
    out += hero(hero_img, f"{name}, תמונה מהיעד", f"אטרקציות ב{name}", C.INTRO[slug],
                f'<a class="btn btn-gold" href="{quote}" target="_blank" rel="noopener">בקשו הצעה ל{name}</a><a class="btn btn-line" href="{slug}.html">מלונות ואזורי לינה</a>',
                crumbs=f'<a href="../">דף הבית</a> / <a href="{parent[0]}">{parent[1]}</a> / <a href="{slug}.html">{name}</a> / אטרקציות',
                size="is-mid", sentence=True, coords=C.COORDS[slug])
    g3 = [gal[0], gal[2], gal[3]]
    out += f"""<nav class="subnav" aria-label="בעמוד זה"><div class="wrap">
  <a href="#attractions">מה לעשות</a><a href="#trips">טיולי יום</a><a href="#tips">טיפים</a><a href="#faq">שאלות נפוצות</a>
  <a class="btn btn-gold" href="{quote}" target="_blank" rel="noopener">בקשו הצעה</a>
</div></nav>

<section class="section" id="attractions" aria-labelledby="at-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="at-title">מה לעשות ב{name}</h2><p>{len(attrs)} מקומות שכדאי להכיר. שעות פתיחה, מחירים ותנאי כניסה משתנים, ולכן כדאי לבדוק לפני הביקור.</p></div>
    <ul class="ruled">{"".join(f'<li><span class="kicker">{c}</span><h3>{n}</h3>{f"<span class=orig>{e}</span>" if e else ""}<p>{t}</p></li>' for c, n, e, t in attrs)}</ul>
  </div>
</section>

<section class="section tight" aria-label="{name} בתמונות" style="padding-top:0">
  <div class="wrap"><div class="gallery three">{"".join(f'<button class="g-item" type="button" aria-label="הגדלת תמונה {i + 1} מתוך 3"><img src="{g}" alt="{name}, תמונה מהיעד" loading="lazy" decoding="async"></button>' for i, g in enumerate(g3))}</div></div>
</section>

<section class="section bg-ink" id="trips" aria-labelledby="tr-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="tr-title">טיולי יום מ{name}</h2><p>מקומות קרובים שיוצאים אליהם בבוקר וחוזרים בערב. את ההסעות והסיורים אפשר לסגור מראש, כחלק מההצעה.</p></div>
    <ul class="ruled">{"".join(f"<li><h3>{n}</h3><p>{t}</p></li>" for n, t in trips)}</ul>
  </div>
</section>

<section class="section" id="tips" aria-labelledby="tp-title">
  <div class="wrap split">
    <h2 id="tp-title">טיפים לפני שיוצאים</h2>
    <ul class="ruled one">{"".join(f"<li><h3>{n}</h3><p>{t}</p></li>" for n, t in tips)}</ul>
  </div>
</section>

<section class="section bg-foam" id="faq" aria-labelledby="afaq-title">
  <div class="wrap split">
    <h2 id="afaq-title">שאלות נפוצות</h2>
    <div class="faq">{faq_html(faq)}</div>
  </div>
</section>
"""
    rel = RELATED[slug][:2]
    tiles = tile(f"{slug}.html", f"../media/photos/{slug}.jpg", f"לינה ב{name}", "אזורי הלינה, מלונות נבחרים ושאלות נפוצות על היעד.", "לעמוד היעד")
    tiles += "".join(tile(f"{c}-attractions.html", f"../media/photos/{c}.jpg", f"אטרקציות ב{ALL_NAME[c]}", C.INTRO[c], "לאטרקציות") for c in rel)
    out += f"""<section class="section" aria-labelledby="next-title">
  <div class="wrap">
    <div class="sec-head solo"><h2 id="next-title">ממשיכים מכאן</h2></div>
    <div class="mosaic trio">{tiles}</div>
  </div>
</section>
"""
    out += band(gal[3], f"נבנה לכם את הימים ב{name}", "ספרו לנו כמה ימים יש לכם ומה אתם אוהבים. נסדר מסלול יומי, עם הסעות וכרטיסים שסגורים מראש.",
                f'<a class="btn btn-gold" href="{quote}" target="_blank" rel="noopener">שלחו הודעה בוואטסאפ</a><a class="btn btn-line" href="../index.html#plan">השאירו פרטים</a>')
    out += "</main>\n" + chrome_bottom(R)
    write(path, fix(out).replace("<span class=orig>", '<span class="orig">'))

# ------------------------------------------------------------------ ski
SKI = [
 ("צרפת", [
  ("ואל טורנס", "Val Thorens", "אתר הסקי הגבוה באירופה, בגובה 2,300 מטר, וחלק משלושת העמקים: כ-600 קילומטר של מסלולים מחוברים. השלג כאן בטוח מתחילת העונה ועד סופה."),
  ("טין וואל ד'איזר", "Tignes, Val d'Isère", "שני אתרים מחוברים עם קרחון ועונה ארוכה במיוחד. מתאים לגולשים בינוניים ומנוסים שרוצים הרבה שטח."),
  ("לה פלאן ולז ארק", "Paradiski", "שני אתרים שמחוברים ברכבל דו-קומתי ענק. הרבה מסלולים כחולים ואדומים, ולינה שיוצאים ממנה ישר לשלג."),
  ("שאמוני", "Chamonix", "העיירה שלמרגלות המון בלאן. רכבל אגוי דו מידי עולה ל-3,842 מטר, והגלישה מחוץ למסלולים מושכת לכאן גולשים מנוסים."),
 ]),
 ("אוסטריה", [
  ("אישגל", "Ischgl", "אזור גדול שמחובר לסמנאון שבשווייץ, וידוע במסיבות אחר הצהריים ובקונצרטים על ההר."),
  ("סולדן", "Sölden", "שני קרחונים, עונה ארוכה ומסלולים שבהם נפתחת עונת גביע העולם. על הפסגה נמצאת תערוכת ג'יימס בונד, שצולם כאן."),
  ("מאיירהופן ועמק הצילר", "Mayrhofen", "עיירה תוססת עם מסלולים לכל הרמות. קרחון הינטרטוקס שבהמשך העמק פתוח לגלישה כל השנה."),
  ("סנט אנטון", "St. Anton", "חלק מאזור ארלברג, הגדול באוסטריה. מסלולים תובעניים וחיי לילה מהמפורסמים באלפים."),
  ("קיצביל", "Kitzbühel", "עיירה מימי הביניים והבית של מרוץ ההאננקאם המפורסם. אווירה אלגנטית, מלונות יוקרה וקניות."),
 ]),
 ("איטליה", [
  ("ליביניו", "Livigno", "עמק גבוה עם שלג בטוח, מדרונות רחבים ופארקי סנובורד. אזור פטור ממכס, ולכן הקניות והאוכל זולים יחסית."),
  ("ואל גרדנה והדולומיטים", "Val Gardena", "חלק מדולומיטי סופרסקי, עם כ-1,200 קילומטר של מסלולים בסקי פס אחד. מכאן יוצאים למסלול הסלה רונדה, שמקיף רכס שלם ביום אחד."),
  ("צ'רביניה", "Cervinia", "הצד האיטלקי של המטרהורן, מחובר לצרמט השווייצרית. גבוה, שטוף שמש ונוח לגולשים בינוניים."),
 ]),
 ("שווייץ", [
  ("צרמט", "Zermatt", "כפר בלי מכוניות למרגלות המטרהורן, עם גלישה עד 3,883 מטר וקרחון שפתוח גם בקיץ. מהיעדים היוקרתיים באלפים."),
  ("ורבייה", "Verbier", "מרכז ארבעת העמקים, האזור הגדול בשווייץ. ידוע בגלישה חופשית ובקהל צעיר ותוסס."),
 ]),
 ("מחוץ לאלפים", [
  ("גרנדוואלירה, אנדורה", "Grandvalira", "אזור הסקי הגדול בפירנאים. מדרונות נוחים למתחילים, בתי ספר טובים לסקי וקניות פטורות ממכס."),
  ("בנסקו, בולגריה", "Bansko", "עיירה למרגלות הרי פירין, עם רכבל שיוצא מהעיירה עצמה. טיסה קצרה ועלויות נמוכות יחסית לאלפים."),
  ("גודאורי, גאורגיה", "Gudauri", "אתר בקווקז הגדול, כשעתיים מטביליסי. מדרונות פתוחים מעל קו העצים ומחירים נוחים."),
 ]),
]
SKI_FAQ = [
 ("אף פעם לא גלשתי. זה מתאים לי?", "כן. בכל אתר יש בית ספר לסקי ואזור למתחילים. אחרי שלושה או ארבעה ימי שיעורים רוב האנשים כבר יורדים מסלולים כחולים בעצמם."),
 ("כמה ימים צריך לחופשת סקי?", "חמישה עד שבעה ימים. בפחות מזה קשה להתקדם, ויום ההגעה ויום העזיבה הולכים בדרך כלל על נסיעות."),
 ("מה זה מלון סקי-אין סקי-אאוט?", "מלון שיוצאים ממנו ישר למסלול וחוזרים אליו בגלישה, בלי הסעה ובלי לסחוב ציוד. זה נוח במיוחד עם ילדים."),
 ("מתי כדאי להזמין?", "לחנוכה, לשבועות השיא של פברואר ולפסח כדאי להזמין מוקדם ככל האפשר. המלונות שליד המסלולים מתמלאים ראשונים."),
 ("מאיזה גיל ילדים יכולים ללמוד?", "ברוב בתי הספר לסקי מקבלים ילדים מגיל שלוש או ארבע לגני שלג, ושיעורים של ממש מתחילים בדרך כלל סביב גיל חמש."),
 ("צריך ביטוח מיוחד?", "כן. ביטוח נסיעות רגיל לא מכסה בדרך כלל ספורט חורף, ולכן מוסיפים לו הרחבה מתאימה."),
]

def build_ski():
    url = BASE + "/ski.html"
    ld = [crumb_ld([("דף הבית", BASE + "/"), ("טיולים וחבילות", BASE + "/services.html"), ("חופשות סקי", url)]), faq_ld(SKI_FAQ)]
    m = {"title": "חופשות סקי באלפים ובאירופה: אתרים, עונה ומה כלול | East &amp; West",
         "desc": "חופשת סקי בהתאמה אישית: איזה אתר מתאים לרמה שלכם, אתרי הסקי המובילים בצרפת, באוסטריה, באיטליה ובשווייץ, מתי לנסוע ומה כוללת החבילה.",
         "canonical": url, "ogimg": BASE + "/media/photos/ski-alps.jpg", "noindex": False, "ld": [ld_script(x) for x in ld]}
    img = "media/photos/ski-alps.jpg"
    quote = wa("שלום, אשמח להצעה לחופשת סקי")
    out = head(m, "", preload=img) + chrome_top("", "services") + '<main id="main">\n'
    out += hero(img, "גולשים על מדרון מושלג באלפים", "חופשות סקי",
                "מלון ליד המסלולים, סקי פס, ציוד ושיעורים: חופשת סקי שסגורה מראש, באתר שמתאים לרמה שלכם.",
                f'<a class="btn btn-gold" href="{quote}" target="_blank" rel="noopener">בקשו הצעה לסקי</a><a class="btn btn-line" href="#which">איזה אתר מתאים לי</a>',
                crumbs='<a href="./">דף הבית</a> / <a href="services.html">טיולים וחבילות</a> / חופשות סקי', name=True)
    out += f"""<nav class="subnav" aria-label="בעמוד זה"><div class="wrap">
  <a href="#which">איזה אתר מתאים</a><a href="#resorts">אתרי הסקי</a><a href="#included">מה כלול</a><a href="#when">מתי לנסוע</a><a href="#faq">שאלות נפוצות</a>
  <a class="btn btn-gold" href="{quote}" target="_blank" rel="noopener">בקשו הצעה</a>
</div></nav>

<section class="section tight on-light" aria-label="חופשת סקי בקצרה">
  <div class="wrap">
    <dl class="dfacts">
      <div><dt>העונה</dt><dd>דצמבר עד אפריל</dd></div>
      <div><dt>כמה ימים</dt><dd>5 עד 7 ימי גלישה</dd></div>
      <div><dt>הטיסה</dt><dd>3 וחצי עד 5 שעות לאירופה</dd></div>
      <div><dt>למי זה מתאים</dt><dd>מתחילים, משפחות וגולשים מנוסים</dd></div>
    </dl>
  </div>
</section>

<section class="section" id="which" aria-labelledby="which-title" style="padding-top:0">
  <div class="wrap">
    <div class="sec-head"><h2 id="which-title">איזה אתר מתאים לכם</h2><p>האתר הנכון תלוי ברמת הגלישה, בהרכב הנוסעים ובמה שאתם רוצים לעשות אחרי שהמעליות נסגרות.</p></div>
    <ul class="ruled">
      <li><h3>פעם ראשונה על השלג</h3><p>אתרים עם מדרונות רחבים ומתונים ובתי ספר טובים לסקי, כמו ליביניו, אנדורה ובנסקו. אין סיבה לשלם על מאות קילומטרים של מסלולים שלא תגיעו אליהם.</p></li>
      <li><h3>משפחות עם ילדים</h3><p>אתרים עם גני שלג ושיעורים לילדים, ומלון שיוצאים ממנו ישר למסלול. ואל גרדנה, לה פלאן ומאיירהופן מתאימים במיוחד.</p></li>
      <li><h3>גולשים מנוסים</h3><p>אזורים ענקיים ומחוברים עם מסלולים אדומים ושחורים: שלושת העמקים, סנט אנטון, ורבייה וצרמט.</p></li>
      <li><h3>סקי וחיי לילה</h3><p>אישגל, סנט אנטון וסולדן ידועים בברים שנפתחים כבר על המדרון, אחר הצהריים.</p></li>
      <li><h3>שלג בטוח</h3><p>אתרים גבוהים ואתרי קרחון, כמו ואל טורנס, טין, סולדן וצרמט, שומרים על שלג גם בתחילת העונה ובסופה.</p></li>
      <li><h3>תקציב נוח</h3><p>בנסקו בבולגריה, גודאורי בגאורגיה ואנדורה זולים בדרך כלל מהאלפים, גם בסקי פס וגם באוכל.</p></li>
    </ul>
  </div>
</section>

<section class="section bg-foam" id="resorts" aria-labelledby="res-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="res-title">אתרי הסקי המובילים</h2><p>שבעה-עשר אתרים בשבע מדינות. לכל אחד אופי אחר, ולכן בוחרים אתר לפני שבוחרים מלון.</p></div>
    {"".join(f'<h3 class="country">{c}</h3><ul class="ruled">' + "".join(f'<li><h3>{n}</h3><span class="orig">{e}</span><p>{t}</p></li>' for n, e, t in rs) + "</ul>" for c, rs in SKI)}
  </div>
</section>

<section class="section bg-ink" id="included" aria-labelledby="inc-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="inc-title">מה כוללת חבילת סקי</h2><p>כל חבילה נבנית לפי ההרכב והרמה שלכם. אלה המרכיבים שסוגרים מראש.</p></div>
    <ul class="ruled">
      <li><h3>טיסות והעברות</h3><p>טיסה לשדה התעופה הקרוב לאתר, והעברה עד פתח המלון. הציוד שלכם נוסע איתכם.</p></li>
      <li><h3>מלון ליד המסלולים</h3><p>מלונות שיוצאים מהם ישר לשלג, רבים מהם עם ספא וארוחות ערב במקום.</p></li>
      <li><h3>סקי פס</h3><p>כרטיס למעליות לכל ימי הגלישה, לאזור שמתאים לרמה שלכם.</p></li>
      <li><h3>ציוד</h3><p>השכרת מגלשיים או סנובורד, נעליים וקסדה, שמחכים לכם ביום ההגעה.</p></li>
      <li><h3>שיעורים</h3><p>שיעורים קבוצתיים או פרטיים, למתחילים ולמי שרוצה להשתפר, וגני שלג לילדים.</p></li>
      <li><h3>ביטוח ספורט חורף</h3><p>הרחבה לביטוח הנסיעות שמכסה גלישה. בלעדיה לא עולים על ההר.</p></li>
    </ul>
  </div>
</section>

<section class="section" id="when" aria-labelledby="when-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="when-title">מתי לנסוע</h2><p>העונה נמשכת מדצמבר עד אפריל. לכל חודש יתרונות משלו.</p></div>
    <table class="seasons">
      <thead><tr><th scope="col">חודש</th><th scope="col">איך זה נראה</th><th scope="col">למי זה מתאים</th></tr></thead>
      <tbody>
        <tr><th scope="row">דצמבר</th><td data-l="איך זה נראה">פתיחת העונה, שווקי חג ואווירה חגיגית. באתרים נמוכים השלג עדיין לא תמיד מלא.</td><td data-l="למי זה מתאים">חופשת חנוכה, באתר גבוה</td></tr>
        <tr><th scope="row">ינואר</th><td data-l="איך זה נראה">קר, שלג טוב ומדרונות שקטים יחסית אחרי החגים.</td><td data-l="למי זה מתאים">מי שרוצה לגלוש הרבה ולשלם פחות</td></tr>
        <tr><th scope="row">פברואר</th><td data-l="איך זה נראה">שיא העונה. השלג במיטבו, אבל בתי הספר באירופה בחופשה והאתרים מלאים.</td><td data-l="למי זה מתאים">מי שמזמין מוקדם</td></tr>
        <tr><th scope="row">מרץ</th><td data-l="איך זה נראה">ימים ארוכים, שמש ושלג רך אחר הצהריים. נעים במיוחד למתחילים ולמשפחות.</td><td data-l="למי זה מתאים">משפחות ופעם ראשונה</td></tr>
        <tr><th scope="row">אפריל</th><td data-l="איך זה נראה">סוף העונה. גולשים באתרים הגבוהים ובקרחונים, לעיתים קרובות בחולצה קצרה.</td><td data-l="למי זה מתאים">חופשת פסח, באתר גבוה</td></tr>
      </tbody>
    </table>
  </div>
</section>

<section class="section bg-foam" aria-labelledby="more-ski-title">
  <div class="wrap split center">
    <div class="prose">
      <h2 id="more-ski-title">לא רק גלישה</h2>
      <p>גם מי שלא גולש נהנה מחופשה בהרים: ספא ובריכה חמה מול הנוף, מזחלות, הליכה בנעלי שלג ומסעדות על ההר שעולים אליהן ברכבל.</p>
      <p>כשבוחרים מלון, אנחנו בודקים מה יש בו לכל מי שנוסע, ולא רק כמה הוא קרוב למעלית.</p>
    </div>
    <div class="split-pic"><img src="media/photos/ski-alps.jpg" alt="מדרון סקי באלפים" loading="lazy" decoding="async"></div>
  </div>
</section>

<section class="section" id="faq" aria-labelledby="sfaq-title">
  <div class="wrap split">
    <h2 id="sfaq-title">שאלות נפוצות על חופשת סקי</h2>
    <div class="faq">{faq_html(SKI_FAQ)}</div>
  </div>
</section>
"""
    out += band(img, "נבנה לכם חופשת סקי", "ספרו לנו מי נוסע, מה רמת הגלישה ומתי אתם רוצים לטוס. נחזור עם אתר ומלון שמתאימים לכם.",
                f'<a class="btn btn-gold" href="{quote}" target="_blank" rel="noopener">שלחו הודעה בוואטסאפ</a><a class="btn btn-line" href="index.html#plan">השאירו פרטים</a>')
    out += "</main>\n" + chrome_bottom("")
    write("ski.html", fix(out))

# ------------------------------------------------------------------ organized tours
TOUR_FAQ = [
 ("מה ההבדל בין טיול מאורגן לחבילת נופש?", "חבילת נופש היא בדרך כלל טיסה ומלון ביעד אחד. טיול מאורגן הוא מסלול עם כמה תחנות, שבו גם ההעברות, הסיורים והאטרקציות סגורים מראש."),
 ("אפשר טיול מאורגן רק לזוג או למשפחה אחת?", "כן. טיול מאורגן לא חייב להיות בקבוצה גדולה: בונים אותו גם לזוג או למשפחה אחת, בתאריכים ובקצב שלכם."),
 ("לאילו יעדים אתם מארגנים טיולים?", "לתאילנד, לווייטנאם, ליפן, לערי אירופה ולחופשות קצרות ביעדים קרובים. אם יש לכם יעד אחר בראש, ספרו לנו ונבדוק."),
 ("כמה זמן מראש צריך לפנות?", "ככל שמקדימים יש יותר בחירה בטיסות ובמלונות. לחגים ולעונות השיא כדאי לפנות כמה חודשים מראש."),
 ("אפשר לשנות את המסלול?", "כן. עד הסגירה אפשר להוסיף יום חופשי, להחליף מלון או להאריך תחנה. ההצעה מתעדכנת בהתאם."),
]

def build_tours():
    url = BASE + "/organized-tours.html"
    ld = [crumb_ld([("דף הבית", BASE + "/"), ("טיולים וחבילות", BASE + "/services.html"), ("טיולים מאורגנים", url)]), faq_ld(TOUR_FAQ)]
    m = {"title": "טיולים מאורגנים ליחידים, למשפחות ולקבוצות | East &amp; West",
         "desc": "טיול מאורגן בהתאמה אישית לתאילנד, לווייטנאם, ליפן ולאירופה: מסלול שנבנה סביבכם, עם טיסות, מלונות, העברות וסיורים שסגורים מראש.",
         "canonical": url, "ogimg": BASE + "/media/photos/bangkok.jpg", "noindex": False, "ld": [ld_script(x) for x in ld]}
    img = "media/photos/bangkok.jpg"
    quote = wa("שלום, אשמח להצעה לטיול מאורגן")
    D = lambda sl: f'<a href="destinations/{sl}.html">{ALL_NAME[sl]}</a>'
    out = head(m, "", preload=img) + chrome_top("", "services") + '<main id="main">\n'
    out += hero(img, "מקדש בבנגקוק", "טיולים מאורגנים",
                "ליחידים, לזוגות, למשפחות ולקבוצות: מסלול שנבנה סביבכם, עם טיסות, מלונות, העברות וסיורים שסגורים מראש.",
                f'<a class="btn btn-gold" href="{quote}" target="_blank" rel="noopener">בקשו הצעה לטיול</a><a class="btn btn-line" href="#routes">מסלולים לדוגמה</a>',
                crumbs='<a href="./">דף הבית</a> / <a href="services.html">טיולים וחבילות</a> / טיולים מאורגנים', name=True)
    out += f"""<nav class="subnav" aria-label="בעמוד זה"><div class="wrap">
  <a href="#ways">איך מטיילים</a><a href="#routes">מסלולים לדוגמה</a><a href="#included">מה כלול</a><a href="#how">איך זה עובד</a><a href="#faq">שאלות נפוצות</a>
  <a class="btn btn-gold" href="{quote}" target="_blank" rel="noopener">בקשו הצעה</a>
</div></nav>

<section class="section tight on-light" aria-label="טיולים מאורגנים בקצרה">
  <div class="wrap">
    <dl class="dfacts">
      <div><dt>למי</dt><dd>יחידים, משפחות וקבוצות</dd></div>
      <div><dt>לאן</dt><dd>אסיה, אירופה וכל יעד בעולם</dd></div>
      <div><dt>מה כלול</dt><dd>טיסות, מלונות, העברות וסיורים</dd></div>
      <div><dt>ליווי</dt><dd>איש קשר אחד, מסביב לשעון</dd></div>
    </dl>
  </div>
</section>

<section class="section" id="ways" aria-labelledby="ways-title" style="padding-top:0">
  <div class="wrap split center">
    <div>
      <h2 id="ways-title">שתי דרכים לטייל מאורגן</h2>
      <ul class="ruled one" style="margin-top:32px">
        <li><h3>טיול פרטי מאורגן</h3><p>המסלול, התאריכים והקצב הם שלכם בלבד. אנחנו סוגרים מראש את הטיסות, המלונות, ההעברות והסיורים, ואתם מגיעים לכל תחנה כשהכול כבר מחכה.</p></li>
        <li><h3>טיול לקבוצה</h3><p>משפחה מורחבת, חברים, ועד עובדים או קבוצה מאורגנת. בונים מסלול אחד לכולם, עם חדרים, הסעות ופעילויות שמתאימים לגודל הקבוצה.</p></li>
      </ul>
    </div>
    <div class="split-pic"><img src="media/photos/chiang-mai.jpg" alt="מקדש מוזהב בצ'יאנג מאי" loading="lazy" decoding="async"></div>
  </div>
</section>

<section class="section bg-foam" id="routes" aria-labelledby="routes-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="routes-title">מסלולים לדוגמה</h2><p>נקודות פתיחה, לא מסלולים סגורים. כל טיול נבנה מחדש לפי מי שנוסע, מתי וכמה זמן.</p></div>
    <ul class="ruled">
      <li><span class="kicker">12 עד 14 ימים</span><h3>תאילנד הקלאסית</h3><p>{D("bangkok")}, {D("chiang-mai")} והאיים: מקדשים ושווקים, פילים והרים, ולסיום שבוע על החוף ב{D("phuket")} או ב{D("koh-samui")}.</p></li>
      <li><span class="kicker">10 ימים</span><h3>תאילנד למשפחות</h3><p>{D("bangkok")} לשניים או שלושה לילות, ואחריה יעד חוף אחד לפי העונה, עם מלון משפחתי ומעט מעברים. עוד על כך ב<a href="thailand-with-kids.html">מדריך לתאילנד עם ילדים</a>.</p></li>
      <li><span class="kicker">12 עד 14 ימים</span><h3>וייטנאם מצפון לדרום</h3><p>האנוי, שיט במפרץ הא לונג, העיר העתיקה הוי אן והו צ'י מין, עם טיסות פנים בין התחנות.</p></li>
      <li><span class="kicker">10 עד 12 ימים</span><h3>יפן הקלאסית</h3><p>טוקיו, קיוטו ואוסקה ברכבות המהירות, עם יום באזור הר פוג'י ויום בנארה.</p></li>
      <li><span class="kicker">7 עד 10 ימים</span><h3>בירות אירופה</h3><p>שתיים או שלוש ערים ברכבת או בטיסה קצרה: {D("paris")} ו{D("london")}, {D("rome")} ו{D("barcelona")}, או {D("prague")} עם שכנותיה.</p></li>
      <li><span class="kicker">3 עד 5 ימים</span><h3>חופשות קצרות</h3><p>אתונה, סלוניקי, בודפשט, בוקרשט, באקו ובטומי: טיסה קצרה, מלון במרכז וסיורים שסגורים מראש.</p></li>
    </ul>
  </div>
</section>

<section class="section bg-ink" id="included" aria-labelledby="tinc-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="tinc-title">מה כלול בטיול מאורגן</h2><p>הכול נסגר מראש ומרוכז בהצעה אחת, כך שיודעים מה מקבלים לפני שיוצאים.</p></div>
    <ul class="ruled">
      <li><h3>טיסות</h3><p>טיסות בינלאומיות וטיסות פנים, בשעות שמתאימות למסלול ולא להפך.</p></li>
      <li><h3>מלונות</h3><p>מלון בכל תחנה, שנבחר לפי המיקום, ההרכב והתקציב שלכם.</p></li>
      <li><h3>העברות</h3><p>משדה התעופה למלון, ממלון למלון, ומעבורות כשצריך. אף מעבר לא נשאר פתוח.</p></li>
      <li><h3>סיורים ואטרקציות</h3><p>מסלול יומי עם הסיורים והכרטיסים שבחרתם, מתואמים זה עם זה.</p></li>
      <li><h3>איש קשר אחד</h3><p>מהשיחה הראשונה ועד החזרה הביתה, זמין לכל שאלה או שינוי בדרך.</p></li>
      <li><h3>גמישות</h3><p>רוצים יום חופשי, מלון אחר או עוד לילה? המסלול שלכם, ואפשר לשנות אותו עד הסגירה.</p></li>
    </ul>
  </div>
</section>

<section class="section" id="how" aria-labelledby="thow-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="thow-title">איך זה עובד</h2><p>שלושה צעדים, בלי להתחייב לשום דבר בהתחלה.</p></div>
    {STEPS}
  </div>
</section>

<section class="section bg-foam" id="faq" aria-labelledby="tfaq-title">
  <div class="wrap split">
    <h2 id="tfaq-title">שאלות נפוצות על טיולים מאורגנים</h2>
    <div class="faq">{faq_html(TOUR_FAQ)}</div>
  </div>
</section>
"""
    out += band("media/photos/andaman-longtail-kayaks.jpg", "נבנה לכם טיול מאורגן", "ספרו לנו לאן, מתי ומי נוסע. נחזור עם מסלול והצעה שמתאימים לכם.",
                f'<a class="btn btn-gold" href="{quote}" target="_blank" rel="noopener">שלחו הודעה בוואטסאפ</a><a class="btn btn-line" href="index.html#plan">השאירו פרטים</a>')
    out += "</main>\n" + chrome_bottom("")
    write("organized-tours.html", fix(out))
