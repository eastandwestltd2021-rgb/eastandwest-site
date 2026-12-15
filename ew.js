(function(){
  var head=document.querySelector('.site-head');if(!head)return;
  var burger=head.querySelector('.burger');
  function stick(){head.classList.toggle('is-stuck',window.scrollY>24)}
  stick();window.addEventListener('scroll',stick,{passive:true});
  function setOpen(open){head.classList.toggle('is-open',open);burger.setAttribute('aria-expanded',open?'true':'false');burger.setAttribute('aria-label',open?'סגירת תפריט':'פתיחת תפריט');document.documentElement.style.overflow=open?'hidden':''}
  burger.addEventListener('click',function(){setOpen(!head.classList.contains('is-open'))});
  head.querySelectorAll('.site-nav a').forEach(function(a){a.addEventListener('click',function(){setOpen(false)})});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&head.classList.contains('is-open')){setOpen(false);burger.focus()}});
  window.addEventListener('resize',function(){if(window.innerWidth>1060)setOpen(false)});
})();
