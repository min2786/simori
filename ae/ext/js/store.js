/* SIMOri — 설정 저장과 로그 파일
   위치: Windows %APPDATA%\SIMOri\AE\ (settings.json, logs\simori_ae_YYYYMMDD.log)
   Node 가 없으면(브라우저 미리보기) localStorage 로 대신한다 */
(function (root) {
  'use strict';
  var hasNode = typeof require === 'function';
  var fs = hasNode ? require('fs') : null, path = hasNode ? require('path') : null, os = hasNode ? require('os') : null;

  function baseDir() {
    if (!hasNode) return '';
    var b = process.env.APPDATA || path.join(os.homedir(), 'Library', 'Application Support');
    return path.join(b, 'SIMOri', 'AE');
  }
  function ensure(d) { if (hasNode && !fs.existsSync(d)) fs.mkdirSync(d, { recursive: true }); }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function today(d) { d = d || new Date(); return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function hms(d) { d = d || new Date(); return pad(d.getHours()) + ':' + pad(d.getMinutes()) + ':' + pad(d.getSeconds()); }

  var DEFAULTS = { auto: true, when: 'start', pack: true, lastCheck: '', staged: null, history: [], favs: [], recent: [], lib: [], ui: {} };

  var Settings = {
    file: function () { return hasNode ? path.join(baseDir(), 'settings.json') : ''; },
    load: function () {
      var s = {};
      try {
        if (hasNode) { if (fs.existsSync(this.file())) s = JSON.parse(fs.readFileSync(this.file(), 'utf8')); }
        else s = JSON.parse(localStorage.getItem('simori_ae') || '{}');
      } catch (e) { s = {}; }
      var out = {}; Object.keys(DEFAULTS).forEach(function (k) { out[k] = s[k] !== undefined ? s[k] : JSON.parse(JSON.stringify(DEFAULTS[k])); });
      return out;
    },
    save: function (s) {
      try {
        if (hasNode) { ensure(baseDir()); fs.writeFileSync(this.file(), JSON.stringify(s, null, 1), 'utf8'); }
        else localStorage.setItem('simori_ae', JSON.stringify(s));
      } catch (e) { /* 저장 실패는 조용히 */ }
    }
  };

  var Log = {
    items: [], listeners: [],
    dir: function () { return hasNode ? path.join(baseDir(), 'logs') : ''; },
    file: function () { return hasNode ? path.join(this.dir(), 'simori_ae_' + today().replace(/-/g, '') + '.log') : ''; },
    loadToday: function () {
      try {
        if (!hasNode || !fs.existsSync(this.file())) return;
        var lines = fs.readFileSync(this.file(), 'utf8').split(/\r?\n/);
        this.items = lines.filter(Boolean).map(function (l) { var p = l.split('\t'); return { time: p[0], kind: p[1] || 'info', msg: p[2] || '', where: p[3] || '' }; });
      } catch (e) { this.items = []; }
    },
    add: function (kind, msg, where) {
      var it = { time: hms(), kind: kind, msg: String(msg).replace(/[\t\r\n]+/g, ' '), where: (where || '').replace(/[\t\r\n]+/g, ' ') };
      this.items.push(it);
      if (this.items.length > 2000) this.items.shift();
      try { if (hasNode) { ensure(this.dir()); fs.appendFileSync(this.file(), [it.time, it.kind, it.msg, it.where].join('\t') + '\r\n', 'utf8'); } } catch (e) {}
      this.listeners.forEach(function (f) { f(it); });
      return it;
    },
    clear: function () { this.items = []; try { if (hasNode && fs.existsSync(this.file())) fs.writeFileSync(this.file(), '', 'utf8'); } catch (e) {} },
    text: function () { return this.items.map(function (i) { return [i.time, i.kind, i.msg, i.where].join('\t'); }).join('\n'); }
  };

  root.SIMOriStore = { Settings: Settings, Log: Log, baseDir: baseDir, today: today, hms: hms, hasNode: hasNode };
})(typeof window !== 'undefined' ? window : this);
