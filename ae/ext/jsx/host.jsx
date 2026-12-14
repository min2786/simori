/*
  SIMOri for After Effects — host.jsx (ExtendScript, ES3)
  패널(js/main.js)이 계산한 plan 을 받아 선택 레이어에 키프레임·이펙트·표현식을 넣는다.
  적용 기록은 레이어 '주석(comment)' 의 [SIMOri] 뒤에 JSON 으로 남겨, 다시 조절·지우기에 쓴다.
  주의: ES3 — forEach/map/indexOf/trim/JSON 없음 (JSON 은 json2.js 로 채움)
*/

var SIMORI_TAG = '[SIMOri]';

function S_out(o) { return JSON.stringify(o); }
function S_err(msg) { return S_out({ ok: false, error: String(msg) }); }

function S_comp() {
    var c = app.project ? app.project.activeItem : null;
    return (c && c instanceof CompItem) ? c : null;
}

function SIMOri_ping() {
    try {
        return S_out({ ok: true, ae: app.version, json: (typeof JSON.parse === 'function') });
    } catch (e) { return S_err(e); }
}

function SIMOri_info() {
    try {
        var c = S_comp();
        var rendering = false;
        try { rendering = app.project.renderQueue.rendering; } catch (e1) {}
        if (!c) return S_out({ ok: true, comp: null, rendering: rendering });
        var sel = c.selectedLayers, ls = [], i;
        for (i = 0; i < sel.length; i++) ls.push({ i: sel[i].index, n: sel[i].name, text: (sel[i] instanceof TextLayer) });
        return S_out({ ok: true, rendering: rendering, comp: { n: c.name, fps: c.frameRate, w: c.width, h: c.height, t: c.time }, sel: ls });
    } catch (e) { return S_err(e); }
}

// ---------- 기록 (레이어 주석)
function S_readRecs(layer) {
    var c = layer.comment || '', p = c.indexOf(SIMORI_TAG);
    if (p < 0) return [];
    try { var a = JSON.parse(c.substring(p + SIMORI_TAG.length)); return (a && typeof a.length === 'number') ? a : []; } catch (e) { return []; }
}
function S_writeRecs(layer, recs) {
    var c = layer.comment || '', p = c.indexOf(SIMORI_TAG);
    var user = p < 0 ? c : c.substring(0, p);
    while (user.length && (user.charAt(user.length - 1) === '\n' || user.charAt(user.length - 1) === '\r')) user = user.substring(0, user.length - 1);
    layer.comment = recs.length ? (user + (user.length ? '\n' : '') + SIMORI_TAG + JSON.stringify(recs)) : user;
}

// ---------- 속성 찾기
function S_prop(layer, path) {
    var p = layer;
    for (var i = 0; i < path.length; i++) {
        if (!p) return null;
        p = p.property(path[i]);
    }
    return p;
}
function S_tf(layer) { return layer.property('ADBE Transform Group'); }

function S_easeDims(prop) {
    var vt = prop.propertyValueType;
    if (vt === PropertyValueType.ThreeD) return 3;
    if (vt === PropertyValueType.TwoD) return 2;
    return 1;
}
function S_eases(n, infl) {
    var a = [];
    for (var i = 0; i < n; i++) a.push(new KeyframeEase(0, infl));
    return a;
}
function S_setEase(prop, idx, e, isFirst, isLast) {
    if (e === 'hold') { prop.setInterpolationTypeAtKey(idx, KeyframeInterpolationType.HOLD, KeyframeInterpolationType.HOLD); return; }
    if (e === 'linear') { prop.setInterpolationTypeAtKey(idx, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR); return; }
    prop.setInterpolationTypeAtKey(idx, KeyframeInterpolationType.BEZIER, KeyframeInterpolationType.BEZIER);
    var n = S_easeDims(prop), inf = 75, outf = 75;
    if (e === 'out-fast') { inf = 33; outf = 12; }
    else if (e === 'in-strong') { inf = 95; outf = 33; }
    prop.setTemporalEaseAtKey(idx, S_eases(n, inf), S_eases(n, outf));
}
function S_straight(prop, idx) {
    try {
        if (prop.isSpatial) {
            var v = prop.keyValue(idx), z = [];
            for (var i = 0; i < v.length; i++) z.push(0);
            prop.setSpatialAutoBezierAtKey(idx, false);
            prop.setSpatialContinuousAtKey(idx, false);
            prop.setSpatialTangentsAtKey(idx, z, z);
        }
    } catch (e) {}
}

