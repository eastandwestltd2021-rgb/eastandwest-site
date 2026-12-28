"""Printable A4 notices for flights home: Thai, Tagalog, Hindi. Each QR opens WhatsApp with a short message."""
import segno,urllib.parse,sys,re,os
sys.path.insert(0,'/home/claude/posters')
from playwright.sync_api import sync_playwright
OUT='out/'
F='''@font-face{font-family:KT;font-weight:700;src:url(f/kanit-thai-700-normal.woff2);unicode-range:U+0E00-0E7F}
@font-face{font-family:KT;font-weight:800;src:url(f/kanit-thai-800-normal.woff2);unicode-range:U+0E00-0E7F}
@font-face{font-family:KT;font-weight:700;src:url(f/kanit-latin-700-normal.woff2);unicode-range:U+0000-024F,U+2000-206F}
@font-face{font-family:KT;font-weight:800;src:url(f/kanit-latin-800-normal.woff2);unicode-range:U+0000-024F,U+2000-206F}
@font-face{font-family:KT;font-weight:700;src:url(f/noto-sans-devanagari-devanagari-700-normal.woff2);unicode-range:U+0900-097F,U+200C-200D}
@font-face{font-family:KT;font-weight:800;src:url(f/noto-sans-devanagari-devanagari-900-normal.woff2);unicode-range:U+0900-097F,U+200C-200D}'''
X=[('th','กลับบ้านที่ไทย เราจองตั๋วให้','ราคาตั๋วกลับไทย','คิดถึงบ้านไหม','เราจองตั๋ว<br>กลับไทยให้','สแกนแล้วทักมา<br>เป็นภาษาไทยได้เลย',
  ['เห็นเที่ยวบิน น้ำหนักกระเป๋า<br>และราคาเต็ม ก่อนจ่ายเงิน','ราคาเดียว รวมค่าบริการแล้ว','ส่งตั๋ว PDF ทาง WhatsApp','ไปหลายคน เราหาที่นั่ง<br>เที่ยวบินเดียวกันให้'],
  'จะกลับมาทำงานที่อิสราเอลอีก นายจ้างต้องขอวีซ่ากลับเข้าประเทศ (Inter-Visa)<br>ให้ผ่านก่อนบิน · อย่าส่งรูปบัตรธนาคารให้ใครทางแชต','46pt','17pt','14.5pt'),
 ('tl','Uuwi ka ba sa Pinas? Kami ang magbu-book ng flight','Flight pauwi ng Pinas','Miss mo na sila?','Uuwi ka ba<br>sa Pinas?','I-scan at mag-message<br>sa amin sa Tagalog',
  ['Kita mo ang flight, bagahe<br>at presyo bago magbayad','Isang presyo, kasama na<br>ang service fee','PDF ticket sa WhatsApp','Marami kayo? Hahanap kami<br>ng upuan sa iisang flight'],
  'Babalik ka sa trabaho? Huwag munang lumipad hangga\'t hindi aprubado<br>ang Inter-Visa na hinihingi ng employer. Huwag mag-send ng bank card.','50pt','16pt','13pt'),
 ('hi','घर जाना है? टिकट हम बुक करेंगे','घर की फ़्लाइट','घर की याद आ रही है?','टिकट हम<br>बुक करेंगे','स्कैन करें और हमें<br>हिंदी में लिखें',
  ['भुगतान से पहले फ़्लाइट, सामान<br>का वज़न और पूरी कीमत देखिए','एक ही कीमत, सर्विस फ़ीस शामिल','टिकट PDF में, WhatsApp पर','कई लोग साथ हैं? एक ही<br>फ़्लाइट में सीटें ढूँढेंगे'],
  'काम पर इज़राइल लौटना है? उड़ान से पहले आपके नियोक्ता को री-एंट्री वीज़ा (Inter-Visa)<br>मंज़ूर करवाना ज़रूरी है। चैट पर किसी को बैंक कार्ड की फ़ोटो न भेजें।','46pt','16.5pt','13.5pt')]
