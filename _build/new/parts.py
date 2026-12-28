"""The new parts of the home page, written once and used by home.py and by the new pages."""
import json, html, urllib.parse, pathlib
from data import ROOT, REGIONS, cities, city
PHONE = '972555635730'
def wa(t=''): return f'https://wa.me/{PHONE}' + ('?text=' + urllib.parse.quote(t) if t else '')
def esc(s): return html.escape(s, quote=True)
WAI = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 2a9.9 9.9 0 0 0-8.5 15L2 22l5.2-1.4A10 10 0 1 0 12 2Zm0 18.200a8.200 8.200 0 0 1-4.200-1.150l-.3-.18-3.080.8.820-3-.2-.310A8.200 8.200 0 1 1 12 20.200Zm4.700-6.100c-.260-.130-1.520-.750-1.750-.830-.240-.090-.410-.130-.580.130s-.660.830-.810 1c-.150.170-.3.190-.560.060a6.700 6.700 0 0 1-3.350-2.930c-.250-.430.250-.4.720-1.340.080-.170.040-.310-.020-.440s-.580-1.400-.790-1.910c-.210-.5-.420-.430-.580-.440h-.500a.950.950 0 0 0-.690.320 2.900 2.900 0 0 0-.9 2.150 5 5 0 0 0 1.050 2.660 11.500 11.500 0 0 0 4.420 3.900c1.640.710 2.280.770 3.100.650.500-.070 1.520-.620 1.730-1.220s.210-1.110.150-1.220-.230-.180-.490-.310Z"/></svg>'
PLUS = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/></svg>'
M12 = ['ינו', 'פבר', 'מרץ', 'אפר', 'מאי', 'יונ', 'יול', 'אוג', 'ספט', 'אוק', 'נוב', 'דצמ']
def cta(text, msg, tag, cls='gb', skip=''):
    return f'<a class="{cls}" href="{esc(wa(msg))}" data-wa="{esc(msg)}" data-tag="{esc(tag)}"' + (f' data-skip="{skip}"' if skip else '') + f' target="_blank" rel="noopener">{WAI}<span>{text}</span></a>'
def months(on): return '<div class="mb" aria-hidden="true">' + ''.join(f'<i class="{"y" if i + 1 in on else ""}">{m}</i>' for i, m in enumerate(M12)) + '</div>'
def plus(c, a): return f'<button class="plus" type="button" data-c="{esc(c)}" data-a="{esc(a)}" aria-pressed="false" aria-label="להוסיף לרשימה שלי: {esc(a)}">{PLUS}</button>'

# ---------- first screen ----------
WHERE = ['בנגקוק', 'צ׳יאנג מאי', 'פוקט', 'קרבי', 'פי פי', 'קאו לאק', 'קו סמוי', 'קו פאנגאן', 'הואה הין', 'פאטאיה']
HERO = f'''<div class="o o-hero">
<div class="hx"><h1>חופשה בתאילנד, מנתב״ג ועד הסירה לאי</h1><p>טיסות, מלונות, העברות פרטיות, טיסות פנים<span class="lg">, אטרקציות</span> ושירות VIP.<span class="lg"> איש קשר אחד בעברית מסדר לכם הכול.</span></p></div>
<form class="qq" aria-label="בקשת הצעה מהירה"><label><span>לאן</span><select name="where"><option value="">כל תאילנד, עוד לא בחרנו</option>{''.join(f'<option>{w}</option>' for w in WHERE)}<option>כמה יעדים ביחד</option></select></label><label><span>מתי</span><select name="when"><option value="">עוד לא החלטנו</option><option>פסח, אפריל 2027</option><option>החופש הגדול 2027</option><option>חגי תשרי, אוקטובר 2027</option><optgroup label="לפי חודש"></optgroup></select></label><label><span>מי נוסע</span><select name="who"><option value="">בחרו</option><option>זוג</option><option>משפחה עם ילדים</option><option>חברים</option><option>קבוצה</option><option>אני לבד</option></select></label><a class="gb" href="{esc(wa('היי, נשמח להצעה לחופשה בתאילנד.'))}" target="_blank" rel="noopener">{WAI}<span>לקבל הצעה</span></a></form>
<ul class="qn"><li>הצעה כתובה תוך 24 שעות</li><li>בלי להתחייב</li><li>עד 6 תשלומים ללא ריבית</li><li>מעדיפים לדבר? <a href="tel:+{PHONE}" dir="ltr">055-563-5730</a></li><li class="go-on" aria-hidden="true"><i></i>גללו, והערב יורד</li></ul></div>'''
CALM = '<button class="calm" type="button" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M7 5h4v14H7zM13 5h4v14h-4z"/></svg><span>לעצור תנועה</span></button>'

