import sys, json, html
from playwright.sync_api import sync_playwright
REPO='/home/claude/eastandwest-site/'
FONT='''@font-face{font-family:H9;src:url(f/heebo-hebrew-900-normal.woff2);unicode-range:U+0590-05FF,U+20AA,U+FB1D-FB4F}
@font-face{font-family:H9;src:url(f/heebo-latin-900-normal.woff2);unicode-range:U+0000-024F,U+2000-206F}
@font-face{font-family:GL;src:url(f/gveret-levin-hebrew-400-normal.woff2);unicode-range:U+0590-05FF,U+20AA}
@font-face{font-family:GL;src:url(f/gveret-levin-latin-400-normal.woff2);unicode-range:U+0000-024F,U+2000-206F}
@font-face{font-family:NS;src:url(f/sans-he.woff2);font-weight:100 900;font-stretch:62.5% 100%;unicode-range:U+0590-05FF,U+20AA,U+200C-2010}
@font-face{font-family:NS;src:url(f/sans-la.woff2);font-weight:100 900;font-stretch:62.5% 100%;unicode-range:U+0000-024F,U+2011-206F}
@font-face{font-family:SE;src:url(f/serif-he.woff2);font-weight:100 900;font-stretch:62.5% 100%;unicode-range:U+0590-05FF,U+20AA,U+200C-2010}
@font-face{font-family:SE;src:url(f/serif-la.woff2);font-weight:100 900;font-stretch:62.5% 100%;unicode-range:U+0000-024F,U+2011-206F}
@font-face{font-family:TH;src:url(f/th-8.woff2)}@font-face{font-family:DV;src:url(f/hi-8.woff2)}'''
WAI='<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a9.9 9.9 0 0 0-8.5 15L2 22l5.2-1.4A10 10 0 1 0 12 2Zm0 18.200a8.200 8.200 0 0 1-4.200-1.150l-.3-.18-3.080.8.820-3-.2-.310A8.200 8.200 0 1 1 12 20.200Zm4.700-6.100c-.260-.130-1.520-.750-1.750-.830-.240-.090-.410-.130-.580.130s-.660.830-.810 1c-.150.170-.3.190-.560.060a6.700 6.700 0 0 1-3.350-2.930c-.250-.430.250-.4.720-1.340.080-.170.040-.310-.020-.440s-.580-1.400-.790-1.910c-.210-.5-.420-.430-.580-.440h-.500a.950.950 0 0 0-.690.320 2.900 2.900 0 0 0-.9 2.150 5 5 0 0 0 1.050 2.660 11.500 11.500 0 0 0 4.420 3.900c1.640.710 2.280.770 3.100.650.500-.070 1.520-.620 1.730-1.220s.210-1.110.150-1.220-.230-.180-.490-.310Z"/></svg>'
PH='<svg viewBox="0 0 24 24" fill="currentColor"><path d="M6.600 10.800a15.200 15.200 0 0 0 6.600 6.600l2.200-2.200a1 1 0 0 1 1-.250 11.400 11.400 0 0 0 3.600.570 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.500a1 1 0 0 1 1 1 11.400 11.400 0 0 0 .570 3.570 1 1 0 0 1-.250 1z"/></svg>'
P=[ # key, photo, tone, focus, script, headline, pill, bold line, lines
 ('visit-your-kid','pgn-deck-1600.avif','light','58% 50%','מתגעגעים?','טסים לבקר<br>את הילד','שבוע ביחד בתאילנד','אתם אומרים איפה, אנחנו מסדרים את הדרך',['טיסה | מלון קרוב אליהם | נהג מהשדה']),
 ('worker-flights','wing-1600.avif','dark','62% 50%','חופשת מולדת','המטפלת<br>טסה הביתה?','נסדר את הטיסה','מחיר אחד בכתב, בשפה שהם קוראים',['<span class="mix">ภาษาไทย | हिन्दी | Tagalog | English</span>']),
 ('bar-mitzvah-thailand','fam-pool-1600.avif','light','50% 60%','במקום אולם','בר מצווה<br>בתאילנד','שבוע עם כל המשפחה','15 עד 25 איש, וגם פחות',['טיסות | מלון על החוף | ערב חגיגי מול הים']),
 ('surprise-trip','phi-phi-1600.avif','blur','50% 50%','לאן טסים?','חופשה<br>בהפתעה','מגלים 48 שעות לפני','מחיר אחד סגור, טיסה ומלון',['אתם קובעים מתי, כמה, ולאן לא']),
 ('gift-card','longtail-1600.avif','light','30% 50%','מתנה שטסים איתה','כרטיס מתנה<br>לחופשה','בכל סכום','הם בוחרים לאן ומתי',['יום הולדת | חתונה | פרישה | תקף חמש שנים']),
 ('winter-in-thailand','hh-bay-1600.avif','light','40% 50%','בלי מעיל','חורף חם<br>בתאילנד','30 יום, לגמלאים','הואה הין או צ׳יאנג מאי',['טיסה | דירה או מלון לחודש | עזרה בעברית']),
 ('israeli-in-your-pocket','bkk-food-1600.avif','dark','56% 50%','לא לבד בתאילנד','ישראלי<br>בכיס','99 ₪ לטיול שלם','משהו הסתבך? כותבים, ועונים לכם בעברית',['גם אם לא הזמנתם אצלנו']),
 ('partners','pkt-oldtown-1600.avif','wash','64% 50%','<bdi dir="ltr">Sawasdee!</bdi>','יש לכם עסק<br>בתאילנד?','להופיע מול ישראלים','באתר שלנו ובמדריך ללקוחות',['מסעדות | סירות | ספא | נהגים']),
 ('posts-for-agents','g-krabi-3-1200.avif','light','20% 50%','לסוכני נסיעות','פוסט חדש<br>כל יום','990 ₪ לחודש','עם הלוגו והטלפון שלכם',['תמונה | טקסט | פרסום בפייסבוק ובאינסטגרם']),
 ('name-your-budget','smi-rocks-1600.avif','light','46% 50%','אתם קובעים את המחיר','כמה יש לכם?<br>נגיד לאן','לפי התקציב שלכם','כותבים סכום ותאריך',['מקבלים יעד, טיסה ומלון, בלי להתחייב']),
]
CSS=FONT+'''*{box-sizing:border-box;margin:0;padding:0}body{width:var(--w);height:var(--h);overflow:hidden;direction:rtl;font-family:NS,TH,DV,sans-serif;background:#0b2a3a}
.p{position:relative;width:var(--w);height:var(--h);overflow:hidden;display:flex;flex-direction:column;align-items:center;text-align:center;padding:var(--pt) 60px var(--pb);color:var(--ink);isolation:isolate}
.p>img.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:var(--f);z-index:-2}
.p::before{content:"";position:absolute;inset:0;z-index:-1;background:var(--ov)}
.light{--ink:#04203F;--scr:#fff;--ov:linear-gradient(#ffffff00 52%,#d9eefc3d 60%,#ffffff00 76%,#04203f59 100%);background:linear-gradient(#3f9be6 0,#79bdf1 24%,#b5dcf8 44%,#d5ecfc 60%)}
.light>img.bg{inset:auto 0 0;height:var(--ph,51%);-webkit-mask:linear-gradient(#0000 0,#0003 9%,#000b 24%,#000 38%);mask:linear-gradient(#0000 0,#0003 9%,#000b 24%,#000 38%)}
.wash{--ink:#04203F;--scr:#fff;--ov:linear-gradient(#ffffff00 60%,#04203f59 100%);background:linear-gradient(#3f9be6 0,#79bdf1 24%,#b5dcf8 44%,#d5ecfc 60%)}
.wash>img.bg{inset:auto 0 0;height:43%;-webkit-mask:linear-gradient(#0000 0,#0003 9%,#000b 24%,#000 38%);mask:linear-gradient(#0000 0,#0003 9%,#000b 24%,#000 38%)}
.dark,.blur{--ink:#fff;--scr:#8fd3ff;--ov:linear-gradient(#04172bd1 0,#04172b9e 46%,#04172b80 70%,#04172be0 100%)}
.blur>img.bg{filter:blur(22px) saturate(1.2);transform:scale(1.12)}
.lg{width:var(--lg);height:var(--lg);object-fit:contain;filter:drop-shadow(0 6px 18px #0004)}
.dark .lg,.blur .lg{background:#fff;border-radius:50%;padding:6px}
.sc{font:400 var(--sc)/1.1 GL;color:var(--scr);margin-top:var(--g1);text-shadow:0 3px 14px #04203f66;direction:rtl}
h1{font:900 var(--h1)/1.02 H9;letter-spacing:-.02em;margin-top:6px}
.dark h1,.blur h1{text-shadow:0 6px 30px #0007}
.pl{margin-top:var(--g2);padding:12px 44px 17px;border-radius:24px;background:#4DB5FF;color:#04203F;font:800 var(--pl)/1.12 NS;font-stretch:80%}
.b{margin-top:var(--g2);font:800 var(--b)/1.24 NS;font-stretch:76%;max-width:920px;text-wrap:balance}
.l{margin-top:10px;font:600 var(--l)/1.35 NS,TH,DV;font-stretch:74%}.l .mix{font:800 38px/1.5 NS,TH,DV;direction:ltr;display:inline-block}
.sp{flex:1}
.bt{display:flex;gap:18px;width:100%;direction:rtl}
.bt div{flex:1;display:flex;align-items:center;justify-content:center;gap:14px;height:104px;border-radius:26px;font:800 40px/1 NS;font-stretch:78%;white-space:nowrap}
.bt svg{width:46px;height:46px;flex:none}
.bt .w{background:#4DB5FF;color:#04203F}.bt .t{background:#04203F;color:#fff}.bt bdi{letter-spacing:.01em}
.u{margin-top:18px;font:650 32px/1 NS;color:#fff;direction:ltr;text-shadow:0 2px 12px #04203fd9}
'''
def doc(x,story):
    k,photo,tone,f,sc,h,pl,b,ls=x
    v=dict(w='1080px',h='1920px' if story else '1350px',pt='250px' if story else '46px',pb='260px' if story else '44px',lg='230px' if story else '190px',sc='116px' if story else '100px',h1='150px' if story else '132px',pl='58px' if story else '52px',b='56px' if story else '49px',l='46px' if story else '41px',g1='26px' if story else '14px',g2='34px' if story else '24px')
    st=''.join(f'--{a}:{c};' for a,c in v.items())
    return f'''<!doctype html><html lang="he"><meta charset="utf-8"><style>:root{{{st}}}{CSS}</style><body><div class="p {tone}" style="--f:{f}"><img class="bg" src="media/{photo}"><img class="lg" src="logo.png"><p class="sc">{sc}</p><h1>{h}</h1><p class="pl">{pl}</p><p class="b">{b}</p>{''.join(f'<p class="l">{l}</p>' for l in ls)}<div class="sp"></div><div class="bt"><div class="w">{WAI}<span>כותבים לנו בוואטסאפ</span></div><div class="t">{PH}<bdi dir="ltr">055-563-5730</bdi></div></div><p class="u">eastandwestltd2021.top</p></div></body></html>'''
