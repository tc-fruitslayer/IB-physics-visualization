/* K3D — 离线轻量 3D Canvas 内核（透视投影 + 轨道相机 + 深度排序 + 光照着色 + 拖拽/滚轮 + 时间演化）
 * 用法：
 *   var k = K3D(canvas, {width:660, height:380, az:0.7, el:0.35, dist:6});
 *   k.onDraw(function(t, dt){ k.begin(); k.arrow([0,0,0],[1,1,1],"#4f46e5",2); k.sphere([1,0,0],.18,"#6366f1"); k.end(); });
 *   k.play();  // 自动 rAF；拖拽旋转 / 滚轮缩放自动重绘
 * 约定：y 轴向上；单位任意；颜色用 #rrggbb。
 */
(function (global) {
  "use strict";
  function hex(c) {
    if (c.charAt(0) !== "#") return [79, 70, 229];
    var s = c.slice(1);
    if (s.length === 3) s = s[0] + s[0] + s[1] + s[1] + s[2] + s[2];
    return [parseInt(s.slice(0, 2), 16), parseInt(s.slice(2, 4), 16), parseInt(s.slice(4, 6), 16)];
  }
  function mix(c, t) { // t>0 变亮，t<0 变暗
    var r = hex(c);
    var f = function (v) { return Math.max(0, Math.min(255, Math.round(t >= 0 ? v + (255 - v) * t : v * (1 + t)))); };
    return "rgb(" + f(r[0]) + "," + f(r[1]) + "," + f(r[2]) + ")";
  }
  function rgba(c, a) { var r = hex(c); return "rgba(" + r[0] + "," + r[1] + "," + r[2] + "," + a + ")"; }
  function K3D(canvas, opts) {
    opts = opts || {};
    var ctx = canvas.getContext("2d");
    var W = opts.width || 660, H = opts.height || 380;
    var dpr = Math.min(global.devicePixelRatio || 1, 2);
    var st = {
      az: opts.az == null ? 0.7 : opts.az,
      el: opts.el == null ? 0.32 : opts.el,
      dist: opts.dist || 6,
      t: 0, playing: false, raf: 0, last: 0, drawFn: null, items: [], bg: "#ffffff",
      focal: opts.focal || 2.15, drag: false, px: 0, py: 0, autoRotate: opts.autoRotate || 0
    };
    var self = {};
    function fit() {
      var cw = canvas.clientWidth || W, ch = canvas.clientHeight || H;
      if (cw > 10) W = cw; if (ch > 10) H = ch;
      if (canvas.width !== Math.round(W * dpr) || canvas.height !== Math.round(H * dpr)) {
        canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
      }
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    function project(p) {
      var ca = Math.cos(st.az), sa = Math.sin(st.az), ce = Math.cos(st.el), se = Math.sin(st.el);
      var x = p[0] * ca + p[2] * sa;
      var z = -p[0] * sa + p[2] * ca;
      var y = p[1] * ce - z * se;
      var zz = p[1] * se + z * ce + st.dist;
      if (zz < 0.15) zz = 0.15;
      var s = st.focal * Math.min(W, H) / zz;
      return { x: W / 2 + x * s, y: H / 2 - y * s, z: zz, s: s };
    }
    function push(z, fn) { st.items.push({ z: z, fn: fn }); }
    self.project = project;
    self.begin = function (bg) { st.bg = bg || "#ffffff"; st.items = []; };
    self.end = function () {
      ctx.fillStyle = st.bg; ctx.fillRect(0, 0, W, H);
      st.items.sort(function (a, b) { return b.z - a.z; });
      for (var i = 0; i < st.items.length; i++) st.items[i].fn();
    };
    self.line = function (a, b, color, w, dash) {
      var A = project(a), B = project(b);
      var z = (A.z + B.z) / 2;
      var fog = Math.max(0.35, Math.min(1, 1.6 - (z - st.dist * 0.5) * 0.28));
      push(z, function () {
        ctx.save();
        ctx.globalAlpha = fog;
        ctx.strokeStyle = color; ctx.lineWidth = w || 1.6; ctx.lineCap = "round";
        if (dash) { if (typeof dash === "string") dash = dash.split(/[ ,]+/).map(Number); ctx.setLineDash(dash); }
        ctx.beginPath(); ctx.moveTo(A.x, A.y); ctx.lineTo(B.x, B.y); ctx.stroke();
        ctx.restore();
      });
    };
    self.arrow = function (a, b, color, w, head) {
      var A = project(a), B = project(b);
      var z = (A.z + B.z) / 2;
      var fog = Math.max(0.35, Math.min(1, 1.6 - (z - st.dist * 0.5) * 0.28));
      var h = head || 9;
      push(z, function () {
        var ang = Math.atan2(B.y - A.y, B.x - A.x);
        ctx.save(); ctx.globalAlpha = fog; ctx.strokeStyle = color; ctx.fillStyle = color;
        ctx.lineWidth = w || 2; ctx.lineCap = "round";
        ctx.beginPath(); ctx.moveTo(A.x, A.y); ctx.lineTo(B.x, B.y); ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(B.x, B.y);
        ctx.lineTo(B.x - h * Math.cos(ang - 0.42), B.y - h * Math.sin(ang - 0.42));
        ctx.lineTo(B.x - h * Math.cos(ang + 0.42), B.y - h * Math.sin(ang + 0.42));
        ctx.closePath(); ctx.fill(); ctx.restore();
      });
    };
    self.sphere = function (p, r, color, o) {
      o = o || {};
      var P = project(p);
      var R = Math.max(1.2, r * P.s);
      var fog = Math.max(0.4, Math.min(1, 1.6 - (P.z - st.dist * 0.5) * 0.28));
      push(P.z - r, function () {
        ctx.save();
        ctx.globalAlpha = (o.alpha == null ? 1 : o.alpha) * fog;
        if (o.flat) {
          ctx.fillStyle = color;
          ctx.beginPath(); ctx.arc(P.x, P.y, R, 0, 6.2832); ctx.fill();
        } else {
          var g = ctx.createRadialGradient(P.x - R * 0.35, P.y - R * 0.4, R * 0.1, P.x, P.y, R * 1.05);
          g.addColorStop(0, mix(color, 0.55));
          g.addColorStop(0.55, color);
          g.addColorStop(1, mix(color, -0.45));
          ctx.fillStyle = g;
          ctx.beginPath(); ctx.arc(P.x, P.y, R, 0, 6.2832); ctx.fill();
        }
        if (o.stroke) { ctx.strokeStyle = o.stroke; ctx.lineWidth = o.sw || 1.2; ctx.stroke(); }
        ctx.restore();
      });
    };
    self.poly = function (pts, fill, stroke, alpha, sw) {
      if (!pts || pts.length < 3) return;
      var sp = [], z = 0;
      for (var i = 0; i < pts.length; i++) { var q = project(pts[i]); sp.push(q); z += q.z; }
      z /= pts.length;
      push(z, function () {
        ctx.save();
        ctx.globalAlpha = alpha == null ? 0.5 : alpha;
        ctx.beginPath(); ctx.moveTo(sp[0].x, sp[0].y);
        for (var j = 1; j < sp.length; j++) ctx.lineTo(sp[j].x, sp[j].y);
        ctx.closePath();
        if (fill) { ctx.fillStyle = fill; ctx.fill(); }
        if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = sw || 1.4; ctx.stroke(); }
        ctx.restore();
      });
    };
    self.text = function (p, str, color, size, dx, dy) {
      var P = project(p);
      push(P.z - 0.01, function () {
        ctx.save();
        ctx.font = (size || 12) + "px -apple-system,'PingFang SC','Microsoft YaHei',sans-serif";
        ctx.fillStyle = color || "#312e81";
        ctx.textAlign = "center"; ctx.textBaseline = "middle";
        ctx.fillText(str, P.x + (dx || 0), P.y + (dy || 0));
        ctx.restore();
      });
    };
    self.label = function (x, y, str, color, size, align) { // 2D 覆盖层文字（不参与排序）
      push(-1e9, function () {
        ctx.save();
        ctx.font = (size || 12) + "px -apple-system,'PingFang SC','Microsoft YaHei',sans-serif";
        ctx.fillStyle = color || "#475569"; ctx.textAlign = align || "left"; ctx.textBaseline = "middle";
        ctx.fillText(str, x, y); ctx.restore();
      });
    };
    self.pill = function (x, y, w, h, text, color) { // 2D 读数胶囊
      push(-1e9 - 1, function () {
        ctx.save();
        ctx.fillStyle = "rgba(255,255,255,0.92)"; ctx.strokeStyle = "#d7dbea"; ctx.lineWidth = 1;
        ctx.beginPath();
        var r = 8;
        ctx.moveTo(x + r, y); ctx.lineTo(x + w - r, y); ctx.quadraticCurveTo(x + w, y, x + w, y + r);
        ctx.lineTo(x + w, y + h - r); ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
        ctx.lineTo(x + r, y + h); ctx.quadraticCurveTo(x, y + h, x, y + h - r);
        ctx.lineTo(x, y + r); ctx.quadraticCurveTo(x, y, x + r, y); ctx.closePath();
        ctx.fill(); ctx.stroke();
        ctx.fillStyle = color || "#312e81"; ctx.textAlign = "left"; ctx.textBaseline = "middle";
        ctx.font = "12px -apple-system,'PingFang SC','Microsoft YaHei',sans-serif";
        ctx.fillText(text, x + 10, y + h / 2 + 1);
        ctx.restore();
      });
    };
    self.redraw = function () {
      fit();
      if (st.drawFn) st.drawFn(st.t, 0, self);
    };
    self.onDraw = function (fn) { st.drawFn = fn; self.redraw(); };
    function loop(ts) {
      if (!st.playing) return;
      var dt = Math.min(0.05, st.last ? (ts - st.last) / 1000 : 0.016);
      st.last = ts;
      st.t += dt;
      if (st.autoRotate) st.az += st.autoRotate * dt;
      fit();
      if (st.drawFn) st.drawFn(st.t, dt, self);
      st.raf = global.requestAnimationFrame(loop);
    }
    self.play = function () { if (st.playing) return; st.playing = true; st.last = 0; st.raf = global.requestAnimationFrame(loop); };
    self.pause = function () { st.playing = false; if (st.raf) global.cancelAnimationFrame(st.raf); st.raf = 0; };
    self.toggle = function () { st.playing ? self.pause() : self.play(); };
    self.reset = function () {
      st.az = opts.az == null ? 0.7 : opts.az; st.el = opts.el == null ? 0.32 : opts.el;
      st.dist = opts.dist || 6; st.t = 0; self.redraw();
    };
    self.state = st;
    self.size = function () { return { W: W, H: H }; };
    self.destroy = function () { self.pause(); };

    // 交互：拖拽旋转、滚轮缩放、双击复位
    canvas.style.touchAction = "none";
    canvas.style.cursor = "grab";
    canvas.addEventListener("pointerdown", function (e) {
      st.drag = true; st.px = e.clientX; st.py = e.clientY; canvas.style.cursor = "grabbing";
      if (canvas.setPointerCapture) canvas.setPointerCapture(e.pointerId);
    });
    canvas.addEventListener("pointermove", function (e) {
      if (!st.drag) return;
      var dx = e.clientX - st.px, dy = e.clientY - st.py;
      st.px = e.clientX; st.py = e.clientY;
      st.az -= dx * 0.008;
      st.el = Math.max(-1.45, Math.min(1.45, st.el + dy * 0.008));
      self.redraw();
    });
    var up = function (e) {
      st.drag = false; canvas.style.cursor = "grab";
      if (canvas.releasePointerCapture && e && e.pointerId != null) { try { canvas.releasePointerCapture(e.pointerId); } catch (err) {} }
    };
    canvas.addEventListener("pointerup", up);
    canvas.addEventListener("pointercancel", up);
    canvas.addEventListener("wheel", function (e) {
      e.preventDefault();
      st.dist = Math.max(2.2, Math.min(16, st.dist * Math.exp(e.deltaY * 0.0012)));
      self.redraw();
    }, { passive: false });
    canvas.addEventListener("dblclick", function () { self.reset(); });
    if (global.ResizeObserver) {
      try { new ResizeObserver(function () { self.redraw(); }).observe(canvas); } catch (err) {}
    }
    fit();
    return self;
  }
  K3D.mix = mix; K3D.rgba = rgba;
  global.K3D = K3D;
})(window);