# ---------- three highlights for each of the ten places in the film: (name in the guide, words on screen, short line) ----------
HITS = {
 'chiang-mai': [('ואט דוי סוטפ', 'ואט דוי סוטפ', 'מקדש זהב על ההר, והעיר פרושה למטה'), ('פארק הפילים Elephant Nature Park', 'פארק הפילים', 'מלווים פילים שניצלו, בלי רכיבה'), ('שוק יום ראשון', 'שוק יום ראשון', 'רחוב שלם של אומנים ואוכל')],
 'bangkok': [('הארמון המלכותי ומקדש בודהה האזמרגד', 'הארמון המלכותי', 'ובתוכו מקדש בודהה האזמרגד'), ('צ׳יינה טאון ורחוב יאוואראט', 'צ׳יינה טאון בערב', 'דוכני אוכל מתחת לשלטי ניאון'), ('שיט בנהר צ׳או פראיה ובתעלות', 'שיט בתעלות', 'בתי עץ על המים, בסירה פרטית')],
 'pattaya': [('מקדש האמת', 'מקדש האמת', 'מבנה עץ ענק שמגולף כולו ביד'), ('קו לארן', 'קו לארן', 'אי של חופים, הפלגה קצרה מהעיר'), ('פארק המים רמאיאנה', 'פארקי המים', 'יום שלם של מגלשות לילדים')],
 'hua-hin': [('מערת פראיה נאקון', 'מערת פראיה נאקון', 'ביתן מלכותי בתוך מערה מוארת'), ('שוק סיקדה ושוק תמרינד', 'שוק סיקדה', 'אומנים והופעות, שישי עד ראשון'), ('יקב מונסון ואלי', 'יקב מונסון ואלי', 'טעימות יין וארוחה מול הכרמים')],
 'koh-phangan': [('חוף הבקבוק', 'חוף הבקבוק', 'מפרץ לבן שמגיעים אליו בסירה'), ('קו מא וחוף מאה האד', 'קו מא', 'שנורקלינג ישר מהחוף'), ('מסיבת הירח המלא', 'מסיבת הירח המלא', 'פעם בחודש, עד הבוקר')],
 'koh-samui': [('הפארק הימי אנג תונג', 'אנג תונג', 'שיט בין עשרות איים, וקיאקים'), ('הבודהה הגדול', 'הבודהה הגדול', 'פסל זהב מול הים'), ('כפר הדייגים בבופוט', 'ערב בבופוט', 'כפר דייגים עם מסעדות על החוף')],
 'khao-lak': [('איי סימילאן', 'איי סימילאן', 'שנורקלינג במים שקופים, בעונה'), ('אגם צ׳או לאן בקאו סוק', 'אגם צ׳או לאן', 'צוקים בתוך אגם ובקתות צפות'), ('העיר העתיקה טקואה פה', 'טקואה פה', 'רחוב ישן, ובימי ראשון שוק')],
 'phuket': [('מפרץ פאנג נגה', 'מפרץ פאנג נגה', 'שיט בין צוקים ומערות ים'), ('העיר העתיקה של פוקט', 'העיר העתיקה', 'בתים צבעוניים, קפה ושוק ערב'), ('מקלט הפילים של פוקט', 'מקלט הפילים', 'פוגשים פילים, בלי רכיבה')],
 'krabi': [('חוף ריילי', 'חוף ריילי', 'מגיעים רק בסירה, מתחת לצוקים'), ('איי הונג', 'איי הונג', 'לגונה סגורה וחוף לבן'), ('הבריכה הירוקה', 'הבריכה הירוקה', 'טבילה במים טורקיז בתוך יער')],
 'phi-phi': [('מאיה ביי', 'מאיה ביי', 'סגור באוגוסט ובספטמבר'), ('לגונת פילה', 'לגונת פילה', 'מים טורקיז בין שני צוקים'), ('נקודות התצפית', 'התצפית', 'שני המפרצים במבט אחד')],
}
def hits(slug):
    c = city(slug); names = {a['he'] for a in c['attractions']}; out = ''
    for key, name, line in HITS[slug]:
        assert key in names, (slug, key, names)
        out += f'<li><b>{name}</b><span>{line}</span>{plus(c["he"], key)}</li>'
    return f'<ul class="hits" aria-label="מה לא מפספסים ב{esc(c["he"])}">{out}</ul>'

