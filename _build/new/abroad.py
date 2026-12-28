"""Pages for readers of other languages: flights home for foreign workers (English, Thai, Hindi, Tagalog)
and the page for businesses in Thailand. A small header of their own, and nothing in Hebrew to get lost in."""
import json, html
from data import ROOT
import parts as P
from parts import wa, esc, WAI
from pages import SITE, faqld, faq
from ideas import pic, steps
from home import assets
INTER = 'https://www.gov.il/he/service/foreign-worker-re-entry-visa-intervisa'
LANGS = [('en', 'fly-home.html', 'English'), ('th', 'fly-home-th.html', 'ไทย'), ('hi', 'fly-home-hi.html', 'हिन्दी'), ('tl', 'fly-home-tl.html', 'Tagalog')]
FONT = {'th': 'th-8.woff2', 'hi': 'hi-8.woff2'}

def link(text, msg, tag, cls='gb'): return f'<a class="{cls}" href="{esc(wa(msg + chr(10) + "(מהאתר, " + tag + ")"))}" target="_blank" rel="noopener">{WAI}<span>{text}</span></a>'
def shell(lang, path, title, desc, main, nav, foot, ld='', alt=''):
    assert len(html.unescape(title)) <= 66, (len(title), path); assert len(html.unescape(desc)) <= 165, (len(desc), path)
    og = f'media/og/{path[:-5]}.jpg'; og = og if (ROOT / og).exists() else 'media/og/home.jpg'; u = SITE + path
    pre = f'<link rel="preload" href="w/f/{FONT[lang]}" as="font" type="font/woff2" crossorigin>' if lang in FONT else '<link rel="preload" href="w/f/serif-la.woff2" as="font" type="font/woff2" crossorigin>'
    s = f'''<!doctype html>
<html lang="{lang}" dir="ltr"><head><script>document.documentElement.classList.add("js")</script><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{u}">{alt}
<meta property="og:type" content="website"><meta property="og:site_name" content="East &amp; West"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{u}"><meta property="og:image" content="{SITE}{og}"><meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#02131B"><link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png"><link rel="icon" type="image/png" sizes="512x512" href="icon-512.png"><link rel="apple-touch-icon" href="apple-touch-icon.png">
{pre}
{''.join(f'<link rel="stylesheet" href="w/{c}.css">' for c in ('site', 'film', 'home', 'dest', 'more', 'rooms', 'dark', 'plus', 'ideas'))}
{ld}</head><body class="n in ink fl-n">
<header class="fh"><div class="wrap"><a class="brand" href="./" aria-label="East and West"><img src="logo-120.webp" alt="" width="46" height="46"><span>EAST AND WEST</span></a>{nav}</div></header>
<main id="main">
{main}
</main>
<footer class="ff"><div class="wrap">{foot}</div></footer>
<script src="w/ideas.js" defer></script>
</body></html>
'''
    (ROOT / path).write_text(assets(s), encoding='utf-8'); return path
def know(t1, tips, t2, Q): return f'''<section class="know" id="faq"><div class="wrap know-in"><div class="tips"><h2 class="t2" style="margin-bottom:26px">{t1}</h2><dl>{''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in tips)}</dl></div><div class="faq"><h2 class="t2" style="margin-bottom:22px">{t2}</h2>{faq(Q)}</div></div></section>'''
def hero(photo, h1, sub, facts, tool, btn='', pos='50% 50%', proof=''):
    return f'''<div class="ih">{pic(photo, pos)}<div class="wrap ih-g"><div class="ih-t"><h1 class="t1 gt">{h1}</h1><p class="sub">{sub}</p>{proof}<ul class="ih-f">{''.join(f'<li>{x}</li>' for x in facts)}</ul>{f'<div class="al-c">{btn}</div>' if btn else ''}</div>{tool}</div></div>'''