/* keys: [{t:프레임, v:값, e:이징}], conv(v)=실제 값. 넣은 키 시간(초) 목록을 돌려준다 */
function S_putKeys(prop, keys, t0, fps, conv) {
    var times = [], i, idx;
    for (i = 0; i < keys.length; i++) {
        var t = t0 + keys[i].t / fps;
        prop.setValueAtTime(t, conv(keys[i].v));
        times.push(t);
    }
    for (i = 0; i < times.length; i++) {
        idx = prop.nearestKeyIndex(times[i]);
        S_setEase(prop, idx, keys[i].e, i === 0, i === times.length - 1);
        S_straight(prop, idx);
    }
    return times;
}

// ---------- 이펙트
function S_addFx(layer, match, label, uid) {
    var fx = layer.property('ADBE Effect Parade');
    if (!fx || !fx.canAddProperty(match)) return null;
    var e = fx.addProperty(match);
    var nm = 'SIMOri ' + label + ' ' + uid;
    e.name = nm;
    return nm;
}
function S_fx(layer, nm) { return layer.property('ADBE Effect Parade').property(nm); }

// 앵커를 가운데로 (2D, 부모 없음, 회전 0, 앵커·위치 키 없음일 때만)
function S_centerAnchor(layer, t) {
    try {
        if (!(layer instanceof AVLayer) || layer.threeDLayer || layer.parent) return false;
        var tf = S_tf(layer), ap = tf.property('ADBE Anchor Point'), ps = tf.property('ADBE Position'), sc = tf.property('ADBE Scale'), ro = tf.property('ADBE Rotate Z');
        if (ap.numKeys || ap.expressionEnabled || layer.transform.position.dimensionsSeparated || ps.numKeys || ps.expressionEnabled || ro.value !== 0) return false;
        var r = layer.sourceRectAtTime(t, false);
        var na = [r.left + r.width / 2, r.top + r.height / 2], oa = ap.value, s = sc.value, p = ps.value;
        if (Math.abs(na[0] - oa[0]) < 0.5 && Math.abs(na[1] - oa[1]) < 0.5) return false;
        var dx = (na[0] - oa[0]) * s[0] / 100, dy = (na[1] - oa[1]) * s[1] / 100;
        ap.setValue(oa.length > 2 ? [na[0], na[1], oa[2]] : na);
        ps.setValue(p.length > 2 ? [p[0] + dx, p[1] + dy, p[2]] : [p[0] + dx, p[1] + dy]);
        return true;
    } catch (e) { return false; }
}