# ---------- everything in one booking ----------
I = lambda p: f'<svg viewBox="0 0 24 24" aria-hidden="true">{p}</svg>'
SERVICES = [
 ('טיסות מישראל', 'בוחרים לפי שעות, עצירות וכבודה, והכול כתוב בהצעה.', I('<path d="M3 13.500l18-7.500-4.500 12-4-3.500-3 3v-4.500L17 9.500"/>')),
 ('מחלקת עסקים', 'ישנים בדרך ונוחתים ערניים. אפשר גם מחלקה ראשונה.', I('<path d="M6 4l2.500 9.500H16M8.500 13.500L7.500 17H18M9 20.500h8"/><path d="M12.500 9.500h4.500"/>')),
 ('טיסות פנים', 'לפוקט, לקו סמוי, לקרבי ולצ׳יאנג מאי, בתיאום עם הנחיתה שלכם.', I('<circle cx="5" cy="18" r="2"/><circle cx="19" cy="7" r="2"/><path d="M6.500 16.500C9 9 13 7 17 7" stroke-dasharray="2.500 2.500"/>')),
 ('העברות פרטיות', 'נהג עם השם שלכם בשדה, ורכב רק שלכם עד המלון ובין היעדים.', I('<path d="M4 16v-3.500L6 7.500h12l2 5V16M3 16h18v2.500h-3M6 18.500H3V16M8 18.500h8"/><circle cx="7.500" cy="16" r="1"/><circle cx="16.500" cy="16" r="1"/><path d="M4.500 12.500h15"/>')),
 ('מלונות ווילות', 'כמה אפשרויות בכל יעד, והסבר קצר על ההבדל ביניהן.', I('<path d="M3 19V6M3 15.500h18V19M21 15.500v-2.500a3 3 0 0 0-3-3h-8v5.500"/><circle cx="6.500" cy="11.500" r="1.800"/>')),
 ('מעבורות וסירות', 'כרטיס לאי, סירה מהירה או סירה פרטית, עם המזח והשעה.', I('<path d="M3 14.500h18l-2.500 4.500h-13zM6 14.500v-4h9l3 4M9 10.500V7h4v3.500"/>')),
 ('אטרקציות וימי טיול', 'שיט לאיים, יום עם פילים, סדנת בישול. הכול מוזמן מראש.', I('<path d="M4 8h16v3a2 2 0 0 0 0 4v3H4v-3a2 2 0 0 0 0-4zM14 8v10" /><path d="M8 13h2"/>')),
 ('ליווי 24/7 בחופשה', 'משהו השתנה בלילה? כותבים בעברית למי שמכיר את ההזמנה.', I('<path d="M5 13v-1.500a7 7 0 0 1 14 0V13"/><rect x="3.500" y="12.500" width="4" height="6" rx="1.500"/><rect x="16.500" y="12.500" width="4" height="6" rx="1.500"/><path d="M18.500 18.500c0 2-2 2.500-5 2.500"/>')),
]
DRIVER = '''<svg viewBox="0 0 560 600" aria-hidden="true" preserveAspectRatio="xMidYMin slice"><defs><linearGradient id="su" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#24414f"/><stop offset=".5" stop-color="#10222c"/><stop offset="1" stop-color="#081217"/></linearGradient><linearGradient id="gd1" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#FFF0C4"/><stop offset=".5" stop-color="#E3A444"/><stop offset="1" stop-color="#8f560f"/></linearGradient><linearGradient id="rim" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#ffb95a"/><stop offset=".3" stop-color="#ffb95a00"/><stop offset=".72" stop-color="#ff8f3f00"/><stop offset="1" stop-color="#ff8f3f"/></linearGradient></defs>
<path d="M-60 640C-50 330 6 150 128 86L212 20h136l84 66c122 64 178 244 188 554z" fill="url(#su)"/><path d="M-60 640C-50 330 6 150 128 86L212 20M348 20l84 66c122 64 178 244 188 554" fill="none" stroke="url(#rim)" stroke-width="4"/>
<path d="M208 0h144l-8 70-64 190-64-190z" fill="#F8F2E4"/><path d="M206 -10l-22 38 48 104 48-52-46-90zM354 -10l22 38-48 104-48-52 46-90z" fill="#fffdf6"/><path d="M280 84l-34-20q-8 20 0 42l34-14 34 14q8-22 0-42z" fill="url(#gd1)"/><path d="M280 84v16" stroke="#8f560f" stroke-width="7" stroke-linecap="round"/>
<path d="M196 14L120 84l42 62-22 20 140 180-46-214zM364 14l76 70-42 62 22 20-140 180 46-214z" fill="#1b3745" stroke="#ffcf8a55" stroke-width="1.500"/><path d="M404 196l54-12 4 16-54 12z" fill="#F8F2E4"/><path d="M410 192l10-20 12 16 12-18 10 14z" fill="url(#gd1)"/></svg>'''
def sign(base=''):
    return f'''<div class="sg"><div class="sg-s">{DRIVER}<div class="sg-b"><div class="sg-p"><i dir="ltr"><img src="{base}logo-120.webp" alt="" width="24" height="24" loading="lazy">EAST AND WEST</i><b>משפחת ישראלי</b><small>ברוכים הבאים לתאילנד</small></div></div></div><form action="https://wa.me/972555635730" method="get"><input type="hidden" name="text" value="היי, נשמח להצעה לחופשה עם נהג שמחכה לנו בשדה."><label><span>איזה שם לכתוב על השלט שיחכה לכם בשדה?</span><input type="text" maxlength="22" placeholder="שם המשפחה שלכם" autocomplete="family-name"></label>{cta('להוסיף נהג להצעה', 'היי, נשמח להצעה לחופשה עם נהג שמחכה לנו בשדה.', 'השלט')}</form></div>'''