T = {
'en': dict(he='אנגלית', title='Flights home from Israel for foreign workers | East &amp; West', desc='Going home from Israel? Write to us on WhatsApp in Thai, Hindi, Tagalog or English. You get the flight, the baggage and the full price in writing before you pay.',
  h1='Going home from Israel? We book your flight', sub='Write to us on WhatsApp in your language. Before you pay, you get the flight, the baggage and the full price in writing.',
  facts=['Write in Thai, Hindi, Tagalog or English', 'Our service fee is already in the price', 'Your ticket comes to WhatsApp as a PDF'], hi='Hello, I would like a price for a flight home.',
  f=('Your flight', 'Where to?', 'Bangkok, Manila, Delhi', 'Flight date', '10 April', 'Date back', 'If you return to Israel', 'Baggage', '30 kg', 'How many people?', '1', 'Ask for a price', 'WhatsApp opens with your message. You press send.'),
  st=('Three steps', [('Today', 'Send us the dates', 'City, date, how many people and how much baggage.'), ('Before you pay', 'See the full price', 'One price in writing, with our service fee inside. Ask anything before you decide.'), ('After you pay', 'Get your ticket', 'With the airline’s booking code, so you can check it yourself on the airline’s website.')]),
  im=('Coming back to Israel to work?', 'Before you fly, your employer has to ask the Population and Immigration Authority for a re-entry visa, called Inter-Visa. Fly only after it is approved.', 'The official page, in Hebrew, to show your employer'),
  kt='Good to know', tips=[('Your documents', 'Do not send a passport photo before you decide to book. Never send a photo of your bank card to anyone on WhatsApp.'), ('Changes', 'The rules for changing and cancelling are written next to the price, before you pay.')],
  qt='Questions', Q=[('Do you speak my language?', 'Write in your language. We answer with the help of translation, in short and simple sentences.'), ('Can my friends fly with me?', 'Yes. Send us all the names together, and we look for seats on the same flight.'), ('When should I book?', 'Before holidays the flights fill up fast. Write to us as early as you can.')], ft='Travel agency in Israel'),
'th': dict(he='תאית', title='ตั๋วเครื่องบินกลับไทยจากอิสราเอล | East &amp; West', desc='กลับบ้านจากอิสราเอล ทักวอตส์แอปเป็นภาษาไทยได้เลย คุณจะได้เที่ยวบิน น้ำหนักกระเป๋า และราคาเต็มเป็นข้อความก่อนจ่ายเงิน',
  h1='กลับบ้านจากอิสราเอล เราจองตั๋วให้', sub='ทักวอตส์แอปเป็นภาษาไทยได้เลย ก่อนจ่ายเงิน คุณจะได้เที่ยวบิน น้ำหนักกระเป๋า และราคาเต็มเป็นข้อความ',
  facts=['เขียนเป็นภาษาไทยได้', 'ราคารวมค่าบริการของเราแล้ว', 'ส่งตั๋วเป็นไฟล์ PDF ทางวอตส์แอป'], hi='สวัสดี อยากทราบราคาตั๋วเครื่องบินกลับบ้าน',
  f=('เที่ยวบินของคุณ', 'ไปที่ไหน', 'กรุงเทพฯ อุดรธานี เชียงใหม่', 'วันที่บิน', 'เช่น 10 เมษายน', 'วันที่กลับอิสราเอล', 'ถ้าจะกลับมา', 'น้ำหนักกระเป๋า', 'เช่น 30 กก.', 'กี่คน', '1', 'ขอราคาทางวอตส์แอป', 'วอตส์แอปจะเปิดพร้อมข้อความของคุณ แล้วกดส่งได้เลย'),
  st=('สามขั้นตอน', [('วันนี้', 'ส่งวันที่มาให้เรา', 'เมืองที่จะไป วันที่บิน จำนวนคน และน้ำหนักกระเป๋า'), ('ก่อนจ่ายเงิน', 'ดูราคาเต็ม', 'ราคาเดียวเป็นข้อความ รวมค่าบริการของเราแล้ว ถามได้ทุกอย่างก่อนตัดสินใจ'), ('หลังจ่ายเงิน', 'รับตั๋ว', 'มีรหัสการจองของสายการบิน คุณตรวจสอบเองได้ในเว็บไซต์ของสายการบิน')]),
  im=('จะกลับมาทำงานที่อิสราเอลอีกไหม', 'ก่อนบิน นายจ้างต้องยื่นขอวีซ่ากลับเข้าประเทศ (Inter-Visa) กับสำนักงานประชากรและตรวจคนเข้าเมืองของอิสราเอล บินเมื่อได้รับอนุมัติแล้วเท่านั้น', 'หน้าเว็บทางการภาษาฮีบรู เปิดให้นายจ้างดูได้'),
  kt='ควรรู้', tips=[('เอกสารของคุณ', 'อย่าส่งรูปพาสปอร์ตก่อนตัดสินใจจอง และอย่าส่งรูปบัตรธนาคารให้ใครทางวอตส์แอป'), ('เปลี่ยนวันบิน', 'เราเขียนเงื่อนไขการเปลี่ยนและยกเลิกไว้ข้างราคา ก่อนคุณจ่ายเงิน')],
  qt='คำถาม', Q=[('คุยภาษาไทยได้ไหม', 'เขียนเป็นภาษาไทยมาได้เลย เราใช้โปรแกรมช่วยแปล และตอบเป็นประโยคสั้น ๆ ที่เข้าใจง่าย'), ('ไปพร้อมเพื่อนได้ไหม', 'ได้ ส่งรายชื่อทุกคนมาพร้อมกัน เราจะหาที่นั่งในเที่ยวบินเดียวกัน'), ('ควรจองเมื่อไร', 'ก่อนสงกรานต์ (13–15 เมษายน) เที่ยวบินเต็มเร็ว ทักมาให้เร็วที่สุด')], ft='บริษัททัวร์ในอิสราเอล'),
'hi': dict(he='הינדי', title='इज़राइल से घर की फ़्लाइट टिकट | East &amp; West', desc='इज़राइल से घर जाना है? WhatsApp पर हिंदी में लिखिए। पैसे देने से पहले फ़्लाइट, सामान का वज़न और पूरी कीमत लिखकर मिलेगी।',
  h1='इज़राइल से घर जाना है? टिकट हम बुक करेंगे', sub='WhatsApp पर हिंदी में लिखिए। पैसे देने से पहले आपको फ़्लाइट, सामान का वज़न और पूरी कीमत लिखकर मिलेगी।',
  facts=['हिंदी में लिख सकते हैं', 'कीमत में हमारी सर्विस फ़ीस शामिल है', 'टिकट WhatsApp पर PDF में आएगा'], hi='नमस्ते, मुझे घर जाने की फ़्लाइट की कीमत चाहिए।',
  f=('आपकी फ़्लाइट', 'कहाँ जाना है?', 'दिल्ली, कोच्चि, मुंबई', 'जाने की तारीख', 'जैसे 10 अप्रैल', 'वापसी की तारीख', 'अगर इज़राइल लौटना है', 'सामान', 'जैसे 30 किलो', 'कितने लोग?', '1', 'WhatsApp पर कीमत पूछिए', 'WhatsApp आपके संदेश के साथ खुलेगा। बस भेज दीजिए।'),
  st=('तीन कदम', [('आज', 'तारीख भेजिए', 'कौन सा शहर, कौन सी तारीख, कितने लोग और कितना सामान।'), ('पैसे देने से पहले', 'पूरी कीमत देखिए', 'एक ही कीमत, लिखकर, जिसमें हमारी सर्विस फ़ीस शामिल है। फ़ैसला करने से पहले जो पूछना हो, पूछिए।'), ('पैसे देने के बाद', 'टिकट पाइए', 'एयरलाइन के बुकिंग कोड के साथ, ताकि आप एयरलाइन की वेबसाइट पर खुद जाँच सकें।')]),
  im=('काम के लिए इज़राइल लौटना है?', 'उड़ान से पहले आपके मालिक (employer) को इज़राइल की Population and Immigration Authority से वापसी का वीज़ा, यानी Inter-Visa, माँगना होगा। मंज़ूरी मिलने के बाद ही जाइए।', 'सरकारी पेज, हिब्रू में, अपने मालिक को दिखाइए'),
  kt='जानने लायक', tips=[('आपके काग़ज़ात', 'बुकिंग का फ़ैसला करने से पहले पासपोर्ट की फ़ोटो मत भेजिए। बैंक कार्ड की फ़ोटो WhatsApp पर किसी को मत भेजिए।'), ('तारीख बदलना', 'बदलने और रद्द करने के नियम कीमत के साथ लिखे होते हैं, पैसे देने से पहले।')],
  qt='सवाल', Q=[('क्या हिंदी में बात हो सकती है?', 'हिंदी में लिखिए। हम अनुवाद की मदद से छोटे और आसान वाक्यों में जवाब देते हैं।'), ('क्या दोस्त साथ जा सकते हैं?', 'हाँ। सबके नाम एक साथ भेजिए, हम एक ही फ़्लाइट में सीटें ढूँढेंगे।'), ('कब बुक करना चाहिए?', 'त्योहारों से पहले सीटें जल्दी भर जाती हैं। जितनी जल्दी हो सके, लिखिए।')], ft='इज़राइल की ट्रैवल एजेंसी'),
'tl': dict(he='טגלוג', title='Flight pauwi galing Israel | East &amp; West', desc='Uuwi ka galing Israel? Mag-message sa WhatsApp sa Tagalog. Bago ka magbayad, nakasulat na ang flight, ang timbang ng bagahe at ang buong presyo.',
  h1='Uuwi ka galing Israel? Kami ang magbu-book ng flight mo', sub='Mag-message sa WhatsApp sa Tagalog. Bago ka magbayad, nakasulat na sa iyo ang flight, ang timbang ng bagahe at ang buong presyo.',
  facts=['Puwedeng magsulat sa Tagalog', 'Kasama na sa presyo ang service fee namin', 'Darating ang ticket sa WhatsApp bilang PDF'], hi='Hello po, magkano po ang flight pauwi?',
  f=('Ang flight mo', 'Saan ka pupunta?', 'Manila, Cebu, Clark', 'Petsa ng alis', 'Abril 10', 'Petsa ng balik', 'Kung babalik ka sa Israel', 'Bagahe', '30 kg', 'Ilang tao?', '1', 'Magtanong ng presyo', 'Bubukas ang WhatsApp na may mensahe mo. Pindutin lang ang send.'),
  st=('Tatlong hakbang', [('Ngayon', 'Ipadala ang petsa', 'Saan ka pupunta, kailan, ilang tao at gaano karami ang bagahe.'), ('Bago magbayad', 'Tingnan ang buong presyo', 'Isang presyo, nakasulat, kasama na ang service fee namin. Magtanong muna bago magdesisyon.'), ('Pagkabayad', 'Kunin ang ticket', 'May booking code ng airline, kaya puwede mong i-check mismo sa website ng airline.')]),
  im=('Babalik ka ba sa Israel para magtrabaho?', 'Bago ka lumipad, ang employer mo ang dapat humingi ng re-entry visa (Inter-Visa) sa Population and Immigration Authority ng Israel. Lumipad lang kapag aprubado na ito.', 'Ang opisyal na page, sa Hebrew, para ipakita sa employer mo'),
  kt='Dapat malaman', tips=[('Mga dokumento mo', 'Huwag munang magpadala ng litrato ng pasaporte hangga’t hindi ka pa siguradong magbu-book. Huwag magpadala ng litrato ng bank card kahit kanino sa WhatsApp.'), ('Pagpalit ng petsa', 'Nakasulat ang rules sa pagpapalit at pagkansela katabi ng presyo, bago ka magbayad.')],
  qt='Mga tanong', Q=[('Puwede ba sa Tagalog?', 'Magsulat ka sa Tagalog. Sumasagot kami sa tulong ng translation, sa maikli at malinaw na pangungusap.'), ('Puwede bang sabay kami ng mga kaibigan ko?', 'Oo. Ipadala nang sabay-sabay ang mga pangalan, at hahanap kami ng upuan sa iisang flight.'), ('Kailan dapat mag-book?', 'Bago mag-Pasko at Mahal na Araw, mabilis mapuno ang mga flight. Mag-message nang maaga.')], ft='Travel agency sa Israel'),
}
def fly(lang, path):
    t = T[lang]; a = t['f']; tag = 'טיסה הביתה, ' + t['he']; hid = t['hi'] + f'\n(מהאתר, {tag})'
    F = lambda n, lab, ph, l, req='', w='', more='': f'<label{w}>{lab}<input name="{n}" data-l="{l}" placeholder="{esc(ph)}"{more}{req}></label>'
    tool = f'''<form class="kc" data-msg="{esc(t['hi'])}" data-tag="{tag}" action="https://wa.me/{P.PHONE}" method="get"><input type="hidden" name="text" value="{esc(hid)}"><h2>{a[0]}</h2><div class="fl">{F('to', a[1], a[2], 'To', ' required', ' class="w"')}{F('date', a[3], a[4], 'Date', ' required')}{F('back', a[5], a[6], 'Back')}{F('bags', a[7], a[8], 'Bags')}{F('people', a[9], a[10], 'People', more=' inputmode="numeric"')}</div><button class="gb" type="submit">{WAI}<span>{a[11]}</span></button><small>{a[12]}</small></form>'''
    i = t['im']; box = f'<div class="im"><h3>{i[0]}</h3><p>{i[1]}</p><p><a class="tl" href="{INTER}" target="_blank" rel="noopener">{i[2]}</a></p></div>'
    main = hero('wing', t['h1'], t['sub'], t['facts'], tool, pos='50% 40%') + steps(*t['st'], extra=box) + know(t['kt'], t['tips'], t['qt'], t['Q'])
    nav = '<nav class="lg-s" aria-label="Language">' + ''.join(f'<a href="{u}" lang="{l}" hreflang="{l}"{" aria-current=page" if l == lang else ""}>{n}</a>' for l, u, n in LANGS) + '</nav>'
    alt = ''.join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{u}">' for l, u, _ in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{SITE}fly-home.html">'
    foot = f'<span>East &amp; West, {t["ft"]}</span>{link("WhatsApp", t["hi"], tag, "")}<a href="tel:+{P.PHONE}">+972 55-563-5730</a><a href="mailto:eastandwestltd2021@gmail.com">eastandwestltd2021@gmail.com</a><a href="./" lang="he" hreflang="he">עברית</a>'
    return shell(lang, path, t['title'], t['desc'], main, nav, foot, faqld(t['Q']), alt)

