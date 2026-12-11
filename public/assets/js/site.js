/* On Monday site settings. Fill these in and upload this file again. */
var OM_BOOKING_URL = '';   /* your Cal.com or Calendly link, e.g. 'https://cal.com/onmonday/30min' */
(function(){
  if(window.__omInit)return;window.__omInit=1;
  var root=document.documentElement;
  var calm=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if('IntersectionObserver' in window&&!calm){
    root.classList.add('om-anim');
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('om-on');io.unobserve(e.target);}});},{rootMargin:'0px 0px -8% 0px',threshold:0.12});
    var scan=function(){document.querySelectorAll('.om [data-r]:not(.om-on)').forEach(function(el){io.observe(el);});};
    if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',scan);}else{scan();}
    window.addEventListener('load',scan);
    setTimeout(function(){document.querySelectorAll('.om [data-r]').forEach(function(el){el.classList.add('om-on');});},7000);
  }
  document.addEventListener('click',function(e){
    var a=e.target&&e.target.closest?e.target.closest('[data-om-go]'):null;
    if(!a)return;
    var t=document.getElementById(a.getAttribute('data-om-go'));
    if(!t)return;
    e.preventDefault();
    window.scrollTo({top:t.getBoundingClientRect().top+window.pageYOffset-8,behavior:'smooth'});
  });
})();

(function(){
  if(window.__omBook)return;window.__omBook=1;
  var modal=null;
  function open(){
    if(!modal){
      modal=document.createElement('div');modal.className='om-modal';modal.setAttribute('role','dialog');modal.setAttribute('aria-modal','true');modal.setAttribute('aria-label','Book a call');
      modal.innerHTML='<div class="om-modal-box"><button class="om-modal-x" type="button" aria-label="Close">×</button><iframe title="Choose a time" loading="lazy"></iframe><span class="om-modal-alt">Calendar not loading? <a target="_blank" rel="noopener">Open it in a new tab</a></span></div>';
      document.body.appendChild(modal);
      modal.addEventListener('click',function(e){if(e.target===modal||e.target.closest('.om-modal-x'))close();});
      document.addEventListener('keydown',function(e){if(e.key==='Escape')close();});
    }
    var f=modal.querySelector('iframe');if(!f.src)f.src=OM_BOOKING_URL;
    modal.querySelector('.om-modal-alt a').href=OM_BOOKING_URL;
    modal.classList.add('open');document.documentElement.style.overflow='hidden';
  }
  function close(){if(modal){modal.classList.remove('open');document.documentElement.style.overflow='';}}
  document.addEventListener('click',function(e){
    var b=e.target&&e.target.closest?e.target.closest('[data-book]'):null;
    if(!b||!OM_BOOKING_URL)return;
    e.preventDefault();e.stopImmediatePropagation();open();
  },true);
})();