def services(base=''):
    li = ''.join(f'<li><label>{ic}<b>{t}</b><input type="checkbox" value="{esc(t)}"><span>{s}</span></label></li>' for t, s, ic in SERVICES)
    return f'''<section class="al" id="all" aria-labelledby="al-t"><div class="wrap al-g"><div><div class="hd"><h2 class="h1 gt" id="al-t">הכול מהכול, אצל איש קשר אחד</h2><p class="sub">סמנו מה אתם צריכים. כבר קניתם טיסה? נסדר את כל השאר.</p></div><ul class="sv">{li}</ul><div class="al-c">{cta('לקבל הצעה שכוללת הכול', 'היי, נשמח להצעה לחופשה בתאילנד, עם הכול מהכול.', 'שירותים')}<a class="tl" href="{base}thailand-transfers.html">איך עוברים בין היעדים</a></div></div>
{sign(base)}</div></section>'''

VIP = ['טיסה במחלקת עסקים או במחלקה ראשונה', 'נהג פרטי ורכב רק שלכם בכל נחיתה', 'טיסות פנים במקום שעות בדרכים', 'וילה או סוויטה, גם עם בריכה פרטית', 'סירה פרטית לאיים, כשהים מאפשר', 'איש קשר אחד בעברית, 24/7 בחופשה']
def vip(base=''):
    return f'''<section class="vp" id="vip" aria-labelledby="vp-t"><div class="vp-pic" aria-hidden="true"><picture><source type="image/avif" srcset="{base}media/p2/biz-suite-1600.avif" media="(min-width:900px)"><source type="image/avif" srcset="{base}media/p2/biz-suite-1100.avif"><img src="{base}media/p2/biz-suite-1100.webp" alt="" loading="lazy" decoding="async"></picture></div><div class="wrap vp-in"><p class="vp-w gt" aria-hidden="true">VIP</p><h2 class="h2" id="vp-t">שירות VIP, מהמטוס ועד הווילה</h2><p class="sub">יש חופשות שבהן לא רוצים לחכות למונית, לחפש רציף או להסביר הכול מחדש. אדם אחד מכיר את הבקשות שלכם, ומתאם כל שלב לפני שהגעתם אליו.</p><ul class="vp-l">{''.join(f'<li>{v}</li>' for v in VIP)}</ul><div class="al-c">{cta('לתכנן חופשת VIP', 'היי, נשמח להצעה לחופשת VIP בתאילנד.', 'VIP')}<a class="ob" href="{base}vip.html">כל שירותי ה־VIP</a></div><small>כל שירות מוזמן לפי הזמינות ביעד ובתאריך שלכם, וכתוב בהצעה לפני שמאשרים.</small></div></section>'''

