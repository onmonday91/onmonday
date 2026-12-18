/* On Monday site settings. Fill these in and upload this file again. */
var OM_BOOKING_URL = 'https://calendly.com/mikebasa/30min';   /* your Cal.com or Calendly link, e.g. 'https://cal.com/onmonday/30min' */

(function () {
  if (window.__omInit) return; window.__omInit = 1;
  var modal = null;
  function open() {
    if (!modal) {
      modal = document.createElement('div');
      modal.className = 'om-modal';
      modal.setAttribute('role', 'dialog');
      modal.setAttribute('aria-modal', 'true');
      modal.setAttribute('aria-label', 'Book a call');
      modal.innerHTML = '<div class="om-modal-box"><button class="om-modal-x" type="button" aria-label="Close">×</button><iframe title="Choose a time"></iframe><span class="om-modal-alt">Calendar not loading? <a target="_blank" rel="noopener">Open it in a new tab</a></span></div>';
      document.body.appendChild(modal);
      modal.addEventListener('click', function (e) { if (e.target === modal || e.target.closest('.om-modal-x')) close(); });
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
    }
    var f = modal.querySelector('iframe'); if (!f.src) f.src = OM_BOOKING_URL + (OM_BOOKING_URL.indexOf('?') < 0 ? '?' : '&') + 'hide_gdpr_banner=1';
    modal.querySelector('.om-modal-alt a').href = OM_BOOKING_URL;
    modal.classList.add('open'); document.documentElement.style.overflow = 'hidden';
  }
  function close() { if (modal) { modal.classList.remove('open'); document.documentElement.style.overflow = ''; } }
  /* inside another page's frame (such as a preview), other sites can't be shown, so the buttons open the calendar in a new tab */
  var framed = true; try { framed = window.self !== window.top; } catch (err) {}
  function linkOut() {
    [].forEach.call(document.querySelectorAll('[data-book]'), function (a) { a.href = OM_BOOKING_URL; a.target = '_blank'; a.rel = 'noopener'; });
  }
  if (framed && OM_BOOKING_URL) { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', linkOut); else linkOut(); }
  document.addEventListener('click', function (e) {
    var b = e.target && e.target.closest ? e.target.closest('[data-book]') : null;
    if (!b || !OM_BOOKING_URL) return;
    if (framed) { linkOut(); return; }
    e.preventDefault(); open();
  });
})();

/* back-to-top button: shows after the first screen */
(function () {
  var b = document.querySelector('.to-top'); if (!b) return;
  function f() { b.classList.toggle('show', window.scrollY > 700); }
  window.addEventListener('scroll', f, { passive: true }); f();
  b.addEventListener('click', function (e) { e.preventDefault(); window.scrollTo({ top: 0, behavior: 'smooth' }); });
})();

/* order flow animation on the home page */
(function () {
  var flow = document.querySelector('.flow'); if (!flow) return;
  var grid = flow.querySelector('.fl-grid');
  var tabs = [].slice.call(flow.querySelectorAll('.fl-grid > .fl-stage'));
  /* a copy of the stage buttons for phones, where the grid shows one stage at a time */
  var mt = document.createElement('div'); mt.className = 'fl-tabs-m';
  tabs.forEach(function (b) { mt.appendChild(b.cloneNode(true)); });
  flow.insertBefore(mt, grid);
  var allTabs = [].slice.call(flow.querySelectorAll('.fl-stage'));
  var items = [].slice.call(flow.querySelectorAll('[data-at]'));
  var glows = [].slice.call(flow.querySelectorAll('[data-glow]'));
  var cells = [].slice.call(flow.querySelectorAll('.fl-cell'));
  var cap = flow.querySelector('.fl-cap'), btn = flow.querySelector('.fl-pause');
  var starts = [0, 7000, 12500, 17000, 22000], END = 30000;
  var caps = [
    'A quote request arrives. The quoting agent checks it against your company brain and asks the customer for anything that is missing.',
    'Once the request is complete, it is logged in your CRM with a draft quote, and your sales rep checks and approves it.',
    'When the customer accepts and pays, the scheduling agent fits the job into the plan using your capacity and due dates.',
    'Operators send a short voice note when they start, and the office and the customer are updated without anyone typing.',
    'When the job is installed, the invoice goes out from Xero. This step is a plain automation and uses no AI.'
  ];
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var t = 0, last = null, paused = false, started = false;
  flow.classList.add('js');
  function stageOf(x) { var s = 0; for (var i = 0; i < starts.length; i++) if (x >= starts[i]) s = i; return s; }
  function render() {
    var s = stageOf(t);
    items.forEach(function (el) {
      el.classList.toggle('on', t >= +el.getAttribute('data-at'));
      var ok = el.getAttribute('data-ok'); if (ok) el.classList.toggle('ok', t >= +ok);
    });
    glows.forEach(function (el) {
      var on = el.getAttribute('data-glow').split('|').some(function (r) { var p = r.split('-'); return t >= +p[0] && t < +p[1]; });
      el.classList.toggle('glow', on && !paused);
    });
    cells.forEach(function (c) { var cs = +c.getAttribute('data-s') - 1; c.classList.toggle('cur', cs === s); c.classList.toggle('past', cs < s); });
    allTabs.forEach(function (b) { var i = +b.getAttribute('data-i'); b.classList.toggle('cur', i === s); b.classList.toggle('past', i < s); b.setAttribute('aria-pressed', i === s ? 'true' : 'false'); });
    if (cap.getAttribute('data-s') !== String(s)) { cap.setAttribute('data-s', s); cap.textContent = caps[s]; }
  }
  function frame(ts) {
    if (last === null) last = ts;
    var dt = Math.min(ts - last, 100); last = ts;
    if (started && !paused) { t += dt; if (t >= END) t = 0; render(); }
    requestAnimationFrame(frame);
  }
  function setPaused(p) { paused = p; btn.textContent = p ? 'Play' : 'Pause'; btn.setAttribute('aria-label', p ? 'Play the animation' : 'Pause the animation'); render(); }
  allTabs.forEach(function (b) {
    b.addEventListener('click', function () {
      var i = +b.getAttribute('data-i');
      t = paused ? (i < 4 ? starts[i + 1] - 1 : END - 1) : starts[i];
      started = true; render();
    });
  });
  btn.addEventListener('click', function () { setPaused(!paused); started = true; });
  if (reduce) { t = END - 1; setPaused(true); return; }
  render();
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) started = true; }); }, { threshold: 0.35 }).observe(flow);
  } else { started = true; }
  requestAnimationFrame(frame);
})();

/* order animation: plays only when the visitor presses play, always with sound; pauses when scrolled away */
(function () {
  var fig = document.querySelector('.film'); if (!fig) return;
  var v = fig.querySelector('video'), btn = fig.querySelector('.film-play');
  function sync() { var p = !v.paused; fig.classList.toggle('playing', p); btn.setAttribute('aria-label', p ? 'Pause the animation' : 'Play the animation with sound'); }
  function play() { v.muted = false; var r = v.play(); if (r && r.catch) r.catch(function () { sync(); }); }
  v.addEventListener('play', sync); v.addEventListener('pause', sync); v.addEventListener('ended', sync);
  fig.addEventListener('click', function () { if (v.paused) play(); else v.pause(); });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (es) { es.forEach(function (e) { if (!e.isIntersecting && !v.paused) v.pause(); }); }, { threshold: 0.2 }).observe(fig);
  }
  sync();
})();
