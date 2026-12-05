// Editorial layouts across destination, service, enquiry and home pages.
(function(){
'use strict';
var root=new URL('.',document.currentScript.src);var page=location.pathname;var file=page.split('/').pop()||'index.html';
var hero=document.querySelector('.dest-hero');
var map={
'contact.html':['phuket-boats-shore.jpg','בואו נתחיל משיחה'],
'how.html':['andaman-longtail-kayaks.jpg','מהרעיון הראשון ועד החופשה'],
'services.html':['phuket-aerial-coast.jpg','כל החלקים לחופשה שלכם'],
'agents.html':['bangkok.jpg','מזרח ומערב · הצטרפו לצוות'],
'europe.html':['paris.jpg','אירופה · לגלות בקצב שלכם'],
'index.html':['andaman-karsts.jpg','תאילנד · מהעיר ועד האיים']};
if(hero){var settings=map[file]||map['index.html'];var wrap=hero.querySelector('.wrap');var art=document.createElement('div');art.className='ew-hero-art';var image=document.createElement('img');image.src=new URL('media/photos/'+settings[0],root).href;image.alt='';image.width=1600;image.height=1067;image.fetchPriority='high';art.appendChild(image);hero.insertBefore(art,hero.firstChild);var panel=wrap.querySelector('.hero-panel');if(panel)panel.remove();var caption=document.createElement('div');caption.className='ew-hero-caption';caption.textContent=settings[1];wrap.appendChild(caption);var copy=wrap.querySelector('div');if(copy&&!copy.querySelector('.btn')){var actions=document.createElement('div');actions.className='ew-hero-actions';var a=document.createElement('a');a.className='btn btn-orange';a.href=new URL('index.html#plan',root).href;a.textContent='בואו נתכנן חופשה';actions.appendChild(a);var b=document.createElement('a');b.className='btn btn-outline';b.href='#ew-explore';b.textContent=file==='how.html'?'כך זה עובד':'בואו לגלות';actions.appendChild(b);copy.appendChild(actions);}var next=hero.nextElementSibling;if(next&&!next.id)next.id='ew-explore';}
var photo=document.querySelector('.photo-hero');if(photo){document.querySelectorAll('#program h2').forEach(function(h){h.textContent=h.textContent.replace('הפרוגרם','חוויות ומסלול')});document.body.classList.add('ew-city');var navigation=document.createElement('nav');navigation.className='ew-page-nav';navigation.setAttribute('aria-label','בעמוד היעד');var inner=document.createElement('div');inner.className='wrap';var targets=[['program','חוויות ומסלול'],['gallery','היעד בתמונות'],['hotels','מלונות נבחרים']];targets.forEach(function(pair){if(document.getElementById(pair[0])){var a=document.createElement('a');a.href='#'+pair[0];a.textContent=pair[1];inner.appendChild(a);}});var enquire=document.createElement('a');enquire.href=new URL('contact.html',root).href;enquire.textContent='הצעה אישית ליעד';inner.appendChild(enquire);navigation.appendChild(inner);photo.after(navigation);}
document.querySelectorAll('.region .go,.svc-go,.service .go,.cb-go').forEach(function(el){el.textContent=el.textContent.replace(/[←→]/g,'').trim();});
document.querySelectorAll('.region .top').forEach(function(el){el.setAttribute('role','heading');el.setAttribute('aria-level','2');});
document.querySelectorAll('.section>.wrap>h2').forEach(function(h){if(h.closest('.cta'))return;var eyebrow=document.createElement('div');eyebrow.className='ew-section-intro';eyebrow.textContent=photo?'מגלים את היעד':'מזרח ומערב · בדרך שלכם';h.before(eyebrow);});
if(file==='agents.html'){var h=document.querySelector('h1');if(h)h.textContent='החופשה הבאה מתחילה גם אצלכם.';}
var home=document.querySelector('.hero-v2');if(home){document.body.classList.add('ew-home');var bg=home.querySelector('.hero-v2-bg');if(bg)bg.style.backgroundImage='url("'+new URL('media/photos/andaman-karsts.jpg',root).href+'")';}
})();