# ---------- ready routes ----------
PIMG = {'first-time': 'media/p2/c-bangkok-960', 'honeymoon': 'media/p2/honey-couple-1100', 'family': 'media/p2/elephants-1100', 'summer': 'media/p2/smi-rocks-1100', 'vip': 'media/p2/biz-suite-1100', 'friends': 'media/p2/pgn-deck-1100', 'short': 'media/p2/c-koh-samui-960'}
def packs(base=''):
    P = json.load(open(ROOT / '_build/data/packages.json', encoding='utf-8'))['packages']; out = ''
    for p in P:
        n = sum(s['n'] for s in p['stops']); st = ''
        for s, m in zip(p['stops'], p['moves']):
            st += f'<li><i>{s["n"]}</i><span>{city(s["k"])["he"]}<br><small>{esc(m["how"])}, {esc(m["time"])}</small></span></li>'
        inc = ''.join(f'<li>{esc(x)}</li>' for x in p['includes']); hl = ''.join(f'<li>{esc(x)}</li>' for x in p['highlights'])
        out += f'''<li class="pc"><div class="pc-p"><picture><source type="image/avif" srcset="{base}{PIMG[p['id']]}.avif"><img src="{base}{PIMG[p['id']]}.webp" alt="" loading="lazy" decoding="async"></picture><b>{n}<span>לילות</span></b></div><div class="pc-b"><h3>{esc(p['name'])}</h3><p>{esc(p['line'])}</p><ol class="st">{st}</ol><div><div class="vh">מתאים בחודשים: {', '.join(M12[i - 1] for i in p['months'])}</div>{months(p['months'])}<details><summary>מה כלול</summary><ul>{inc}</ul></details><details><summary>מה עושים</summary><ul>{hl}</ul><p>{esc(p['note'])}</p></details></div>{cta('הצעה למסלול הזה', p['wa'].split(chr(10))[0] + ' ' + p['wa'].split(chr(10))[1], 'מסלול מוכן')}</div></li>'''
    ar = lambda d, l: f'<button type="button" aria-label="{l}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg></button>'
    return f'''<section class="pz" id="packs" aria-labelledby="pz-t"><div class="wrap"><div class="pz-h"><div class="hd"><h2 class="h1 gt" id="pz-t">בוחרים מסלול, ומשנים מה שרוצים</h2><p class="sub">שבעה מסלולים מוכנים: איפה ישנים, איך עוברים ובאיזה חודש. כותבים לנו תאריך, ומקבלים הצעה עם מחיר תוך 24 שעות.</p></div><div class="pz-n">{ar('M9 5l7 7-7 7', 'למסלול הקודם')}{ar('M15 5l-7 7 7 7', 'למסלול הבא')}</div></div><ul class="pz-r" tabindex="0" aria-label="מסלולים מוכנים">{out}</ul><p class="pz-f">רוצים לבנות מאפס? <a class="tl" href="{base or ''}#route">ארבע בחירות, והמסלול שלכם מוכן</a></p></div></section>'''