// ---------- 트랙 하나 적용. rec 에 지울 정보 기록
function S_track(layer, comp, tr, t0, uid, rec, warn) {
    var fps = comp.frameRate, tf = S_tf(layer), p = tr.p, path, prop, times, fxn, base;
    var isAV = (layer instanceof AVLayer);
    if (p === 'op') {
        path = ['ADBE Transform Group', 'ADBE Opacity']; prop = S_prop(layer, path);
        base = prop.valueAtTime(t0, true);
        times = S_putKeys(prop, tr.keys, t0, fps, function (v) { return base * v / 100; });
        rec.keys.push([path, times]); return;
    }
    if (p === 'pos' || p === 'pos2') {
        var pp = tf.property('ADBE Position');
        if (pp.dimensionsSeparated) {
            var px = ['ADBE Transform Group', 'ADBE Position_0'], py = ['ADBE Transform Group', 'ADBE Position_1'];
            var bx = S_prop(layer, px).valueAtTime(t0, true), by = S_prop(layer, py).valueAtTime(t0, true);
            rec.keys.push([px, S_putKeys(S_prop(layer, px), tr.keys, t0, fps, function (v) { return bx + v[0]; })]);
            rec.keys.push([py, S_putKeys(S_prop(layer, py), tr.keys, t0, fps, function (v) { return by + v[1]; })]);
            return;
        }
        path = ['ADBE Transform Group', 'ADBE Position']; prop = pp;
        base = prop.valueAtTime(t0, true);
        times = S_putKeys(prop, tr.keys, t0, fps, function (v) {
            return base.length > 2 ? [base[0] + v[0], base[1] + v[1], base[2]] : [base[0] + v[0], base[1] + v[1]];
        });
        rec.keys.push([path, times]); return;
    }
    if (p === 'sc') {
        path = ['ADBE Transform Group', 'ADBE Scale']; prop = S_prop(layer, path);
        base = prop.valueAtTime(t0, true);
        times = S_putKeys(prop, tr.keys, t0, fps, function (v) {
            return base.length > 2 ? [base[0] * v[0] / 100, base[1] * v[1] / 100, base[2]] : [base[0] * v[0] / 100, base[1] * v[1] / 100];
        });
        rec.keys.push([path, times]); return;
    }
    if (p === 'rot') {
        path = ['ADBE Transform Group', 'ADBE Rotate Z']; prop = S_prop(layer, path);
        base = prop.valueAtTime(t0, true);
        times = S_putKeys(prop, tr.keys, t0, fps, function (v) { return base + v; });
        rec.keys.push([path, times]); return;
    }
    if (!isAV) { warn.push(layer.name + ': 이펙트를 넣을 수 없는 레이어라 ' + p + ' 건너뜀'); return; }
    if (p === 'blur') {
        fxn = S_addFx(layer, 'ADBE Gaussian Blur 2', '블러', uid); if (!fxn) { warn.push(layer.name + ': 블러 추가 실패'); return; }
        rec.fx.push(fxn);
        try { S_fx(layer, fxn).property(3).setValue(1); } catch (e0) {}
        S_putKeys(S_fx(layer, fxn).property(1), tr.keys, t0, fps, function (v) { return Math.max(0, v); });
        return;
    }
    if (p === 'dblur') {
        fxn = S_addFx(layer, 'ADBE Motion Blur', '방향블러', uid); if (!fxn) { warn.push(layer.name + ': 방향 블러 추가 실패'); return; }
        rec.fx.push(fxn);
        S_fx(layer, fxn).property(1).setValue(tr.angle || 0);
        S_putKeys(S_fx(layer, fxn).property(2), tr.keys, t0, fps, function (v) { return Math.max(0, v); });
        return;
    }
    if (p === 'wipe') {
        fxn = S_addFx(layer, 'ADBE Linear Wipe', '와이프', uid); if (!fxn) { warn.push(layer.name + ': 와이프 추가 실패'); return; }
        rec.fx.push(fxn);
        S_fx(layer, fxn).property(2).setValue(tr.angle || 0);
        S_fx(layer, fxn).property(3).setValue(tr.feather || 0);
        S_putKeys(S_fx(layer, fxn).property(1), tr.keys, t0, fps, function (v) { return v; });
        return;
    }
    if (p === 'sweep') {
        fxn = S_addFx(layer, 'CC Light Sweep', '라이트스윕', uid); if (!fxn) { warn.push(layer.name + ': CC Light Sweep 추가 실패'); return; }
        rec.fx.push(fxn);
        var r = layer.sourceRectAtTime(t0, false);
        S_putKeys(S_fx(layer, fxn).property(1), tr.keys, t0, fps, function (v) { return [r.left + r.width * v, r.top + r.height / 2]; });
        return;
    }
    warn.push('알 수 없는 트랙: ' + p);
}

function S_expr(layer, ex, rec, warn) {
    var map = { pos: 'ADBE Position', sc: 'ADBE Scale', rot: 'ADBE Rotate Z', op: 'ADBE Opacity' };
    var path = ['ADBE Transform Group', map[ex.p]], prop = S_prop(layer, path);
    if (ex.p === 'pos' && S_tf(layer).property('ADBE Position').dimensionsSeparated) { warn.push(layer.name + ': 위치가 X/Y 분리돼 있어 건너뜀'); return; }
    if (!prop || !prop.canSetExpression) { warn.push(layer.name + ': 표현식을 넣을 수 없음'); return; }
    rec.ex.push([path, prop.expression || '']);
    prop.expression = '// SIMOri ' + rec.u + '\n' + ex.code;
}

function S_text(layer, tx, t0, fps, uid, rec, warn) {
    if (!(layer instanceof TextLayer)) { warn.push(layer.name + ': 텍스트 레이어가 아니라 건너뜀'); return; }
    var nm = 'SIMOri ' + uid;
    var anims = function () { return layer.property('ADBE Text Properties').property('ADBE Text Animators'); };
    var a = anims().addProperty('ADBE Text Animator'); a.name = nm;
    var props = function () { return anims().property(nm).property('ADBE Text Animator Properties'); };
    var f = tx.from;
    if (f.op !== undefined) props().addProperty('ADBE Text Opacity').setValue(f.op);
    if (f.pos) props().addProperty('ADBE Text Position 3D').setValue([f.pos[0], f.pos[1], 0]);
    if (f.sc !== undefined) props().addProperty('ADBE Text Scale 3D').setValue([f.sc, f.sc, 100]);
    if (f.rot !== undefined) props().addProperty('ADBE Text Rotation').setValue(f.rot);
    if (f.blur !== undefined) props().addProperty('ADBE Text Blur').setValue([f.blur, f.blur]);
    anims().property(nm).property('ADBE Text Selectors').addProperty('ADBE Text Selector');
    var sel = anims().property(nm).property('ADBE Text Selectors').property(1);
    var key = tx.sel === 'end' ? 'ADBE Text Percent End' : 'ADBE Text Percent Start';
    if (tx.sel === 'end') sel.property('ADBE Text Percent Start').setValue(0);
    S_putKeys(sel.property(key), tx.keys, t0, fps, function (v) { return v; });
    rec.ta.push(nm);
}