def partners():
    hi = 'Hello, I have a business in Thailand and I would like to be listed.'; th = 'สวัสดี ฉันมีธุรกิจในไทย และสนใจลงประกาศกับ East & West'; tag = 'עסקים בתאילנד'
    proof = '<div class="pf"><div><b>410,125</b><span>Israeli visitors in 2025</span></div><div><b>19</b><span>days, the average stay</span></div><small>Source: the Tourism Authority of Thailand’s representative in Israel</small></div>'
    tool = '''<div class="ls" role="img" aria-label="An example of a listing in Hebrew: a photo, two lines about the place, and buttons for the map, WhatsApp and opening hours"><figure><img src="media/p2/pkt-oldtown-1100.webp" alt="" decoding="async"><figcaption lang="he" dir="rtl">מודעה</figcaption></figure><div lang="he" dir="rtl"><h2>השם של המקום שלכם</h2><p>שתי שורות בעברית על מה שמיוחד אצלכם, ועל מה שכדאי להזמין.</p><ul><li>לנווט למקום</li><li>לכתוב בוואטסאפ</li><li>שעות פתיחה</li></ul></div></div>'''
    Q = [('How much does it cost?', 'It is a monthly fee. Tell us what you do and where, and we send you a written offer with the price and the terms.'), ('Who writes the Hebrew?', 'We do. You see the text and the photos, and nothing is published before you approve it.'), ('Do readers know it is an ad?', 'Yes. Every paid listing is marked as an ad.'), ('How will I know that guests came from you?', 'Your listing opens WhatsApp with a short line that says the guest found you through East &amp; West.')]
    F = lambda n, lab, ph, w='', req=' required': f'<label{w}>{lab}<input name="{n}" data-l="{lab}" placeholder="{ph}"{req}></label>'
    form = f'''<section class="sec-p" id="join"><div class="wrap ih-g" style="padding-block:0"><div class="ih-t"><h2 class="h1 gt">Tell us about your place</h2><p class="sub">Four short answers. We reply on WhatsApp.</p><p class="sub">Prefer email? <a class="tl" href="mailto:eastandwestltd2021@gmail.com?subject=A%20business%20in%20Thailand">eastandwestltd2021@gmail.com</a></p></div><form class="kc" data-msg="{esc(hi)}" data-tag="{tag}" action="https://wa.me/{P.PHONE}" method="get"><input type="hidden" name="text" value="{esc(hi)}"><div class="fl">{F('name', 'Business name', 'As on the sign', ' class="w"')}{F('what', 'What you do', 'Boat trips, restaurant')}{F('town', 'Town or island', 'Phuket Old Town')}{F('link', 'Website or map link', 'https://', ' class="w"', '')}</div><button class="gb" type="submit">{WAI}<span>Send on WhatsApp</span></button></form></div></section>'''
    thai = f'''<section class="sec-p" lang="th" style="padding-top:0"><div class="wrap"><div class="im"><h3>มีธุรกิจในไทยใช่ไหม</h3><p>ลงประกาศภาษาฮีบรูในเว็บไซต์ของเรา และในคู่มือที่ลูกค้าได้รับก่อนบิน จ่ายเป็นรายเดือน เราเขียนข้อความให้ และคุณตรวจก่อนเผยแพร่ ทักมาเป็นภาษาไทยได้เลย</p><p style="margin-top:8px">{link('ทักวอตส์แอป', th, tag)}</p></div></div></section>'''
    main = (hero('pkt-oldtown', 'Israelis are coming to Thailand. Be the place they choose', 'We are an Israeli travel agency that plans trips to Thailand. For a monthly fee, your business appears in Hebrew on our website and in the guide our clients receive before they fly.', [], tool, link('Get an offer', hi, tag) + '<a class="ob" href="#join">Tell us about your place</a>', proof=proof)
        + steps('How it works', [('First', 'You tell us what makes it special', 'A few photos, your opening hours, and what guests should order or book.'), ('Then', 'We write it in Hebrew', 'You approve the text and the photos before anything is published.'), ('Every month', 'Guests find you on the way', 'With a map, WhatsApp and opening hours, in the language they read best.')])
        + know('Who it is for', [('Food and drink', 'Restaurants, cafes and bars. Tell us if you have vegetarian or kosher options.'), ('Things to do', 'Boat trips, spas, cooking classes, family attractions.'), ('Getting around', 'Private drivers and transfers.'), ('One condition', 'We list licensed businesses only. Tour operators need a valid TAT licence.')], 'Questions', Q) + form + thai)
    nav = f'<nav class="lg-s" aria-label="Contact">{link("WhatsApp", hi, tag, "")}</nav>'
    foot = f'<span>East &amp; West, travel agency in Israel</span><a href="tel:+{P.PHONE}">+972 55-563-5730</a><a href="mailto:eastandwestltd2021@gmail.com">eastandwestltd2021@gmail.com</a><a href="privacy.html" hreflang="he">Privacy (Hebrew)</a><a href="./" lang="he" hreflang="he">עברית</a>'
    return shell('en', 'partners.html', 'Reach Israeli travellers in Thailand | East &amp; West', 'Restaurants, boat trips, spas and tours in Thailand: a monthly listing in Hebrew on our website and in the guide our clients receive before they fly.', main, nav, foot, faqld(Q))
def build(): return [fly(l, p) for l, p, _ in LANGS] + [partners()]
if __name__ == '__main__': print(build())