OG=[('visit-your-kid','pgn-deck-1600.avif','50% 50%','טסים לבקר את הילד','טיסה, מלון קרוב אליהם ושבוע ביחד בתאילנד'),('name-your-budget','smi-rocks-1600.avif','50% 60%','כמה יש לכם? נגיד לאן','כותבים סכום ותאריך, ומקבלים יעד'),('bar-mitzvah-thailand','resort-dusk-1600.avif','50% 60%','בר מצווה בתאילנד','שבוע עם כל המשפחה, במקום אולם'),
 ('surprise-trip','wing-1600.avif','50% 40%','חופשה בהפתעה','את היעד מגלים 48 שעות לפני הטיסה'),('gift-card','honey-couple-1600.avif','50% 60%','מתנה שטסים איתה','כרטיס מתנה לחופשה, בכל סכום'),('winter-in-thailand','hh-bay-1600.avif','50% 60%','חורף חם בתאילנד','30 יום בהואה הין או בצ׳יאנג מאי, לגמלאים'),
 ('israeli-in-your-pocket','bkk-food-1600.avif','50% 45%','ישראלי בכיס','עזרה בעברית בתאילנד, 99 ₪ לטיול שלם'),('worker-flights','wing-1600.avif','50% 40%','המטפלת טסה הביתה?','נסדר את הטיסה, בשפה שהיא קוראת'),('posts-for-agents','g-krabi-4-1200.avif','50% 50%','פוסט חדש כל יום','לסוכני נסיעות, 990 ₪ לחודש'),('special','longtail-1600.avif','50% 60%','חופשות מיוחדות','בוחרים את מה שנשמע כמוכם'),
 ('partners','pkt-oldtown-1600.avif','50% 50%','Israelis are coming to Thailand','Be the place they choose'),('fly-home','wing-1600.avif','50% 40%','Going home from Israel?','We book your flight. Write in your language.'),
 ('fly-home-th','wing-1600.avif','50% 40%','กลับบ้านจากอิสราเอล','เราจองตั๋วให้ ทักวอตส์แอปเป็นภาษาไทยได้เลย'),('fly-home-hi','wing-1600.avif','50% 40%','इज़राइल से घर जाना है?','टिकट हम बुक करेंगे। हिंदी में लिखिए।'),('fly-home-tl','wing-1600.avif','50% 40%','Uuwi ka galing Israel?','Kami ang magbu-book ng flight mo')]