def doc(x):
    k,title,msg,s,h,cap,li,note,hs,ls,ns=x
    q=segno.make('https://wa.me/972555635730?text='+urllib.parse.quote(msg),error='m',boost_error=False); w=q.symbol_size(scale=10,border=0)[0]
    svg=re.sub(r' (width|height)="\d+"','',re.sub(r'<svg ',f'<svg viewBox="0 0 {w} {w}" ',q.svg_inline(scale=10,border=0,dark='#04203F'),count=1))
    return f'''<!doctype html><html lang="{k}"><meta charset="utf-8"><title>{title} | East and West</title><style>{F}
@page{{size:A4;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}body{{width:210mm;height:297mm;font-family:KT,sans-serif;color:#04203F;position:relative;overflow:hidden;background:#fff;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.top{{position:relative;height:122mm;color:#fff;text-align:center;padding-top:9mm;isolation:isolate;overflow:hidden}}.top img.bg{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:62% 50%;z-index:-2}}.top::before{{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(#04172bd1,#04172b8a 60%,#04172bd1)}}
.lg{{width:32mm;height:32mm;border-radius:50%;background:#fff;padding:1mm;object-fit:contain}}.s{{font-weight:700;font-size:21pt;color:#8fd3ff;margin-top:3mm}}h1{{font-weight:800;font-size:{hs};line-height:1.3;margin-top:2mm}}
.m{{display:grid;grid-template-columns:78mm 1fr;gap:11mm;padding:11mm 13mm 0 15mm;align-items:start}}.qr{{border:1.4mm solid #4DB5FF;border-radius:6mm;padding:5mm}}.qr svg{{display:block;width:100%;height:auto}}.qr p{{text-align:center;font-weight:700;font-size:14.5pt;margin-top:3.5mm;line-height:1.35}}
ul{{list-style:none;display:grid;gap:5.4mm}}li{{font-weight:700;font-size:{ls};line-height:1.42;padding-left:9mm;position:relative}}li::before{{content:"";position:absolute;left:0;top:2.4mm;width:4.4mm;height:4.4mm;border-radius:50%;background:#4DB5FF}}
.w{{margin:9mm 15mm 0;background:#FFF1D6;border-radius:5mm;padding:5mm 7mm;font-weight:700;font-size:{ns};line-height:1.5}}
.f{{position:absolute;inset:auto 0 0;background:#04203F;color:#fff;display:flex;justify-content:space-between;align-items:center;padding:6mm 15mm;font-weight:800;font-size:19pt}}.f span{{font-size:14pt;font-weight:700}}</style>
<body><div class="top"><img class="bg" src="wing-print.jpg" alt=""><img class="lg" src="logo.png" alt="East and West"><p class="s">{s}</p><h1>{h}</h1></div>
<div class="m"><div class="qr">{svg}<p>{cap}</p></div><ul>{''.join(f'<li>{i}</li>' for i in li)}</ul></div>
<p class="w">{note}</p><div class="f">055-563-5730<span>eastandwestltd2021.top</span></div></body></html>'''
if __name__=='__main__':
  with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",args=["--no-sandbox"])
    for x in X:
        open('_a4.html','w',encoding='utf-8').write(doc(x)); pg=b.new_page(viewport={"width":794,"height":1123}); pg.goto("http://localhost:8766/_a4.html"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400)
        print(x[0],pg.evaluate("[document.documentElement.scrollWidth,...[...document.querySelectorAll('li')].map(e=>Math.round(e.getClientRects()[0].height/parseFloat(getComputedStyle(e).lineHeight))),document.querySelector('.w').getBoundingClientRect().bottom|0,document.querySelector('.f').getBoundingClientRect().top|0]"))
        pg.pdf(path=OUT+f'fly-home-{x[0]}.pdf',format='A4',print_background=True,margin=dict(top='0',bottom='0',left='0',right='0')); pg.close()
    b.close()