function S_uid() {
    var s = '', c = 'abcdefghjkmnpqrstuvwxyz23456789';
    for (var i = 0; i < 5; i++) s += c.charAt(Math.floor(Math.random() * c.length));
    return s;
}

// part 하나를 레이어 하나에
function S_applyPart(comp, layer, part, plan, order, uid, role, warn) {
    var o = plan.opts, fps = comp.frameRate, t0;
    var len = plan.len / fps, delay = (o.delay || 0) / fps + order * (o.stagger || 0) / fps;
    if (part.anchor === 'in') t0 = layer.inPoint + delay;
    else if (part.anchor === 'out') t0 = layer.outPoint - len - delay;
    else if (part.anchor === 'cti') t0 = comp.time + delay;
    else t0 = layer.inPoint;
    var rec = { u: uid, id: plan.id, n: plan.name, k: plan.kind, r: role, t0: t0, o: o, keys: [], fx: [], ex: [], ta: [] };
    if (o.center && part.tracks) {
        for (var j = 0; j < part.tracks.length; j++) if (part.tracks[j].p === 'sc' || part.tracks[j].p === 'rot') { if (S_centerAnchor(layer, t0)) warn.push(layer.name + ': 앵커를 가운데로 옮김'); break; }
    }
    if (part.tracks) for (var i = 0; i < part.tracks.length; i++) S_track(layer, comp, part.tracks[i], t0, uid, rec, warn);
    if (part.expr) S_expr(layer, part.expr, rec, warn);
    if (part.text) S_text(layer, part.text, t0, fps, uid, rec, warn);
    if (o.mblur && (layer instanceof AVLayer)) { layer.motionBlur = true; comp.motionBlur = true; }
    var recs = S_readRecs(layer); recs.push(rec); S_writeRecs(layer, recs);
    return { li: layer.index, ln: layer.name, t0: t0 };
}

function S_sortByIn(arr) {
    var a = arr.slice(0);
    a.sort(function (x, y) { return x.inPoint - y.inPoint || x.index - y.index; });
    return a;
}

// layers 를 주면 그 레이어에, 아니면 선택 레이어에
function S_applyTo(comp, layers, plan, uid) {
    var warn = [], done = [], i, j, part;
    if (plan.kind === 'trans') {
        if (layers.length < 2) return { ok: false, error: '트랜지션은 레이어를 2개 이상 선택하세요 (앞 레이어 → 뒤 레이어)' };
        var s = S_sortByIn(layers);
        for (i = 0; i < s.length - 1; i++) {
            var u = s.length > 2 ? uid + i : uid;
            for (j = 0; j < plan.parts.length; j++) {
                part = plan.parts[j];
                var lay = part.target === 'first' ? s[i] : s[i + 1];
                done.push(S_applyPart(comp, lay, part, plan, 0, u, part.target, warn));
            }
        }
    } else {
        var ordered = S_sortByIn(layers);
        for (i = 0; i < ordered.length; i++)
            for (j = 0; j < plan.parts.length; j++) done.push(S_applyPart(comp, ordered[i], plan.parts[j], plan, i, uid, 'each', warn));
    }
    return { ok: true, uid: uid, done: done, warn: warn };
}

function SIMOri_apply(planJson) {
    var comp = S_comp();
    if (!comp) return S_err('컴포지션을 열고 레이어를 선택하세요');
    var plan;
    try { plan = JSON.parse(planJson); } catch (e) { return S_err('plan 읽기 실패: ' + e); }
    var sel = comp.selectedLayers, layers = [];
    for (var i = 0; i < sel.length; i++) layers.push(sel[i]);
    if (!layers.length) return S_err('레이어를 먼저 선택하세요');
    app.beginUndoGroup('SIMOri: ' + plan.name);
    var res;
    try { res = S_applyTo(comp, layers, plan, S_uid()); }
    catch (e2) { res = { ok: false, error: e2.toString() + (e2.line ? ' (line ' + e2.line + ')' : '') }; }
    app.endUndoGroup();
    res.comp = comp.name;
    return S_out(res);
}