# ---------- the city guide ----------
def guide(first='phuket', base=''):
    c = city(first)
    ch = ''.join(f'<div role="group" aria-label="{r}"><h3>{r}</h3>' + ''.join(f'<button type="button" data-k="{s}" aria-pressed="{"true" if s == first else "false"}">{city(s)["he"]}</button>' for s in g) + '</div>' for r, g in REGIONS)
    cards = ''
    for a in c['attractions']:
        cards += f'<li><h4>{esc(a["he"])}</h4>{plus(c["he"], a["he"])}<em>{a["cat"]}</em><p>{esc(a["why"])}</p><dl><div><dt>כמה זמן</dt><dd>{esc(a["time"])}</dd></div><div><dt>מתי</dt><dd>{esc(a["best"])}</dd></div><div><dt>טיפ</dt><dd>{esc(a["tip"])}</dd></div></dl></li>'
    arr = '. '.join(f'מ{a["from"]}: {a["how"]}, {a["time"]}' for a in c['arrive'][:3]) + '.'
    n = len(cities())
    return f'''<section class="cg" id="guide" aria-labelledby="gd-t" data-src="{base}w/guide.json" data-city="{first}"><div class="wrap"><div class="hd"><h2 class="h1 gt" id="gd-t">מה עושים בתאילנד, עיר אחרי עיר</h2><p class="sub">{n} ערים ואיים. בכל אחד: מה שווה, כמה זמן זה לוקח ומתי להגיע. לוחצים על הפלוס, ואנחנו בונים מזה מסלול.</p></div><div class="cg-g"><div class="cg-m"><svg role="group" aria-label="מפת תאילנד, לבחירת עיר"></svg></div><div><div class="cg-c">{ch}</div><article class="gh" aria-live="polite"><div class="gh-t"><h3 class="gt">{c["he"]}</h3><p>{esc(c["hook"])}.</p><dl><div><dt>כמה זמן</dt><dd>{esc(c["days"])}</dd></div><div><dt>איך מגיעים</dt><dd>{esc(arr)}</dd></div><div><dt>מתי</dt><dd>{esc(c["season"])}</dd></div></dl>{months(c["best_months"])}</div><div class="gh-p"><img src="{base}{c["pic"]}" alt="{esc(c["alt"])}" loading="lazy" decoding="async"><small>{esc(c["alt"])}</small></div></article><div class="cg-f" role="group" aria-label="סינון לפי סוג"></div><ul class="ga">{cards}</ul><div class="cg-e">{cta('הצעה ל' + c['he'], f'היי, נשמח להצעה לחופשה ב{c["he"]}.', 'מדריך הערים', skip='where')}<a class="ob" href="{base}{c['page']}">המדריך המלא ל{c['he']}</a></div></div></div></div></section>'''
LIST = f'<div class="lb" role="region" aria-label="הרשימה שלי" hidden><b></b><button type="button">לנקות</button>{cta("לשלוח את הרשימה", "היי, נשמח להצעה.", "הרשימה שלי", "gb s")}</div>'

# ---------- special trips: four of them on the home page, the rest one tap away ----------
IDEAS = [('visit-your-kid.html', 'לבקר את הילד בטיול הגדול', 'טיסה, מלון קרוב אליו ושבוע שלם ביחד', 'pgn-deck', 1), ('name-your-budget.html', 'אתם קובעים את המחיר', 'כותבים כמה ומתי, ומקבלים יעד', 'smi-rocks', 1),
         ('surprise-trip.html', 'חופשה בהפתעה', 'את היעד מגלים 48 שעות לפני', 'wing', 0), ('gift-card.html', 'כרטיס מתנה לחופשה', 'אתם קובעים סכום, הם בוחרים לאן', 'honey-couple', 0), ('winter-in-thailand.html', 'חורף חם לגמלאים', '30 יום בהואה הין או בצ׳יאנג מאי', 'hh-bay', 0), ('bar-mitzvah-thailand.html', 'בר מצווה בתאילנד', 'שבוע עם המשפחה, במקום אולם', 'resort-dusk', 0)]
def ideas(base=''):
    li = ''.join(f'<li{" class=x" if x else ""}><a href="{base}{h}"><picture><source type="image/avif" srcset="{base}media/p2/{img}-1100.avif"><img src="{base}media/p2/{img}-1100.webp" alt="" loading="lazy" decoding="async"></picture><h3>{t}</h3><p>{p}</p></a></li>' for h, t, p, img, x in IDEAS)
    return f'''<section class="hbs" id="special" aria-labelledby="hb-t"><div class="wrap"><div class="hbs-h"><h2 class="h1 gt" id="hb-t">חופשות מיוחדות</h2><p class="sub">לא רק טיסה ומלון. <a class="tl" href="{base}special.html">כל הרעיונות במקום אחד</a></p></div><ul class="hbg">{li}</ul></div></section>'''
