/* ============================================================
   IB DP Physics · Visual Lab — shared runtime
   - bilingual EN / 中文 manual toggle (persisted in localStorage)
   - canvas stage helper with crisp DPR scaling + resize redraw
   - small 2D drawing helpers for the dark "lab" simulations
   ============================================================ */
(function () {
  'use strict';
  var KEY = 'ibphys_lang_v1';
  var root = document.documentElement;
  var listeners = [];

  function stored() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function initial() {
    var s = stored();
    if (s === 'zh' || s === 'en') return s;
    var h = (location.hash || '');
    if (h.indexOf('lang=zh') >= 0) return 'zh';
    return 'en';
  }
  function apply(lang) {
    root.setAttribute('data-lang', lang);
    root.setAttribute('lang', lang === 'zh' ? 'zh-CN' : 'en');
    var btns = document.querySelectorAll('[data-lang-btn]');
    for (var i = 0; i < btns.length; i++) {
      var b = btns[i];
      b.setAttribute('aria-pressed', b.getAttribute('data-lang-btn') === lang ? 'true' : 'false');
    }
    for (var j = 0; j < listeners.length; j++) {
      try { listeners[j](lang); } catch (e) { console.error(e); }
    }
  }
  function setLang(lang) {
    if (lang !== 'zh' && lang !== 'en') return;
    try { localStorage.setItem(KEY, lang); } catch (e) {}
    apply(lang);
  }
  apply(initial());

  function bind() {
    var btns = document.querySelectorAll('[data-lang-btn]');
    for (var i = 0; i < btns.length; i++) {
      (function (b) {
        if (b.__ibpBound) return;
        b.__ibpBound = true;
        b.addEventListener('click', function () { setLang(b.getAttribute('data-lang-btn')); });
      })(btns[i]);
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', bind);
  else bind();

  var IBP = {
    lang: function () { return root.getAttribute('data-lang') || 'en'; },
    t: function (en, zh) { return this.lang() === 'zh' ? zh : en; },
    setLang: setLang,
    onLang: function (fn) { listeners.push(fn); },
    fmt: function (v, d) {
      if (!isFinite(v)) return '—';
      d = (d === undefined) ? 2 : d;
      var s = Number(v).toFixed(d);
      if (Math.abs(v) >= 1e5 || (Math.abs(v) > 0 && Math.abs(v) < 1e-3)) return v.toExponential(2);
      return s;
    },
    /* mount a canvas with fixed logical size W×H; draw(ctx,W,H) uses logical coords */
    stage: function (cv, W, H, draw) {
      var ctx = cv.getContext('2d');
      var dpr = Math.min(window.devicePixelRatio || 1, 2.5);
      function redraw() {
        var cw = cv.clientWidth || W;
        var scale = cw / W;
        var bw = Math.max(1, Math.round(cw * dpr));
        var bh = Math.max(1, Math.round(H * scale * dpr));
        if (cv.width !== bw || cv.height !== bh) { cv.width = bw; cv.height = bh; }
        ctx.setTransform(bw / W, 0, 0, bh / H, 0, 0);
        ctx.clearRect(0, 0, W, H);
        draw(ctx, W, H);
      }
      if (window.ResizeObserver) {
        var ro = new ResizeObserver(function () { redraw(); });
        ro.observe(cv);
      } else {
        window.addEventListener('resize', redraw);
      }
      redraw();
      return redraw;
    },
    /* dark lab backdrop with subtle grid */
    bg: function (ctx, W, H, opt) {
      opt = opt || {};
      var g = ctx.createLinearGradient(0, 0, W, H);
      g.addColorStop(0, opt.c0 || '#0a1224');
      g.addColorStop(0.55, opt.c1 || '#0c1529');
      g.addColorStop(1, opt.c2 || '#0a1a2e');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, W, H);
      var step = opt.grid || 40;
      ctx.save();
      ctx.strokeStyle = opt.gridColor || 'rgba(148,163,184,0.075)';
      ctx.lineWidth = 1;
      for (var x = (opt.gx || 0) % step; x <= W; x += step) {
        ctx.beginPath(); ctx.moveTo(Math.round(x) + .5, 0); ctx.lineTo(Math.round(x) + .5, H); ctx.stroke();
      }
      for (var y = (opt.gy || 0) % step; y <= H; y += step) {
        ctx.beginPath(); ctx.moveTo(0, Math.round(y) + .5); ctx.lineTo(W, Math.round(y) + .5); ctx.stroke();
      }
      ctx.restore();
    },
    arrow: function (ctx, x1, y1, x2, y2, color, lw, head) {
      lw = lw || 2; head = head || 8;
      var dx = x2 - x1, dy = y2 - y1, len = Math.hypot(dx, dy);
      if (len < 0.01) return;
      var ux = dx / len, uy = dy / len;
      ctx.save();
      ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = lw; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2 - ux * head * .75, y2 - uy * head * .75); ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(x2, y2);
      ctx.lineTo(x2 - ux * head + uy * head * .5, y2 - uy * head - ux * head * .5);
      ctx.lineTo(x2 - ux * head - uy * head * .5, y2 - uy * head + ux * head * .5);
      ctx.closePath(); ctx.fill();
      ctx.restore();
    },
    label: function (ctx, text, x, y, opt) {
      opt = opt || {};
      ctx.save();
      ctx.font = (opt.weight || 600) + ' ' + (opt.size || 12) + 'px ' + (opt.font || '-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC",sans-serif');
      ctx.fillStyle = opt.color || '#cbd5e1';
      ctx.textAlign = opt.align || 'left';
      ctx.textBaseline = opt.baseline || 'middle';
      ctx.fillText(text, x, y);
      ctx.restore();
    }
  };
  window.IBP = IBP;

  /* KaTeX auto-render once DOM is ready */
  function renderMath() {
    if (typeof renderMathInElement !== 'function') return;
    try {
      renderMathInElement(document.body, {
        delimiters: [
          { left: '$$', right: '$$', display: true },
          { left: '$', right: '$', display: false }
        ],
        throwOnError: false,
        strict: false,
        ignoredTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code', 'option']
      });
    } catch (e) { console.warn('KaTeX render failed', e); }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', renderMath);
  else renderMath();

  /* index page helpers */
  window.IBPInitIndex = function () {
    var q = document.getElementById('q');
    var hint = document.getElementById('qhint');
    var cards = [].slice.call(document.querySelectorAll('.tcard'));
    var blocks = [].slice.call(document.querySelectorAll('.themeblock'));
    var fbtns = [].slice.call(document.querySelectorAll('.fbtn[data-filter]'));
    var total = cards.length;
    var activeFilter = 'all';
    function apply() {
      var v = (q && q.value || '').trim().toLowerCase();
      var shown = 0;
      cards.forEach(function (c) {
        var okF = activeFilter === 'all' || c.getAttribute('data-theme') === activeFilter;
        var okQ = !v || (c.getAttribute('data-search') || '').indexOf(v) >= 0;
        var ok = okF && okQ;
        c.classList.toggle('hide', !ok);
        if (ok) shown++;
      });
      blocks.forEach(function (b) {
        var any = b.querySelector('.tcard:not(.hide)');
        b.classList.toggle('hide', !any);
      });
      if (hint) {
        hint.textContent = IBP.t(
          (v || activeFilter !== 'all') ? ('Showing ' + shown + ' of ' + total + ' topics') : ('Showing all ' + total + ' topics · click a card to open'),
          (v || activeFilter !== 'all') ? ('显示 ' + shown + ' / ' + total + ' 个主题') : ('共 ' + total + ' 个主题 · 点击卡片进入')
        );
      }
    }
    if (q) q.addEventListener('input', apply);
    fbtns.forEach(function (b) {
      b.addEventListener('click', function () {
        activeFilter = b.getAttribute('data-filter');
        fbtns.forEach(function (x) { x.classList.toggle('on', x === b); });
        apply();
      });
    });
    IBP.onLang(apply);
    apply();
    /* toolbar shadow */
    var tb = document.querySelector('.toolbar');
    if (tb) {
      window.addEventListener('scroll', function () {
        tb.classList.toggle('stuck', window.scrollY > 60);
      }, { passive: true });
    }
  };

  /* topic page: sidebar active link highlight */
  window.IBPInitTopic = function () {
    var links = [].slice.call(document.querySelectorAll('.sidebar a[href^="#"]'));
    var secs = links.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); }).filter(Boolean);
    function spy() {
      var y = window.scrollY + 110, cur = null;
      secs.forEach(function (s) { if (s.offsetTop <= y) cur = s.id; });
      links.forEach(function (a) {
        a.classList.toggle('on', cur && a.getAttribute('href') === '#' + cur);
      });
    }
    window.addEventListener('scroll', spy, { passive: true });
    spy();
  };


  /* past-paper PDF: open in an in-page viewer so it works inside previews (http) and file:// */
  function ppOpen(href, title){
    var m = document.getElementById('ppModal');
    if(!m){
      m = document.createElement('div');
      m.id = 'ppModal'; m.className = 'ppmodal'; m.setAttribute('role','dialog'); m.setAttribute('aria-modal','true');
      m.innerHTML = '<div class="ppbox"><div class="pphead"><span class="pptitle"></span>' +
        '<a class="ppext" target="_blank" rel="noopener">open in new tab ↗</a>' +
        '<button type="button" class="ppclose">✕ Close</button></div>' +
        '<iframe class="ppframe" title="Past paper PDF"></iframe></div>';
      document.body.appendChild(m);
      m.addEventListener('click', function(e){ if(e.target === m) ppClose(); });
      m.querySelector('.ppclose').addEventListener('click', ppClose);
      document.addEventListener('keydown', function(e){ if(e.key === 'Escape') ppClose(); });
    }
    m.querySelector('.pptitle').textContent = title || 'Past paper';
    m.querySelector('.ppext').setAttribute('href', href);
    m.querySelector('.ppframe').setAttribute('src', href);
    m.style.display = 'flex';
    document.body.classList.add('ppopen');
  }
  function ppClose(){
    var m = document.getElementById('ppModal');
    if(!m) return;
    m.style.display = 'none';
    var f = m.querySelector('.ppframe'); if(f) f.setAttribute('src','about:blank');
    document.body.classList.remove('ppopen');
  }
  document.addEventListener('click', function(e){
    var a = e.target && e.target.closest ? e.target.closest('a.pp') : null;
    if(!a) return;
    var href = a.getAttribute('href') || '';
    if(!/\.pdf(\?|#|$)/i.test(href)) return;
    e.preventDefault();
    var code = a.querySelector('.code'); var sess = a.querySelector('.sess');
    ppOpen(href, (sess ? sess.textContent + ' · ' : '') + (code ? code.textContent : 'Past paper'));
  });
  window.IBPOpenPaper = ppOpen;

})();
