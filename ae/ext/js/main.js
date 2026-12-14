/* SIMOri for After Effects — 패널 */
(function () {
  'use strict';
  var VERSION = '0.1.0';
  var P = window.SIMOriPresets, V = window.SIMOriPreview, S = window.SIMOriStore, U = window.SIMOriUpdater;
  var Log = S.Log, settings = S.Settings.load();
  var $ = function (id) { return document.getElementById(id); };
  var inCEP = !!(window.__adobe_cep__);
  var cs = inCEP ? new CSInterface() : null;

  // ---------- ExtendScript 호출
  function jsx(fn) {
    var args = Array.prototype.slice.call(arguments, 1).map(function (a) { return JSON.stringify(String(a)); });
    var code = fn + '(' + args.join(',') + ')';
    return new Promise(function (ok) {
      if (!cs) return ok(mockJsx(fn, args));
      cs.evalScript(code, function (r) {
        if (r === 'EvalScript error.' || r === undefined) return ok({ ok: false, error: 'ExtendScript 오류 (' + fn + ')' });
        try { ok(JSON.parse(r)); } catch (e) { ok({ ok: false, error: String(r).slice(0, 200) }); }
      });
    });
  }
  // 브라우저에서 화면만 볼 때 쓰는 가짜 응답
  var mockApplied = [];
  function mockJsx(fn, args) {
    if (fn === 'SIMOri_info') return { ok: true, rendering: false, comp: { n: 'Main_16x9', fps: 30 }, sel: [{ i: 1, n: 'Title' }, { i: 2, n: 'Sub' }] };
    if (fn === 'SIMOri_apply') { var p = JSON.parse(JSON.parse(args[0])); var u = 'm' + Math.random().toString(36).slice(2, 6); mockApplied.push({ u: u, id: p.id, n: p.name, k: p.kind, t0: 1, o: p.opts, li: 1, ln: 'Title' }); return { ok: true, uid: u, comp: 'Main_16x9', done: [{ li: 1, ln: 'Title' }, { li: 2, ln: 'Sub' }], warn: [] }; }
    if (fn === 'SIMOri_listApplied') return { ok: true, comp: 'Main_16x9', fps: 30, items: mockApplied };
    if (fn === 'SIMOri_remove') { var id = JSON.parse(args[0]); mockApplied = mockApplied.filter(function (x) { return x.u !== id; }); return { ok: true, removed: 1 }; }
    if (fn === 'SIMOri_reapply') return { ok: true, done: [{ li: 1, ln: 'Title' }], warn: [] };
    return { ok: true, ae: '26.0', json: true };
  }

  function loadHost() {
    if (!cs) return Promise.resolve();
    var dir = cs.getSystemPath(SystemPath.EXTENSION).replace(/\\/g, '/');
    return new Promise(function (ok) {
      cs.evalScript('$.evalFile("' + dir + '/jsx/json2.js");$.evalFile("' + dir + '/jsx/host.jsx");"ok"', function () { ok(); });
    });
  }

  // ---------- 상태
  var st = {
    view: 'browse', cat: 'trend', media: 'all', q: '', sel: null, opts: null, reUid: null, libIdx: null,
    info: { sel: [] }, rendering: false, latest: null, logf: 'all'
  };
  var byId = {}; P.LIST.forEach(function (p) { byId[p.id] = p; });

  function usesDir(p) {
    if (p.kind === 'text') return !!(p.from && p.from.pos);
    var tr = p.t || (p.out || []).concat(p.inn || []);
    return tr.some(function (t) { return t.p === 'pos' || t.p === 'dblur' || t.p === 'wipe'; });
  }
  function usesFeel(p) { return !(p.ease === 'hold' || p.ease === 'linear' || p.kind === 'loop' || p.kind === 'text'); }
  function defDir(p) {
    var tr = p.t || [];
    if (p.kind === 'trans' || tr.some(function (t) { return t.p === 'dblur'; }) || /slide|swing|whip/.test(p.id)) return 'left';
    return 'up';
  }
  function defaults(p) { return { len: p.len, amt: 70, dir: defDir(p), feel: p.feel || 'soft', delay: 0, stagger: 0, mblur: false, center: true }; }
  function thumbPlan(p, o) { return P.makePlan(p, o || defaults(p)); }

  // ---------- 카테고리
  var MEDIA = [['all', '전체'], ['방송', '방송'], ['광고', '광고'], ['영화', '영화'], ['숏폼', '숏폼'], ['공통', '공통']];
  function countOf(cat) { return P.LIST.filter(function (p) { return cat === 'trend' ? p.trend : p.cat === cat; }).length; }
  function renderCats() {
    var h = [];
    h.push('<button data-cat="fav"' + (st.cat === 'fav' ? ' class="on"' : '') + '><span>★ 즐겨찾기</span><span class="n">' + settings.favs.length + '</span></button>');
    h.push('<button data-cat="recent"' + (st.cat === 'recent' ? ' class="on"' : '') + '><span>최근 사용</span><span class="n">' + settings.recent.length + '</span></button>');
    h.push('<hr>');
    var lastGrp = null;
    P.CATS.forEach(function (c) {
      if (c.group && c.group !== lastGrp && !c.off) { h.push('<div class="grp">' + c.group + '</div>'); lastGrp = c.group; }
      if (c.off) {
        if (lastGrp !== 'off') { h.push('<div class="grp">다음 버전</div>'); lastGrp = 'off'; }
        h.push('<button disabled title="' + c.off + '"><span>' + c.name + '</span><span class="n">' + c.off + '</span></button>');
      } else h.push('<button data-cat="' + c.id + '"' + (st.cat === c.id ? ' class="on"' : '') + '><span>' + c.name + '</span><span class="n">' + countOf(c.id) + '</span></button>');
    });
    $('cats').innerHTML = h.join('');
  }
  function catName(id) {
    if (id === 'fav') return '즐겨찾기'; if (id === 'recent') return '최근 사용';
    var c = P.CATS.filter(function (x) { return x.id === id; })[0]; return c ? c.name : '';
  }
  function renderMedia() {
    $('media').innerHTML = MEDIA.map(function (m) { return '<button data-m="' + m[0] + '"' + (st.media === m[0] ? ' class="on"' : '') + '>' + m[1] + '</button>'; }).join('');
  }

  // ---------- 그리드
  var cards = [], hoverCard = null;
  function listFor() {
    if (st.view === 'lib') return settings.lib.map(function (l, i) { return { p: byId[l.id], o: l.o, lib: i, name: l.name }; }).filter(function (x) { return x.p; });
    var arr;
    if (st.q) {
      var q = st.q.toLowerCase();
      arr = P.LIST.filter(function (p) { return p.name.toLowerCase().indexOf(q) >= 0 || p.id.indexOf(q) >= 0; });
    } else if (st.cat === 'fav') arr = settings.favs.map(function (id) { return byId[id]; }).filter(Boolean);
    else if (st.cat === 'recent') arr = settings.recent.map(function (id) { return byId[id]; }).filter(Boolean);
    else arr = P.LIST.filter(function (p) { return st.cat === 'trend' ? p.trend : p.cat === st.cat; });
    if (st.media !== 'all') arr = arr.filter(function (p) { return (p.media || []).indexOf(st.media) >= 0; });
    return arr.map(function (p) { return { p: p }; });
  }
  function renderGrid() {
    var items = listFor();
    $('catTitle').textContent = st.view === 'lib' ? '내 라이브러리' : (st.q ? '검색: ' + st.q : catName(st.cat));
    $('media').hidden = st.view === 'lib';
    var g = $('grid'); g.innerHTML = ''; cards = [];
    $('gridEmpty').hidden = items.length > 0;
    if (!items.length && st.view === 'lib') $('gridEmpty').textContent = '아직 저장한 설정이 없습니다. 오른쪽 상세 옵션에서 "내 라이브러리에 저장"을 누르세요.';
    else $('gridEmpty').textContent = '해당하는 프리셋이 없습니다.';
    items.forEach(function (it) {
      var p = it.p, b = document.createElement('div');
      b.className = 'card-p' + (st.sel === p.id && (st.view !== 'lib' || st.libIdx === it.lib) ? ' sel' : '');
      b.tabIndex = 0; b.setAttribute('role', 'button');
      var fav = settings.favs.indexOf(p.id) >= 0;
      b.innerHTML = '<canvas width="336" height="189"></canvas><div class="meta"><span class="nm" title="' + (it.name || p.name) + '">' + (it.name || p.name) + '</span>' +
        (it.lib !== undefined ? '<button class="star on" data-del="' + it.lib + '" title="라이브러리에서 빼기">×</button>' : '<button class="star' + (fav ? ' on' : '') + '" title="즐겨찾기">★</button>') + '</div>';
      var cv = b.querySelector('canvas'), plan = thumbPlan(p, it.o ? Object.assign(defaults(p), it.o) : null);
      var c = { el: b, cv: cv, p: p, plan: plan, t0: 0 };
      cards.push(c);
      V.render(cv, p, plan, 0, true);
      b.addEventListener('mouseenter', function () { hoverCard = c; c.t0 = performance.now(); });
      b.addEventListener('mouseleave', function () { if (hoverCard === c) hoverCard = null; V.render(cv, p, plan, 0, true); });
      b.addEventListener('click', function (e) {
        var star = e.target.closest('.star');
        if (star) { e.stopPropagation(); if (star.dataset.del !== undefined) { settings.lib.splice(+star.dataset.del, 1); save(); renderGrid(); } else toggleFav(p.id, star); return; }
        select(p.id, it.o, it.lib);
      });
      b.addEventListener('dblclick', function (e) { if (e.target.closest('.star')) return; select(p.id, it.o, it.lib); apply(); });
      g.appendChild(b);
    });
  }
  function toggleFav(id, el) {
    var i = settings.favs.indexOf(id);
    if (i >= 0) settings.favs.splice(i, 1); else settings.favs.unshift(id);
    el.classList.toggle('on', i < 0); save(); renderCats();
    if (st.cat === 'fav') renderGrid();
  }

  // ---------- 인스펙터
  function select(id, o, libIdx) {
    var p = byId[id]; if (!p) return;
    st.sel = id; st.libIdx = libIdx === undefined ? null : libIdx;
    var saved = (settings.ui.opts || {})[id];
    st.opts = Object.assign(defaults(p), saved || {}, o || {});
    st.reUid = null;
    cards.forEach(function (c) { c.el.classList.toggle('sel', c.p.id === id); });
    syncInsp();
  }
  function syncInsp() {
    var p = byId[st.sel];
    $('applyBtn').disabled = !p;
    if (!p) { $('inspName').textContent = '프리셋을 고르세요'; $('inspSub').textContent = '왼쪽 목록에서 고르거나 검색하세요'; return; }
    var o = st.opts;
    $('inspMode').textContent = st.reUid ? '다시 조절 중' : '선택한 프리셋';
    $('inspName').textContent = p.name;
    var n = (st.info.sel || []).length;
    var need = p.kind === 'trans' ? ' · 레이어 2개 이상 필요' : p.kind === 'text' ? ' · 텍스트 레이어 전용' : '';
    $('inspSub').textContent = catName(p.cat) + ' · ' + (st.info.comp ? '선택 레이어 ' + n + '개' : '컴프를 여세요') + need;
    $('len').value = o.len; $('lenV').textContent = o.len + 'f';
    $('amt').value = o.amt; $('amtV').textContent = o.amt + '%';
    $('len').previousElementSibling.firstChild.textContent = p.kind === 'loop' ? '속도 (작을수록 빠름)' : '길이';
    $('dirBox').classList.toggle('dis', !usesDir(p));
    $('feelBox').classList.toggle('dis', !usesFeel(p));
    [].forEach.call($('dir').children, function (b) { b.classList.toggle('on', b.dataset.v === o.dir); });
    [].forEach.call($('feel').children, function (b) { b.classList.toggle('on', b.dataset.v === o.feel); });
    $('delay').value = o.delay; $('stagger').value = o.stagger; $('mblur').checked = !!o.mblur; $('center').checked = o.center !== false;
    $('applyBtn').textContent = st.reUid ? '다시 적용 (값 바꾸기)' : (p.kind === 'trans' ? '선택한 두 레이어에 적용' : '선택 레이어에 적용');
    $('reBox').hidden = !st.reUid;
    inspPlan = P.makePlan(p, o); inspT0 = performance.now();
  }
  function setOpt(k, v) {
    if (!st.sel) return;
    st.opts[k] = v;
    settings.ui.opts = settings.ui.opts || {};
    var keep = {}; ['len', 'amt', 'dir', 'feel', 'delay', 'stagger', 'mblur', 'center'].forEach(function (x) { keep[x] = st.opts[x]; });
    settings.ui.opts[st.sel] = keep; saveSoon();
    syncInsp();
  }

  // ---------- 적용
  function where(r) {
    var ls = (r.done || []).map(function (d) { return d.ln; });
    var uniq = ls.filter(function (x, i) { return ls.indexOf(x) === i; });
    return (r.comp || '') + ' › ' + uniq.slice(0, 4).join(', ') + (uniq.length > 4 ? ' 외 ' + (uniq.length - 4) : '');
  }
  function apply() {
    var p = byId[st.sel]; if (!p) return;
    var plan = P.makePlan(p, st.opts), desc = ' (길이 ' + st.opts.len + 'f, 강도 ' + st.opts.amt + '%)';
    var pr = st.reUid ? jsx('SIMOri_reapply', st.reUid, JSON.stringify(plan)) : jsx('SIMOri_apply', JSON.stringify(plan));
    $('applyBtn').disabled = true;
    pr.then(function (r) {
      $('applyBtn').disabled = false;
      if (!r.ok) { Log.add('err', p.name + ': ' + r.error, r.comp || ''); toast(r.error, true); return; }
      Log.add('apply', p.name + (st.reUid ? ' 다시 적용' : ' 적용') + desc, where(r));
      (r.warn || []).forEach(function (w) { Log.add('warn', w, r.comp || ''); });
      toast(p.name + (st.reUid ? ' 다시 적용했습니다' : ' 적용했습니다') + ((r.warn || []).length ? ' · 경고 ' + r.warn.length + '건은 로그 확인' : ''));
      settings.recent = [p.id].concat(settings.recent.filter(function (x) { return x !== p.id; })).slice(0, 30);
      save(); renderCats(); refreshApplied();
    });
  }
  function removeRe() {
    if (!st.reUid) return;
    var u = st.reUid, nm = byId[st.sel] ? byId[st.sel].name : '';
    jsx('SIMOri_remove', u).then(function (r) {
      if (!r.ok) { Log.add('err', '지우기 실패: ' + r.error); toast(r.error, true); return; }
      Log.add('apply', nm + ' 지움 (레이어 ' + r.removed + '개)', '');
      st.reUid = null; syncInsp(); refreshApplied(); toast('지웠습니다');
    });
  }

  // ---------- 적용됨
  var appliedItems = [];
  function tc(sec, fps) { var f = Math.round(sec * fps), s = Math.floor(f / fps), m = Math.floor(s / 60); return m + ':' + ('0' + (s % 60)).slice(-2) + ':' + ('0' + (f % fps)).slice(-2); }
  function refreshApplied() {
    return jsx('SIMOri_listApplied').then(function (r) {
      if (!r.ok) return;
      var groups = {}, order = [];
      (r.items || []).forEach(function (it) { if (!groups[it.u]) { groups[it.u] = { u: it.u, id: it.id, n: it.n, k: it.k, o: it.o, t0: it.t0, layers: [] }; order.push(it.u); } groups[it.u].layers.push(it.ln); });
      appliedItems = order.map(function (u) { return groups[u]; });
      $('appliedCount').textContent = appliedItems.length ? appliedItems.length : '';
      $('appliedComp').textContent = r.comp ? r.comp : '열린 컴프가 없습니다';
      var KN = { in: '등장', out: '퇴장', emph: '강조', loop: '반복', text: '글자', trans: '트랜지션' };
      $('appliedList').innerHTML = appliedItems.length ? appliedItems.map(function (g, i) {
        return '<div class="it" data-i="' + i + '"><span>' + g.n + '</span><span class="x">' + g.layers.join(', ') + '</span><span class="x">' + (KN[g.k] || g.k) + '</span><span class="x">' + tc(g.t0, r.fps || 30) + '</span></div>';
      }).join('') : '<p class="hint" style="padding:10px">이 컴프에는 아직 시모리로 적용한 것이 없습니다.</p>';
    });
  }
  function openApplied(i) {
    var g = appliedItems[i]; if (!g || !byId[g.id]) return;
    jsx('SIMOri_selectUid', g.u);
    st.reUid = g.u; select(g.id, g.o); st.reUid = g.u; syncInsp();
    setView('browse');
  }

  // ---------- 로그
  var KIND = { apply: '적용', warn: '경고', err: '오류', upd: '업데이트', info: '정보' };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function renderLogFilter() {
    $('logFilter').innerHTML = [['all', '전체'], ['apply', '적용'], ['warn', '경고'], ['err', '오류'], ['upd', '업데이트']].map(function (f) {
      return '<button data-f="' + f[0] + '"' + (st.logf === f[0] ? ' class="on"' : '') + '>' + f[1] + '</button>';
    }).join('');
  }
  function renderLog() {
    var arr = Log.items.filter(function (i) { return st.logf === 'all' || i.kind === st.logf || (st.logf === 'upd' && i.kind === 'info'); }).slice(-500).reverse();
    $('logList').innerHTML = arr.map(function (i) {
      return '<div class="ln"><span class="tm">' + esc(i.time) + '</span><span class="kd ' + esc(i.kind) + '">' + (KIND[i.kind] || esc(i.kind)) + '</span><span title="' + esc(i.msg) + '">' + esc(i.msg) + '</span><span class="wh" title="' + esc(i.where) + '">' + esc(i.where || '—') + '</span></div>';
    }).join('') || '<p class="hint" style="padding:10px">오늘 기록이 없습니다.</p>';
  }
  Log.listeners.push(function (it) { $('footMsg').textContent = it.msg; if (st.view === 'log') renderLog(); });
  function copyText(t) {
    var ta = document.createElement('textarea'); ta.value = t; document.body.appendChild(ta); ta.select();
    try { document.execCommand('copy'); } catch (e) {} ta.remove();
  }
  function openFolder(dir) {
    if (!S.hasNode) return toast(dir || '브라우저 미리보기에서는 열 수 없습니다');
    var fs = require('fs'); fs.mkdirSync(dir, { recursive: true });
    var cp = require('child_process');
    if (process.platform === 'win32') cp.exec('explorer "' + dir + '"'); else cp.exec('open "' + dir + '"');
  }

  // ---------- 업데이트
  function renderUpdate() {
    var L = st.latest;
    $('setAuto').checked = settings.auto; $('setPack').checked = settings.pack;
    [].forEach.call(document.querySelectorAll('input[name=when]'), function (r) { r.checked = r.value === settings.when; r.disabled = false; });
    if (!L) { $('updTitle').textContent = '현재 ' + VERSION + ' · 업데이트 확인 전'; $('updSub').textContent = ''; $('updNotes').innerHTML = ''; $('updNow').disabled = true; $('updDot').classList.remove('on'); }
    else if (L.error) { $('updTitle').textContent = '확인 실패'; $('updSub').textContent = L.error; $('updNotes').innerHTML = ''; $('updNow').disabled = true; }
    else if (L.newer) {
      $('updDot').classList.add('on');
      $('updTitle').textContent = '새 버전 ' + L.version + ' 사용 가능';
      $('updSub').textContent = '현재 ' + VERSION + (U.staged(L.version) ? ' · 받아 둠 (설치 대기)' : '');
      $('updNotes').innerHTML = L.notes.map(function (n) { return '<li>' + esc(n) + '</li>'; }).join('');
      $('updNow').disabled = false;
    } else { $('updDot').classList.remove('on'); $('updTitle').textContent = '최신 버전입니다 (' + VERSION + ')'; $('updSub').textContent = '마지막 확인 ' + (settings.lastCheck || '-'); $('updNotes').innerHTML = ''; $('updNow').disabled = true; }
    $('updHist').innerHTML = settings.history.slice().reverse().map(function (h) {
      return '<div class="h"><span>' + esc(h.v) + '</span><span>' + esc(h.date) + '</span><span>' + esc(h.how) + '</span><span title="' + esc(h.note || '') + '">' + esc(h.note || '') + '</span></div>';
    }).join('') || '<p class="hint">아직 기록이 없습니다.</p>';
    var nb = L && L.newer;
    $('footUpd').hidden = !nb; if (nb) $('footUpd').textContent = '업데이트 ' + L.version;
  }
  function checkUpdate(manual) {
    return U.check().then(function (L) {
      st.latest = L; settings.lastCheck = S.today(); save();
      if (L.newer) Log.add('upd', '업데이트 확인: ' + L.version + ' 사용 가능');
      else if (manual) Log.add('upd', '업데이트 확인: 최신 버전 (' + VERSION + ')');
      renderUpdate();
      if (L.newer && settings.auto && !U.staged(L.version)) {
        return U.download(L.version).then(function () {
          settings.staged = L.version; save();
          Log.add('upd', L.version + ' 받음 — 다음에 패널을 열 때 설치합니다'); renderUpdate();
        }).catch(function (e) { Log.add('err', '업데이트 받기 실패: ' + e.message); });
      }
    }).catch(function (e) {
      st.latest = { error: e.message }; if (manual) Log.add('err', '업데이트 확인 실패: ' + e.message); renderUpdate();
    });
  }
  function isRendering() { return jsx('SIMOri_info').then(function (r) { return !!r.rendering; }); }
  function installNow(ver, how) {
    return isRendering().then(function (busy) {
      if (busy) { settings.staged = ver; save(); Log.add('upd', '렌더 중이라 설치를 미룸 — 렌더가 끝난 뒤 다시 엽니다'); toast('렌더 중에는 설치하지 않습니다. 받아 둔 파일은 다음에 설치합니다.'); return false; }
      var n = U.install(ver);
      var note = st.latest && st.latest.version === ver ? (st.latest.notes || [])[0] || '' : '';
      settings.history.push({ v: ver, date: S.today(), how: how, note: note }); settings.staged = null; save();
      Log.add('upd', VERSION + ' → ' + ver + ' 설치 (' + how + ', 파일 ' + n + '개)');
      return true;
    });
  }
  function updateNow() {
    var L = st.latest; if (!L || !L.newer) return;
    $('updNow').disabled = true; $('updBar').hidden = false;
    var bar = $('updBar').firstElementChild;
    var p = U.staged(L.version) ? Promise.resolve() : U.download(L.version, function (x) { bar.style.width = Math.round(x * 100) + '%'; });
    p.then(function () { bar.style.width = '100%'; return installNow(L.version, '수동'); }).then(function (done) {
      if (done) { toast(L.version + ' 설치 완료. 패널을 다시 불러옵니다.'); setTimeout(function () { location.reload(); }, 1200); }
    }).catch(function (e) { Log.add('err', '업데이트 실패: ' + e.message); toast('업데이트 실패: ' + e.message, true); $('updNow').disabled = false; });
  }
  // 시작할 때: 받아 둔 새 버전이 있으면 설치
  function startupInstall() {
    var v = settings.staged;
    if (!v || U.cmp(v, VERSION) <= 0 || !U.staged(v)) { if (v && U.cmp(v, VERSION) <= 0) { settings.staged = null; save(); } return Promise.resolve(false); }
    return installNow(v, '자동').then(function (done) { if (done && !sessionStorage.getItem('simori_reloaded')) { sessionStorage.setItem('simori_reloaded', '1'); location.reload(); } return done; })
      .catch(function (e) { Log.add('err', '자동 설치 실패: ' + e.message); return false; });
  }

  // ---------- 화면 전환·공통
  function setView(v) {
    st.view = v;
    [].forEach.call($('tabs').children, function (b) { b.classList.toggle('on', b.dataset.view === v); });
    $('v-browse').hidden = !(v === 'browse' || v === 'lib');
    $('v-applied').hidden = v !== 'applied'; $('v-log').hidden = v !== 'log'; $('v-update').hidden = v !== 'update';
    if (v === 'browse' || v === 'lib') { $('cats').hidden = v === 'lib'; renderGrid(); }
    if (v === 'applied') refreshApplied();
    if (v === 'log') { renderLogFilter(); renderLog(); }
    if (v === 'update') renderUpdate();
  }
  var toastT;
  function toast(m, err) { var t = $('toast'); t.textContent = m; t.className = 'toast' + (err ? ' err' : ''); t.hidden = false; clearTimeout(toastT); toastT = setTimeout(function () { t.hidden = true; }, err ? 5000 : 2600); }
  function save() { S.Settings.save(settings); }
  var saveT; function saveSoon() { clearTimeout(saveT); saveT = setTimeout(save, 400); }

  // ---------- 애니메이션 (마우스 올린 카드 + 인스펙터만)
  var inspPlan = null, inspT0 = 0;
  function frame(now) {
    if (hoverCard) V.render(hoverCard.cv, hoverCard.p, hoverCard.plan, (now - hoverCard.t0) / 1000, false);
    if (inspPlan && st.sel && !$('v-browse').hidden) V.render($('inspCanvas'), byId[st.sel], inspPlan, (now - inspT0) / 1000, false);
    requestAnimationFrame(frame);
  }

  // ---------- 테마 (AE 밝기 설정을 따라감)
  function applyTheme() {
    if (!cs) return;
    try {
      var c = cs.getHostEnvironment().appSkinInfo.panelBackgroundColor.color;
      var hex = function (v) { v = Math.max(0, Math.min(255, Math.round(v))); return ('0' + v.toString(16)).slice(-2); };
      var rgb = function (d) { return '#' + hex(c.red + d) + hex(c.green + d) + hex(c.blue + d); };
      var r = document.documentElement.style;
      r.setProperty('--bg', rgb(0)); r.setProperty('--card', rgb(8)); r.setProperty('--field', rgb(-8)); r.setProperty('--btn', rgb(23)); r.setProperty('--line', rgb(-9));
      if (c.red > 150) { r.setProperty('--tx', '#1e1e1e'); r.setProperty('--tx2', '#444'); r.setProperty('--tx3', '#555'); r.setProperty('--tx-hi', '#000'); }
    } catch (e) {}
  }

  // ---------- 이벤트
  function bind() {
    $('tabs').addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) setView(b.dataset.view); });
    $('cats').addEventListener('click', function (e) { var b = e.target.closest('button[data-cat]'); if (!b) return; st.cat = b.dataset.cat; st.q = ''; $('q').value = ''; renderCats(); renderGrid(); });
    $('media').addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; st.media = b.dataset.m; renderMedia(); renderGrid(); });
    $('q').addEventListener('input', function () { st.q = this.value.trim(); if (st.view !== 'browse') setView('browse'); renderGrid(); });
    $('len').addEventListener('input', function () { setOpt('len', +this.value); });
    $('amt').addEventListener('input', function () { setOpt('amt', +this.value); });
    $('dir').addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) setOpt('dir', b.dataset.v); });
    $('feel').addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) setOpt('feel', b.dataset.v); });
    $('delay').addEventListener('change', function () { setOpt('delay', Math.max(0, +this.value || 0)); });
    $('stagger').addEventListener('change', function () { setOpt('stagger', Math.max(0, +this.value || 0)); });
    $('mblur').addEventListener('change', function () { setOpt('mblur', this.checked); });
    $('center').addEventListener('change', function () { setOpt('center', this.checked); });
    $('detailBtn').addEventListener('click', function () { var d = $('detail'); d.hidden = !d.hidden; this.lastElementChild.textContent = d.hidden ? '+' : '−'; });
    $('saveLib').addEventListener('click', function () {
      var p = byId[st.sel]; if (!p) return;
      var nm = p.name + ' · ' + st.opts.len + 'f ' + st.opts.amt + '%';
      settings.lib.unshift({ name: nm, id: p.id, o: JSON.parse(JSON.stringify(st.opts)) }); save();
      Log.add('info', '내 라이브러리에 저장: ' + nm); toast('내 라이브러리에 저장했습니다');
    });
    $('applyBtn').addEventListener('click', apply);
    $('removeBtn').addEventListener('click', removeRe);
    $('cancelRe').addEventListener('click', function () { st.reUid = null; syncInsp(); });
    $('appliedRefresh').addEventListener('click', refreshApplied);
    $('appliedList').addEventListener('click', function (e) { var r = e.target.closest('.it'); if (r) openApplied(+r.dataset.i); });
    $('logFilter').addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; st.logf = b.dataset.f; renderLogFilter(); renderLog(); });
    $('logCopy').addEventListener('click', function () { copyText(Log.text()); toast('로그를 복사했습니다'); });
    $('logOpen').addEventListener('click', function () { openFolder(Log.dir()); });
    $('logClear').addEventListener('click', function () { Log.clear(); renderLog(); });
    $('updCheck').addEventListener('click', function () { checkUpdate(true); });
    $('updNow').addEventListener('click', updateNow);
    $('updLater').addEventListener('click', function () { setView('browse'); });
    $('footUpd').addEventListener('click', function () { setView('update'); });
    $('setAuto').addEventListener('change', function () { settings.auto = this.checked; save(); Log.add('info', '자동 업데이트 ' + (this.checked ? '켬' : '끔')); });
    $('setPack').addEventListener('change', function () { settings.pack = this.checked; save(); });
    [].forEach.call(document.querySelectorAll('input[name=when]'), function (r) { r.addEventListener('change', function () { settings.when = this.value; save(); }); });
    if (cs) cs.addEventListener(CSInterface.THEME_COLOR_CHANGED_EVENT, applyTheme);
  }

  // 선택 레이어 정보 (1.5초마다, 패널이 보일 때만)
  function poll() {
    if (document.hidden) return;
    jsx('SIMOri_info').then(function (r) {
      if (!r || !r.ok) return;
      var key = JSON.stringify([r.comp && r.comp.n, (r.sel || []).map(function (x) { return x.i; })]);
      st.rendering = r.rendering;
      if (key !== st._k) { st._k = key; st.info = { comp: r.comp, sel: r.sel || [] }; if (st.sel) { var keepPlan = inspPlan, t = inspT0; syncInsp(); inspPlan = keepPlan; inspT0 = t; } if (st.view === 'applied') refreshApplied(); }
    });
  }

  // ---------- 시작
  function start() {
    applyTheme();
    Log.loadToday();
    $('footVer').textContent = 'v' + VERSION;
    $('footInfo').textContent = '프리셋 ' + P.LIST.length + ' · 효과음 비활성';
    var ext = cs ? cs.getSystemPath(SystemPath.EXTENSION) : '';
    U.init(VERSION, ext, S.baseDir());
    bind(); renderCats(); renderMedia();
    select(P.LIST.filter(function (p) { return p.trend; })[0].id);
    setView('browse');
    requestAnimationFrame(frame);
    loadHost().then(function () { return jsx('SIMOri_ping'); }).then(function (r) {
      Log.add('info', '시모리 컴포저 ' + VERSION + ' 시작' + (r.ok ? ' · AE ' + r.ae : ' · ExtendScript 연결 실패: ' + r.error));
      if (r.ok && !r.json) Log.add('err', 'JSON 을 불러오지 못했습니다 (json2.js)');
      return startupInstall();
    }).then(function (installed) {
      if (installed) return;
      var w = settings.when;
      if (w === 'start' || (w === 'daily' && settings.lastCheck !== S.today())) checkUpdate(false);
      else renderUpdate();
      refreshApplied();
    });
    poll(); setInterval(poll, 1500);
  }
  start();
})();