OCSS=FONT+'''*{box-sizing:border-box;margin:0;padding:0}body{width:1200px;height:630px;overflow:hidden}.o{position:relative;width:1200px;height:630px;isolation:isolate;display:grid;align-content:end;padding:0 64px 58px;color:#fff}.o>img.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2}.o::before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(#02131b59 0,#02131b1a 30%,#02131be0 100%)}
.br{position:absolute;top:30px;inset-inline-start:46px;display:flex;align-items:center;gap:16px;font:800 30px/1 SE;direction:ltr}.br img{width:76px;height:76px;border-radius:50%;background:#fff;padding:3px}
h1{font:850 var(--z)/1.04 SE,TH,DV;font-stretch:62.5%;background:linear-gradient(176deg,#FFF3C8 16%,#F3C260 46%,#D99A3B 70%,#FFD98A 92%);-webkit-background-clip:text;color:transparent;padding:.1em 0 .16em}p{font:600 40px/1.35 NS,TH,DV;color:#F3EADA}'''
def og(x):
    k,photo,f,h,s=x; he=any('\u0590'<=c<='\u05ff' for c in h); z='118px' if he and len(h)<18 else '104px' if he else '88px' if k in('partners','fly-home','fly-home-tl') else '78px'
    return f'''<!doctype html><html dir="{'rtl' if he else 'ltr'}"><meta charset="utf-8"><style>{OCSS}</style><body><div class="o"><img class="bg" style="object-position:{f}" src="media/{photo}"><div class="br"><img src="logo.png"><span>EAST AND WEST</span></div><h1 style="--z:{z}">{h}</h1><p>{s}</p></div></body></html>'''
if __name__=='__main__':
    want=set(sys.argv[1:]) or {'post','story','og'}
    with sync_playwright() as p:
        b=p.chromium.launch(channel="chrome",args=["--no-sandbox"]); 
        def shot(name,h,w,hh,q=90):
            open('/home/claude/posters/_t.html','w',encoding='utf-8').write(h); pg=b.new_page(viewport={"width":w,"height":hh}); pg.goto("http://localhost:8766/_t.html"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
            ov=pg.evaluate("[document.body.scrollWidth-innerWidth, document.querySelector('.sp')?document.querySelector('.sp').offsetHeight:0]"); pg.screenshot(path=f'/home/claude/posters/out/{name}.jpg',type='jpeg',quality=q); pg.close(); return ov
        if 'post' in want:
            for x in P: print(x[0],shot(x[0],doc(x,0),1080,1350,91))
        if 'story' in want:
            for x in P: print('story',x[0],shot(x[0]+'-story',doc(x,1),1080,1920,88))
        if 'og' in want:
            for x in OG: print('og',x[0],shot('og-'+x[0],og(x),1200,630,84))
        b.close()
