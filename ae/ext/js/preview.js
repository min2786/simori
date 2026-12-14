/* SIMOri — 썸네일·미리보기 (캔버스). 같은 plan 을 그대로 흉내 낸다 */
(function (root) {
  'use strict';
  var REF_W = 1920; // plan 의 px 는 1920 폭 컴프 기준으로 보고 줄여 그린다

  function ease(e, x) {
    if (e === 'linear') return x;
    if (e === 'in-strong' || e === 'out-fast') return 1 - Math.pow(1 - x, 4);
    return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; // soft
  }
  function mix(a, b, t) {
    if (Array.isArray(a)) return a.map(function (v, i) { return v + (b[i] - v) * t; });
    return a + (b - a) * t;
  }
  // 프레임 f 에서 트랙 값
  function valAt(keys, f) {
    if (!keys.length) return null;
    if (f <= keys[0].t) return keys[0].v;
    for (var i = 0; i < keys.length - 1; i++) {
      var a = keys[i], b = keys[i + 1];
      if (f < b.t) {
        if (a.e === 'hold') return a.v;
        var x = (f - a.t) / Math.max(1e-6, b.t - a.t);
        return mix(a.v, b.v, ease(b.e === 'in-strong' ? 'in-strong' : a.e, x));
      }
    }
    return keys[keys.length - 1].v;
  }
  function stateAt(tracks, f) {
    var s = { op: 1, x: 0, y: 0, sx: 1, sy: 1, r: 0, blur: 0, dblur: 0, dang: 0, wipe: 0, wang: 0, sweep: null };
    (tracks || []).forEach(function (tr) {
      var v = valAt(tr.keys, f); if (v === null) return;
      if (tr.p === 'op') s.op = v / 100;
      else if (tr.p === 'pos' || tr.p === 'pos2') { s.x += v[0]; s.y += v[1]; }
      else if (tr.p === 'sc') { s.sx = v[0] / 100; s.sy = v[1] / 100; }
      else if (tr.p === 'rot') s.r = v;
      else if (tr.p === 'blur') s.blur = v;
      else if (tr.p === 'dblur') { s.dblur = v; s.dang = tr.angle; }
      else if (tr.p === 'wipe') { s.wipe = v; s.wang = tr.angle; }
      else if (tr.p === 'sweep') s.sweep = v;
    });
    return s;
  }

  function rr(ctx, x, y, w, h, r) {
    ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
  }
  // 레이어 하나(카드) 그리기
  function drawLayer(ctx, W, H, s, look) {
    var k = W / REF_W * 2.2; // 미리보기에서는 움직임을 조금 크게
    var cw = W * 0.42, ch = H * 0.36;
    ctx.save();
    ctx.globalAlpha = Math.max(0, Math.min(1, s.op));
    ctx.translate(W / 2 + s.x * k, H / 2 + s.y * k);
    ctx.rotate(s.r * Math.PI / 180);
    ctx.scale(s.sx, s.sy);
    var b = s.blur * k * 0.5 + s.dblur * k * 0.12;
    if (b > 0.2) ctx.filter = 'blur(' + b.toFixed(1) + 'px)';
    if (s.wipe > 0) {
      var c = s.wipe / 100, ang = (s.wang || 0) * Math.PI / 180;
      ctx.save(); ctx.rotate(ang); ctx.beginPath(); ctx.rect(-W, -H + c * 2 * H, 2 * W, 2 * H); ctx.restore(); ctx.clip();
    }
    var g = ctx.createLinearGradient(-cw / 2, -ch / 2, cw / 2, ch / 2);
    if (look === 'B') { g.addColorStop(0, '#5b6b8a'); g.addColorStop(1, '#3d4a63'); }
    else { g.addColorStop(0, '#c9e24a'); g.addColorStop(1, '#e8e43a'); }
    ctx.fillStyle = g; rr(ctx, -cw / 2, -ch / 2, cw, ch, ch * 0.18); ctx.fill();
    ctx.fillStyle = look === 'B' ? '#e8ecf3' : '#232323';
    ctx.font = '600 ' + Math.round(ch * 0.42) + 'px SairaSID, Segoe UI, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(look === 'B' ? 'B' : (look === 'A' ? 'A' : 'SID'), 0, 2);
    if (s.sweep !== null) {
      var sx = -cw / 2 + cw * s.sweep;
      var sg = ctx.createLinearGradient(sx - cw * 0.15, 0, sx + cw * 0.15, 0);
      sg.addColorStop(0, 'rgba(255,255,255,0)'); sg.addColorStop(0.5, 'rgba(255,255,255,0.85)'); sg.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.globalCompositeOperation = 'source-atop'; ctx.fillStyle = sg; ctx.fillRect(-cw / 2, -ch / 2, cw, ch);
    }
    ctx.restore();
    if (s.dblur > 2) { // 방향 블러 잔상
      ctx.save(); ctx.globalAlpha = Math.min(0.35, s.dblur / 400) * Math.max(0, Math.min(1, s.op));
      var horiz = s.dang === 90, n = 4;
      for (var i = 1; i <= n; i++) {
        var d = s.dblur * k * 0.08 * i;
        ctx.fillStyle = look === 'B' ? '#4b5a78' : '#c9e24a';
        ctx.fillRect(W / 2 + s.x * k - cw / 2 * s.sx + (horiz ? d : 0), H / 2 + s.y * k - ch / 2 * s.sy + (horiz ? 0 : d), cw * s.sx, ch * s.sy);
      }
      ctx.restore();
    }
  }

  // 글자 프리셋: "SIMOri" 를 한 글자씩
  function drawText(ctx, W, H, tx, f) {
    var word = 'SIMOri', n = word.length, prog = valAt(tx.keys, f), fr = tx.from, k = W / REF_W * 2.2;
    var size = Math.round(H * 0.3);
    ctx.font = '600 ' + size + 'px SairaSID, Segoe UI, sans-serif';
    ctx.textBaseline = 'middle'; ctx.textAlign = 'center';
    var widths = word.split('').map(function (c) { return ctx.measureText(c).width; });
    var total = widths.reduce(function (a, b) { return a + b; }, 0), x = W / 2 - total / 2;
    for (var i = 0; i < n; i++) {
      var pos = (i + 0.5) / n * 100;
      // a = 1 이면 처음(from) 상태, 0 이면 원래 글자
      var a = tx.sel === 'end' ? (prog - pos) / 20 + 0.5 : (pos - prog) / 20 + 0.5;
      a = Math.max(0, Math.min(1, a));
      var cx = x + widths[i] / 2;
      ctx.save();
      var op = fr.op !== undefined ? 1 + (fr.op / 100 - 1) * a : 1;
      ctx.globalAlpha = Math.max(0, op);
      ctx.translate(cx + (fr.pos ? fr.pos[0] * k * a : 0), H / 2 + (fr.pos ? fr.pos[1] * k * a : 0));
      if (fr.rot !== undefined) ctx.rotate(fr.rot * a * Math.PI / 180);
      if (fr.sc !== undefined) { var sc = 1 + (fr.sc / 100 - 1) * a; ctx.scale(sc, sc); }
      if (fr.blur) ctx.filter = 'blur(' + (fr.blur * a * 0.4).toFixed(1) + 'px)';
      ctx.fillStyle = '#c9e24a'; ctx.fillText(word[i], 0, 0);
      ctx.restore();
      x += widths[i];
    }
  }

  /* 한 장면 그리기. t = 재생 시간(초, 루프 안에서), still = 멈춘 장면 */
  function render(canvas, preset, plan, t, still) {
    var ctx = canvas.getContext('2d'), W = canvas.width, H = canvas.height;
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.filter = 'none'; ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
    var fps = 30, len = plan.len, part = plan.parts[0];
    var cycle = info(plan).cycle, tt = still ? info(plan).still : (t % cycle);
    var f = tt * fps;
    if (plan.kind === 'loop') {
      var d = preset.pv ? preset.pv(tt + 0.5, Number((part.expr.code.match(/a=([\d.]+)/) || [0, preset.A])[1])) : {};
      drawLayer(ctx, W, H, { op: d.o === undefined ? 1 : d.o, x: d.x || 0, y: d.y || 0, sx: d.s || 1, sy: d.s || 1, r: d.r || 0, blur: 0, dblur: 0, wipe: 0, sweep: null }, 'L');
      return;
    }
    if (plan.kind === 'text') {
      var tx = part.text, lf = tx.sel === 'end' ? f - 8 : f - 6;
      drawText(ctx, W, H, tx, Math.max(0, lf));
      return;
    }
    if (plan.kind === 'trans') {
      // 0..len: 앞 레이어 끝, len..2len: 뒤 레이어 시작
      var lf2 = f - 8;
      if (lf2 < len) drawLayer(ctx, W, H, stateAt(plan.parts[0].tracks, Math.max(0, lf2)), 'A');
      else drawLayer(ctx, W, H, stateAt(plan.parts[1].tracks, lf2 - len), 'B');
      return;
    }
    var lf3 = plan.kind === 'out' ? f - 10 : f - 6;
    drawLayer(ctx, W, H, stateAt(part.tracks, Math.max(0, lf3)), 'L');
  }
  function info(plan) {
    var len = plan.len / 30;
    if (plan.kind === 'loop') return { cycle: 4, still: 0.3 };
    // still: 멈춘 썸네일에 보일 장면 (특징이 드러나는 중간 동작)
    if (plan.kind === 'trans') return { cycle: len * 2 + 0.9, still: 8 / 30 + len * 1.4 };
    if (plan.kind === 'out') return { cycle: len + 1.1, still: 10 / 30 + len * 0.45 };
    if (plan.kind === 'text') return { cycle: len + 1.2, still: plan.parts[0].text.sel === 'end' ? 8 / 30 + len * 0.5 : 6 / 30 + len * 0.6 };
    if (plan.kind === 'emph') return { cycle: len + 1.0, still: 6 / 30 + len * 0.35 };
    return { cycle: len + 1.0, still: 6 / 30 + len * 0.6 };
  }

  root.SIMOriPreview = { render: render, info: info, stateAt: stateAt, valAt: valAt };
})(typeof window !== 'undefined' ? window : this);
