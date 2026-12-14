/*
  SIMOri for After Effects — 프리셋 정의와 계획(plan) 계산
  레시피의 시간은 0~1 (길이에 맞춰 늘어남), 값은 강도 70% 기준.
  트랙 종류
    op     불투명도 배율 %            (강도 영향 없음)
    pos    방향 거리 px              (방향 버튼으로 돌아감)
    pos2   고정 [x,y] px            (흔들기 등)
    sc     배율 % 또는 [x,y]
    rot    회전 도 (더함)
    blur   가우시안 블러 px
    dblur  방향 블러 길이 px (각도는 방향에서)
    wipe   리니어 와이프 완료 %       (강도 영향 없음)
    sweep  CC Light Sweep 중심 (레이어 폭 비율)
  kind  in 등장 · out 퇴장 · emph 강조(현재 시간) · loop 반복(표현식) · text 글자 · trans 두 레이어 전환
*/
(function (root) {
  'use strict';

  var CATS = [
    { id: 'trend', name: '이번 달 트렌드' },
    { id: 'in', name: '등장', group: '공통 기본' },
    { id: 'out', name: '퇴장', group: '공통 기본' },
    { id: 'emph', name: '강조', group: '공통 기본' },
    { id: 'loop', name: '반복 · 카메라', group: '영화 · 숏폼' },
    { id: 'text', name: '글자 애니', group: '광고 · 키네틱' },
    { id: 'trans', name: '트랜지션', group: '숏폼 · SNS' },
    { id: 'bc', name: '방송 (로워서드 등)', off: '2단계' },
    { id: 'vray', name: 'V-Ray 렌더 합성', off: '3단계' },
    { id: 'sfx', name: '효과음', off: '비활성' }
  ];

  // ---------- 등장 레시피 (퇴장은 자동으로 거꾸로 만든다)
  var IN = [
    { id: 'fade', name: '페이드', media: ['공통'], t: [{ p: 'op', k: [[0, 0], [1, 100]] }] },
    { id: 'fadeslide', name: '페이드 슬라이드', media: ['방송', '광고'], t: [{ p: 'op', k: [[0, 0], [0.6, 100]] }, { p: 'pos', k: [[0, 60], [1, 0]] }] },
    { id: 'slide', name: '슬라이드', media: ['공통'], t: [{ p: 'pos', k: [[0, 420], [1, 0]] }] },
    { id: 'slideblur', name: '슬라이드 & 블러', media: ['광고', '숏폼'], trend: 1, t: [{ p: 'op', k: [[0, 0], [0.4, 100]] }, { p: 'pos', k: [[0, 300], [1, 0]] }, { p: 'blur', k: [[0, 30], [1, 0]] }] },
    { id: 'whip', name: '휩 슬라이드', media: ['숏폼'], trend: 1, len: 12, t: [{ p: 'pos', k: [[0, 700], [1, 0]] }, { p: 'dblur', k: [[0, 140], [1, 0]] }] },
    { id: 'scaleup', name: '스케일 업', media: ['공통'], t: [{ p: 'sc', k: [[0, 0], [1, 100]] }] },
    { id: 'scaledown', name: '스케일 다운 인', media: ['광고'], t: [{ p: 'op', k: [[0, 0], [0.5, 100]] }, { p: 'sc', k: [[0, 160], [1, 100]] }] },
    { id: 'pop', name: '팝', media: ['숏폼', '광고'], trend: 1, feel: 'bounce', t: [{ p: 'sc', k: [[0, 0], [1, 100]] }] },
    { id: 'punch', name: '스케일 펀치', media: ['광고', '숏폼'], trend: 1, len: 10, feel: 'sharp', t: [{ p: 'op', k: [[0, 0], [0.2, 100]] }, { p: 'sc', k: [[0, 140], [1, 100]] }] },
    { id: 'slam', name: '슬램', media: ['영화', '광고'], trend: 1, len: 12, feel: 'sharp', t: [{ p: 'op', k: [[0, 0], [0.3, 100]] }, { p: 'sc', k: [[0, 300], [1, 100]] }, { p: 'blur', k: [[0, 30], [1, 0]] }] },
    { id: 'zoomblur', name: '줌 블러', media: ['광고'], t: [{ p: 'op', k: [[0, 0], [0.4, 100]] }, { p: 'sc', k: [[0, 200], [1, 100]] }, { p: 'blur', k: [[0, 40], [1, 0]] }] },
    { id: 'zoomtwist', name: '줌 트위스트', media: ['숏폼'], t: [{ p: 'sc', k: [[0, 0], [1, 100]] }, { p: 'rot', k: [[0, 20], [1, 0]] }] },
    { id: 'rotin', name: '회전 등장', media: ['공통'], t: [{ p: 'op', k: [[0, 0], [0.5, 100]] }, { p: 'rot', k: [[0, -90], [1, 0]] }, { p: 'sc', k: [[0, 50], [1, 100]] }] },
    { id: 'spin', name: '스핀', media: ['숏폼'], t: [{ p: 'rot', k: [[0, -360], [1, 0]] }, { p: 'sc', k: [[0, 0], [1, 100]] }] },
    { id: 'blurin', name: '블러 인', media: ['영화', '공통'], t: [{ p: 'op', k: [[0, 0], [1, 100]] }, { p: 'blur', k: [[0, 60], [1, 0]] }] },
    { id: 'softreveal', name: '소프트 리빌', media: ['광고'], trend: 1, len: 24, t: [{ p: 'op', k: [[0, 0], [1, 100]] }, { p: 'blur', k: [[0, 20], [1, 0]] }, { p: 'sc', k: [[0, 110], [1, 100]] }] },
    { id: 'trackup', name: '트래킹 업 (시네마틱)', media: ['영화'], len: 40, t: [{ p: 'op', k: [[0, 0], [1, 100]] }, { p: 'pos', k: [[0, 40], [1, 0]] }, { p: 'blur', k: [[0, 15], [1, 0]] }] },
    { id: 'stretchy', name: '세로로 펼치기', media: ['방송'], t: [{ p: 'sc', k: [[0, [100, 0]], [1, [100, 100]]] }] },
    { id: 'stretchx', name: '가로로 펼치기', media: ['방송'], t: [{ p: 'sc', k: [[0, [0, 100]], [1, [100, 100]]] }] },
    { id: 'elastic', name: '엘라스틱', media: ['숏폼'], feel: 'bounce', t: [{ p: 'sc', k: [[0, [140, 60]], [1, [100, 100]]] }, { p: 'op', k: [[0, 0], [0.3, 100]] }] },
    { id: 'drop', name: '드롭', media: ['숏폼', '광고'], feel: 'bounce', t: [{ p: 'pos', k: [[0, 500], [1, 0]] }] },
    { id: 'bounceup', name: '바운스 업', media: ['숏폼'], feel: 'bounce', t: [{ p: 'pos', k: [[0, 300], [1, 0]] }, { p: 'sc', k: [[0, 80], [1, 100]] }] },
    { id: 'swing', name: '스윙', media: ['광고'], t: [{ p: 'op', k: [[0, 0], [0.4, 100]] }, { p: 'pos', k: [[0, 120], [1, 0]] }, { p: 'rot', k: [[0, 25], [1, 0]] }] },
    { id: 'wipe', name: '와이프 리빌', media: ['방송', '광고'], trend: 1, t: [{ p: 'wipe', k: [[0, 100], [1, 0]] }] },
    { id: 'softwipe', name: '부드러운 와이프', media: ['영화'], feather: 80, t: [{ p: 'wipe', k: [[0, 100], [1, 0]] }] },
    { id: 'flicker', name: '플리커 인', media: ['영화', '숏폼'], ease: 'hold', t: [{ p: 'op', k: [[0, 0], [0.15, 100], [0.3, 0], [0.45, 100], [0.6, 30], [0.8, 100], [1, 100]] }] },
    { id: 'glitchin', name: '글리치 인', media: ['숏폼'], trend: 1, len: 12, ease: 'hold', t: [{ p: 'op', k: [[0, 0], [0.2, 100], [0.35, 0], [0.5, 100], [1, 100]] }, { p: 'pos2', k: [[0, [30, 0]], [0.2, [-24, 6]], [0.5, [14, -4]], [0.7, [-6, 0]], [1, [0, 0]]] }, { p: 'sc', k: [[0, [130, 100]], [0.35, [92, 100]], [0.6, [104, 100]], [1, [100, 100]]] }] },
    { id: 'riseblur', name: '라이즈 블러', media: ['광고', '영화'], t: [{ p: 'op', k: [[0, 0], [0.6, 100]] }, { p: 'pos', k: [[0, 160], [1, 0]] }, { p: 'blur', k: [[0, 25], [1, 0]] }, { p: 'sc', k: [[0, 90], [1, 100]] }] }
  ];

  // ---------- 강조 (현재 시간에서 시작)
  var EMPH = [
    { id: 'pulse', name: '펄스', media: ['공통'], t: [{ p: 'sc', k: [[0, 100], [0.5, 115], [1, 100]] }] },
    { id: 'heartbeat', name: '하트비트', media: ['숏폼'], len: 24, t: [{ p: 'sc', k: [[0, 100], [0.2, 115], [0.4, 100], [0.6, 110], [1, 100]] }] },
    { id: 'popemph', name: '팝 강조', media: ['숏폼', '광고'], trend: 1, len: 14, t: [{ p: 'sc', k: [[0, 100], [0.35, 125], [0.7, 95], [1, 100]] }] },
    { id: 'zoompunch', name: '줌 펀치 컷', media: ['숏폼'], trend: 1, len: 4, feel: 'sharp', t: [{ p: 'sc', k: [[0, 100], [1, 115]] }] },
    { id: 'shake', name: '가로 흔들기', media: ['공통'], t: [{ p: 'pos2', k: [[0, [0, 0]], [0.2, [-20, 0]], [0.4, [16, 0]], [0.6, [-10, 0]], [0.8, [6, 0]], [1, [0, 0]]] }] },
    { id: 'nod', name: '세로 바운스', media: ['숏폼'], t: [{ p: 'pos2', k: [[0, [0, 0]], [0.3, [0, -30]], [0.6, [0, 0]], [0.8, [0, -12]], [1, [0, 0]]] }] },
    { id: 'jelly', name: '젤리', media: ['숏폼'], len: 20, t: [{ p: 'sc', k: [[0, [100, 100]], [0.25, [120, 85]], [0.5, [90, 110]], [0.75, [105, 97]], [1, [100, 100]]] }] },
    { id: 'wobble', name: '회전 흔들기', media: ['공통'], t: [{ p: 'rot', k: [[0, 0], [0.2, -8], [0.4, 7], [0.6, -4], [0.8, 2], [1, 0]] }] },
    { id: 'flash', name: '플래시', media: ['방송'], ease: 'hold', len: 12, t: [{ p: 'op', k: [[0, 100], [0.25, 0], [0.5, 100], [0.75, 0], [1, 100]] }] },
    { id: 'blurpulse', name: '블러 펄스', media: ['영화'], t: [{ p: 'blur', k: [[0, 0], [0.5, 20], [1, 0]] }] },
    { id: 'jitter', name: '글리치 지터', media: ['숏폼'], trend: 1, len: 12, ease: 'hold', t: [{ p: 'pos2', k: [[0, [0, 0]], [0.15, [18, -4]], [0.3, [-22, 6]], [0.45, [10, 0]], [0.6, [-6, -3]], [0.8, [3, 2]], [1, [0, 0]]] }, { p: 'op', k: [[0, 100], [0.3, 40], [0.45, 100], [0.8, 70], [1, 100]] }] },
    { id: 'stretchglitch', name: '글리치 스트레치', media: ['숏폼'], len: 10, ease: 'hold', t: [{ p: 'sc', k: [[0, [100, 100]], [0.2, [160, 100]], [0.4, [100, 100]], [0.6, [130, 92]], [1, [100, 100]]] }] },
    { id: 'lightsweep', name: '제품 라이트 스윕', media: ['광고'], trend: 1, len: 30, t: [{ p: 'sweep', k: [[0, -0.2], [1, 1.2]] }] }
  ];

  // ---------- 반복 (표현식) — code 안의 A 는 강도, F 는 속도
  var LOOP = [
    { id: 'float', name: '둥실 (플로트)', media: ['광고'], target: 'pos', A: 12, F: 0.5, code: 'var a=A,f=F;var o=[0,Math.sin(time*f*Math.PI*2)*a];if(value.length>2)o.push(0);add(value,o)', pv: function (t, a) { return { y: Math.sin(t * 0.5 * Math.PI * 2) * a }; } },
    { id: 'breathe', name: '숨쉬기', media: ['광고'], target: 'sc', A: 4, F: 0.4, code: 'var a=A,f=F;var s=1+Math.sin(time*f*Math.PI*2)*a/100;mul(value,s)', pv: function (t, a) { return { s: 1 + Math.sin(t * 0.4 * Math.PI * 2) * a / 100 }; } },
    { id: 'pulseloop', name: '펄스 반복', media: ['숏폼'], target: 'sc', A: 10, F: 1.2, code: 'var a=A,f=F;var s=1+Math.max(0,Math.sin(time*f*Math.PI*2))*a/100;mul(value,s)', pv: function (t, a) { return { s: 1 + Math.max(0, Math.sin(t * 1.2 * Math.PI * 2)) * a / 100 }; } },
    { id: 'spinloop', name: '회전 반복', media: ['공통'], target: 'rot', A: 90, F: 1, code: 'var a=A;value+time*a', pv: function (t, a) { return { r: t * a }; } },
    { id: 'pendulum', name: '진자', media: ['숏폼'], target: 'rot', A: 10, F: 0.8, code: 'var a=A,f=F;value+Math.sin(time*f*Math.PI*2)*a', pv: function (t, a) { return { r: Math.sin(t * 0.8 * Math.PI * 2) * a }; } },
    { id: 'camshake', name: '카메라 쉐이크', media: ['영화', '숏폼'], trend: 1, target: 'pos', A: 14, F: 12, code: 'wiggle(F,A)', pv: function (t, a) { return { x: Math.sin(t * 71) * a * 0.7, y: Math.cos(t * 53) * a * 0.7 }; } },
    { id: 'handheld', name: '핸드헬드', media: ['영화'], target: 'pos', A: 10, F: 1.5, code: 'wiggle(F,A)', pv: function (t, a) { return { x: Math.sin(t * 4.1) * a * 0.8, y: Math.cos(t * 3.3) * a * 0.8 }; } },
    { id: 'wigglerot', name: '흔들림 반복', media: ['숏폼'], target: 'rot', A: 4, F: 3, code: 'wiggle(F,A)', pv: function (t, a) { return { r: Math.sin(t * 13) * a }; } },
    { id: 'flickerloop', name: '깜빡임 반복', media: ['영화'], target: 'op', A: 60, F: 8, code: 'seedRandom(index,true);var a=A,f=F;posterizeTime(f);value*(1-random(0,a/100))', pv: function (t, a) { var n = Math.floor(t * 8); return { o: 1 - ((Math.sin(n * 91.7) + 1) / 2) * a / 100 }; } }
  ];

  // ---------- 글자 (텍스트 레이어) — from: 처음 상태, Start 0→100 으로 왼쪽부터 드러남
  var TEXT = [
    { id: 'typewriter', name: '타자기', media: ['방송', '광고'], ease: 'linear', len: 30, from: { op: 0 } },
    { id: 'charfadeup', name: '글자 페이드 업', media: ['광고'], trend: 1, from: { op: 0, pos: 40 } },
    { id: 'charpop', name: '글자 스케일 팝', media: ['숏폼'], from: { op: 0, sc: 0 } },
    { id: 'charblur', name: '글자 블러 인', media: ['영화'], len: 30, from: { op: 0, blur: 20 } },
    { id: 'charrot', name: '글자 회전 인', media: ['숏폼'], from: { op: 0, rot: -60 } },
    { id: 'chardrop', name: '글자 드롭', media: ['숏폼'], from: { op: 0, pos: 120 } }
  ];

  // ---------- 트랜지션 (두 레이어: 앞 레이어 끝 / 뒤 레이어 시작)
  var TRANS = [
    { id: 'whippan', name: '휩 팬', media: ['숏폼'], trend: 1, len: 10, out: [{ p: 'pos', k: [[0, 0], [1, -900]] }, { p: 'dblur', k: [[0, 0], [1, 160]] }], inn: [{ p: 'pos', k: [[0, 900], [1, 0]] }, { p: 'dblur', k: [[0, 160], [1, 0]] }] },
    { id: 'zoomtrans', name: '줌 펀치', media: ['숏폼'], trend: 1, len: 10, out: [{ p: 'sc', k: [[0, 100], [1, 260]] }, { p: 'blur', k: [[0, 0], [1, 40]] }, { p: 'op', k: [[0, 100], [0.7, 100], [1, 0]] }], inn: [{ p: 'sc', k: [[0, 40], [1, 100]] }, { p: 'blur', k: [[0, 40], [1, 0]] }] },
    { id: 'spintrans', name: '스핀', media: ['숏폼'], len: 12, out: [{ p: 'rot', k: [[0, 0], [1, 180]] }, { p: 'sc', k: [[0, 100], [1, 0]] }], inn: [{ p: 'rot', k: [[0, -180], [1, 0]] }, { p: 'sc', k: [[0, 0], [1, 100]] }] },
    { id: 'blurdis', name: '블러 디졸브', media: ['영화'], len: 16, out: [{ p: 'blur', k: [[0, 0], [1, 50]] }, { p: 'op', k: [[0, 100], [1, 0]] }], inn: [{ p: 'blur', k: [[0, 50], [1, 0]] }, { p: 'op', k: [[0, 0], [1, 100]] }] },
    { id: 'push', name: '푸시', media: ['방송'], len: 14, out: [{ p: 'pos', k: [[0, 0], [1, -1100]] }], inn: [{ p: 'pos', k: [[0, 1100], [1, 0]] }] },
    { id: 'scalecross', name: '스케일 크로스', media: ['광고'], len: 14, out: [{ p: 'sc', k: [[0, 100], [1, 80]] }, { p: 'op', k: [[0, 100], [1, 0]] }], inn: [{ p: 'sc', k: [[0, 120], [1, 100]] }, { p: 'op', k: [[0, 0], [1, 100]] }] },
    { id: 'glitchcut', name: '글리치 컷', media: ['숏폼'], trend: 1, len: 8, ease: 'hold', out: [{ p: 'pos2', k: [[0, [0, 0]], [0.3, [24, 0]], [0.6, [-30, 8]], [1, [40, -6]]] }, { p: 'op', k: [[0, 100], [0.5, 40], [0.75, 100], [1, 0]] }], inn: [{ p: 'pos2', k: [[0, [-36, 6]], [0.3, [22, -4]], [0.6, [-8, 0]], [1, [0, 0]]] }, { p: 'op', k: [[0, 0], [0.25, 100], [0.5, 50], [0.75, 100]] }] },
    { id: 'wipetrans', name: '와이프', media: ['방송'], len: 14, out: [], inn: [{ p: 'wipe', k: [[0, 100], [1, 0]] }] },
    { id: 'flashcut', name: '플래시 컷', media: ['영화'], len: 8, ease: 'hold', out: [{ p: 'op', k: [[0, 100], [0.5, 0], [0.75, 100], [1, 0]] }], inn: [{ p: 'op', k: [[0, 0], [0.25, 100], [0.5, 0], [0.75, 100]] }] },
    { id: 'slideblurtrans', name: '슬라이드 & 블러', media: ['광고'], len: 14, out: [{ p: 'pos', k: [[0, 0], [1, -500]] }, { p: 'blur', k: [[0, 0], [1, 40]] }, { p: 'op', k: [[0, 100], [1, 0]] }], inn: [{ p: 'pos', k: [[0, 500], [1, 0]] }, { p: 'blur', k: [[0, 40], [1, 0]] }, { p: 'op', k: [[0, 0], [1, 100]] }] }
  ];

  // ---------- 목록 만들기
  function mirror(tracks) {
    return tracks.map(function (tr) {
      var k = tr.k.map(function (kv) { return [1 - kv[0], kv[1]]; }).reverse();
      return { p: tr.p, k: k, flip: tr.p === 'pos' };
    });
  }
  var LIST = [];
  IN.forEach(function (r) {
    LIST.push(Object.assign({}, r, { id: 'in_' + r.id, cat: 'in', kind: 'in', name: r.name + ' 등장' }));
    LIST.push(Object.assign({}, r, { id: 'out_' + r.id, cat: 'out', kind: 'out', name: r.name + ' 퇴장', t: mirror(r.t), trend: 0 }));
  });
  EMPH.forEach(function (r) { LIST.push(Object.assign({}, r, { id: 'em_' + r.id, cat: 'emph', kind: 'emph' })); });
  LOOP.forEach(function (r) { LIST.push(Object.assign({}, r, { id: 'lp_' + r.id, cat: 'loop', kind: 'loop' })); });
  TEXT.forEach(function (r) {
    LIST.push(Object.assign({}, r, { id: 'tx_' + r.id, cat: 'text', kind: 'text', dirn: 'in', name: r.name }));
    LIST.push(Object.assign({}, r, { id: 'tx_' + r.id + '_out', cat: 'text', kind: 'text', dirn: 'out', name: r.name.replace(/ 인$/, '') + ' 퇴장', trend: 0 }));
  });
  TRANS.forEach(function (r) { LIST.push(Object.assign({}, r, { id: 'tr_' + r.id, cat: 'trans', kind: 'trans' })); });
  LIST.forEach(function (p) { if (!p.len) p.len = 18; });

  // ---------- 계획 계산
  var DIRS = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
  var SCALED = { pos: 1, pos2: 1, sc: 1, rot: 1, blur: 1, dblur: 1 };
  var IDENT = { pos: 0, pos2: 0, sc: 100, rot: 0, blur: 0, dblur: 0 };

  function scaleVal(p, v, f) {
    if (!SCALED[p]) return v;
    var id = IDENT[p];
    var g = function (x) { var r = id + (x - id) * f; return p === 'sc' ? Math.max(0, r) : Math.round(r * 100) / 100; };
    return Array.isArray(v) ? v.map(g) : g(v);
  }
  function lerp(a, b, t) {
    if (Array.isArray(a)) return a.map(function (x, i) { return x + (b[i] - x) * t; });
    return a + (b - a) * t;
  }
  // 탄력: 마지막 구간 a→b 를 넘쳤다 돌아오게
  function bounceKeys(k) {
    if (k.length !== 2) return k;
    var a = k[0], b = k[1], d = function (s) { return lerp(b[1], a[1], s); };
    var t0 = a[0], t1 = b[0], span = t1 - t0;
    return [a, [t0 + span * 0.55, d(-0.14)], [t0 + span * 0.78, d(0.05)], [t0 + span * 0.92, d(-0.015)], b];
  }

  // 트랙 하나를 실제 프레임·값으로
  function buildTrack(tr, o, kind) {
    var f = o.amt / 70;
    var dv = DIRS[o.dir] || DIRS.up;
    var keys = tr.k.map(function (kv) { return [kv[0], kv[1]]; });
    var ease = o.ease || 'soft';
    if (o.feel === 'bounce' && ease === 'soft' && /^(pos|sc|rot)$/.test(tr.p) && (kind === 'in' || kind === 'trans-in')) keys = bounceKeys(keys);
    var out = { p: tr.p, keys: [] };
    keys.forEach(function (kv, i) {
      var t = Math.round(kv[0] * o.len);
      var v = scaleVal(tr.p, kv[1], f);
      if (tr.p === 'pos') { var s = tr.flip ? 1 : -1; v = [dv[0] * v * s, dv[1] * v * s]; }
      if (tr.p === 'sc' && !Array.isArray(v)) v = [v, v];
      var e;
      if (ease === 'hold') e = 'hold';
      else if (ease === 'linear') e = 'linear';
      else if (o.feel === 'sharp') e = i === 0 ? 'out-fast' : 'in-strong';
      else e = 'soft';
      out.keys.push({ t: t, v: v, e: e });
    });
    // 같은 프레임 키 정리 (짧은 길이에서 겹칠 때 뒤의 값을 남김)
    var seen = {};
    out.keys = out.keys.filter(function (k, i, arr) {
      if (i < arr.length - 1 && arr[i + 1].t === k.t) return false;
      if (seen[k.t]) return false; seen[k.t] = 1; return true;
    });
    if (tr.p === 'dblur') out.angle = (o.dir === 'left' || o.dir === 'right') ? 90 : 0;
    if (tr.p === 'wipe') out.angle = ({ up: 0, down: 180, left: 270, right: 90 })[o.dir] || 0, out.feather = o.feather || 0;
    return out;
  }

  /* opts: {len, amt, dir, feel, delay, stagger, mblur, center, anchor}
     돌려주는 plan 은 ExtendScript(host.jsx) 가 그대로 실행한다 */
  function makePlan(preset, opts) {
    var o = Object.assign({ len: preset.len, amt: 70, dir: 'up', feel: preset.feel || 'soft', delay: 0, stagger: 0, mblur: false, center: true }, opts || {});
    o.ease = preset.ease; o.feather = preset.feather;
    var plan = { v: 1, id: preset.id, name: preset.name, kind: preset.kind, len: o.len, opts: o, parts: [] };
    if (preset.kind === 'in' || preset.kind === 'out' || preset.kind === 'emph') {
      plan.parts.push({ target: 'each', anchor: preset.kind === 'in' ? 'in' : preset.kind === 'out' ? 'out' : 'cti', tracks: preset.t.map(function (tr) { return buildTrack(tr, o, preset.kind); }) });
    } else if (preset.kind === 'trans') {
      plan.parts.push({ target: 'first', anchor: 'out', tracks: preset.out.map(function (tr) { return buildTrack(tr, o, 'trans-out'); }) });
      plan.parts.push({ target: 'second', anchor: 'in', tracks: preset.inn.map(function (tr) { return buildTrack(tr, o, 'trans-in'); }) });
    } else if (preset.kind === 'loop') {
      var a = Math.round(preset.A * o.amt / 70 * 100) / 100;
      var fq = Math.round(preset.F * (18 / o.len) * 100) / 100;
      var code = preset.code.replace(/\bA\b/g, String(a)).replace(/\bF\b/g, String(fq));
      plan.parts.push({ target: 'each', anchor: 'none', expr: { p: preset.target, code: code } });
    } else if (preset.kind === 'text') {
      var fr = {}, ff = o.amt / 70, dv = DIRS[o.dir] || DIRS.up;
      Object.keys(preset.from).forEach(function (k) {
        var v = preset.from[k];
        if (k === 'pos') fr.pos = [-dv[0] * v * ff, -dv[1] * v * ff];
        else if (k === 'op') fr.op = v;
        else fr[k] = scaleVal(k, v, ff);
      });
      var tin = preset.dirn !== 'out';
      plan.parts.push({ target: 'text', anchor: tin ? 'in' : 'out', text: { from: fr, sel: tin ? 'start' : 'end', keys: [{ t: 0, v: 0, e: preset.ease === 'linear' ? 'linear' : 'soft' }, { t: o.len, v: 100, e: preset.ease === 'linear' ? 'linear' : 'soft' }] } });
    }
    return plan;
  }

  var API = { CATS: CATS, LIST: LIST, makePlan: makePlan, DIRS: DIRS };
  if (typeof module !== 'undefined' && module.exports) module.exports = API;
  root.SIMOriPresets = API;
})(typeof window !== 'undefined' ? window : this);
