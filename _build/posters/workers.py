import sys
sys.path.insert(0,'/home/claude/posters')
import make
from playwright.sync_api import sync_playwright
XF='''@font-face{font-family:KT;font-weight:700;src:url(f/kanit-thai-700-normal.woff2);unicode-range:U+0E00-0E7F}
@font-face{font-family:KT;font-weight:800;src:url(f/kanit-thai-800-normal.woff2);unicode-range:U+0E00-0E7F}
@font-face{font-family:KT;font-weight:700;src:url(f/kanit-latin-700-normal.woff2);unicode-range:U+0000-024F,U+2000-206F}
@font-face{font-family:KT;font-weight:800;src:url(f/kanit-latin-800-normal.woff2);unicode-range:U+0000-024F,U+2000-206F}
@font-face{font-family:ND;font-weight:700;src:url(f/noto-sans-devanagari-devanagari-700-normal.woff2);unicode-range:U+0900-097F,U+200C-200D}
@font-face{font-family:ND;font-weight:900;src:url(f/noto-sans-devanagari-devanagari-900-normal.woff2);unicode-range:U+0900-097F,U+200C-200D}'''
X=[ # key, lang, fonts, script line, headline, pill, bold, line, button, sizes
 ('worker-flights-th','th','KT','คิดถึงบ้านไหม','เราจองตั๋ว<br>กลับไทยให้','ราคาเดียว รวมค่าบริการแล้ว','ทักวอตส์แอปเป็นภาษาไทยได้เลย','ตั๋วส่งเป็น PDF ทางวอตส์แอป','ทักวอตส์แอป',dict(sc='72px',h1='146px',lh='1.2',mt='30px')),
 ('worker-flights-tl','tl','NS','Miss mo na sila?','Uuwi ka ba<br>sa Pinas?','Kami ang magbu-book ng flight','Mag-message sa WhatsApp sa Tagalog','Isang presyo, kasama na ang service fee','Mag-message',dict(sc='76px',h1='162px',lh='1.0',mt='14px')),
 ('worker-flights-hi','hi','ND','घर की याद आ रही है?','टिकट हम<br>बुक करेंगे','इज़राइल से भारत, एक ही कीमत','WhatsApp पर हिंदी में लिखिए','कीमत में सर्विस फ़ीस शामिल है','WhatsApp पर लिखिए',dict(sc='72px',h1='146px',lh='1.24',mt='12px')),
]
def doc(x):
    k,lang,fam,sc,h,pl,b,l,bt,z=x
    base=make.doc((k,'wing-1600.avif','dark','62% 50%',sc,h,pl,b,[l]),0)
    head='H9' if lang=='tl' else fam
    css=f'''<style>{XF}
body{{direction:ltr;font-family:{fam},NS,sans-serif}}
.sc{{font:700 {z['sc']}/1.2 {fam},NS;direction:ltr;margin-top:26px}}
h1{{font:800 {z['h1']}/{z['lh']} {head},{fam},NS;letter-spacing:0;margin-top:{z['mt']}}}
.pl{{font:800 52px/1.25 {fam},NS;font-stretch:85%;margin-top:30px;padding:14px 40px 16px}}
.b{{font:700 50px/1.3 {fam},NS;font-stretch:85%;margin-top:28px}}
.l{{font:700 42px/1.35 {fam},NS;font-stretch:85%}}
.bt{{direction:ltr}}.bt div{{font:800 39px/1.2 {fam},NS;font-stretch:80%}}
</style>'''
    return base.replace('lang="he"',f'lang="{lang}"').replace('</style><body>','</style>'+css+'<body>').replace('כותבים לנו בוואטסאפ',bt)
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",args=["--no-sandbox"])
    for x in X:
        open('/home/claude/posters/_t.html','w',encoding='utf-8').write(doc(x)); pg=b.new_page(viewport={"width":1080,"height":1350}); pg.goto("http://localhost:8766/_t.html"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
        print(x[0],pg.evaluate("[document.body.scrollWidth-innerWidth,document.querySelector('.sp').offsetHeight,[...document.querySelectorAll('.p>*')].map(e=>Math.round(e.getBoundingClientRect().width))]")); pg.screenshot(path=f'/home/claude/posters/out/{x[0]}.jpg',type='jpeg',quality=90); pg.close()
    b.close()