// ---------- 지우기
function S_removeRec(layer, rec) {
    var i, j, prop;
    for (i = 0; i < rec.keys.length; i++) {
        prop = S_prop(layer, rec.keys[i][0]);
        if (!prop) continue;
        var ts = rec.keys[i][1];
        for (j = ts.length - 1; j >= 0; j--) {
            if (!prop.numKeys) break;
            var k = prop.nearestKeyIndex(ts[j]);
            if (Math.abs(prop.keyTime(k) - ts[j]) < 0.0005) prop.removeKey(k);
        }
    }
    for (i = 0; i < rec.fx.length; i++) { prop = S_fx(layer, rec.fx[i]); if (prop) prop.remove(); }
    for (i = 0; i < rec.ex.length; i++) { prop = S_prop(layer, rec.ex[i][0]); if (prop && prop.canSetExpression) prop.expression = rec.ex[i][1]; }
    for (i = 0; i < rec.ta.length; i++) {
        prop = layer.property('ADBE Text Properties');
        if (prop) { prop = prop.property('ADBE Text Animators').property(rec.ta[i]); if (prop) prop.remove(); }
    }
}
// uid 가 같은 기록을 컴프 전체에서 지운다. 지운 레이어를 돌려줌
function S_removeUid(comp, uid) {
    var hit = [];
    for (var i = 1; i <= comp.numLayers; i++) {
        var L = comp.layer(i), recs = S_readRecs(L), keep = [], found = false;
        for (var j = 0; j < recs.length; j++) {
            if (recs[j].u === uid) { S_removeRec(L, recs[j]); found = true; hit.push({ layer: L, role: recs[j].r }); }
            else keep.push(recs[j]);
        }
        if (found) S_writeRecs(L, keep);
    }
    return hit;
}

function SIMOri_remove(uid) {
    var comp = S_comp();
    if (!comp) return S_err('컴포지션이 열려 있지 않습니다');
    app.beginUndoGroup('SIMOri: 지우기');
    var n = 0;
    try { n = S_removeUid(comp, uid).length; } catch (e) { app.endUndoGroup(); return S_err(e); }
    app.endUndoGroup();
    return S_out({ ok: true, removed: n });
}

// 다시 조절: 같은 레이어에 새 값으로 다시 적용 (uid 유지)
function SIMOri_reapply(uid, planJson) {
    var comp = S_comp();
    if (!comp) return S_err('컴포지션이 열려 있지 않습니다');
    var plan; try { plan = JSON.parse(planJson); } catch (e) { return S_err(e); }
    app.beginUndoGroup('SIMOri: 다시 조절');
    var res;
    try {
        var hit = S_removeUid(comp, uid), layers = [], i;
        if (plan.kind === 'trans') {
            var a = null, b = null;
            for (i = 0; i < hit.length; i++) { if (hit[i].role === 'first') a = hit[i].layer; else if (hit[i].role === 'second') b = hit[i].layer; }
            if (a) layers.push(a); if (b) layers.push(b);
        } else for (i = 0; i < hit.length; i++) layers.push(hit[i].layer);
        res = layers.length ? S_applyTo(comp, layers, plan, uid) : { ok: false, error: '적용 기록을 찾지 못했습니다' };
    } catch (e2) { res = { ok: false, error: e2.toString() + (e2.line ? ' (line ' + e2.line + ')' : '') }; }
    app.endUndoGroup();
    return S_out(res);
}

// 열린 컴프의 적용 기록
function SIMOri_listApplied() {
    try {
        var comp = S_comp();
        if (!comp) return S_out({ ok: true, comp: null, items: [] });
        var items = [];
        for (var i = 1; i <= comp.numLayers; i++) {
            var L = comp.layer(i), recs = S_readRecs(L);
            for (var j = 0; j < recs.length; j++) items.push({ u: recs[j].u, id: recs[j].id, n: recs[j].n, k: recs[j].k, r: recs[j].r, t0: recs[j].t0, o: recs[j].o, li: i, ln: L.name });
        }
        return S_out({ ok: true, comp: comp.name, fps: comp.frameRate, items: items });
    } catch (e) { return S_err(e); }
}

function SIMOri_selectUid(uid) {
    try {
        var comp = S_comp(); if (!comp) return S_err('컴포지션 없음');
        for (var i = 1; i <= comp.numLayers; i++) {
            var L = comp.layer(i), recs = S_readRecs(L), on = false;
            for (var j = 0; j < recs.length; j++) if (recs[j].u === uid) on = true;
            L.selected = on;
        }
        return S_out({ ok: true });
    } catch (e) { return S_err(e); }
}
