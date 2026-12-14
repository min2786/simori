/* SIMOri — 업데이트 (3ds Max 시모리와 같은 방식)
   저장소 min2786/simori 의 ae/version.txt 첫 줄 = 최신 버전, 그 아래 '- ' 줄 = 변경 내역
   ae/files.txt = "sha256  경로" (ext 폴더 기준). 받은 파일은 검사값을 확인한 뒤 바꾼다.
   받기 → %APPDATA%\SIMOri\AE\update\<버전>\ 에 모아 두고 → 설치할 때 확장 폴더에 복사 */
(function (root) {
  'use strict';
  var RAW = 'https://raw.githubusercontent.com/min2786/simori/main/ae/';
  var hasNode = typeof require === 'function';
  var fs = hasNode ? require('fs') : null, path = hasNode ? require('path') : null, crypto = hasNode ? require('crypto') : null;

  function cmp(a, b) {
    var x = String(a).split('.').map(Number), y = String(b).split('.').map(Number);
    for (var i = 0; i < 3; i++) { var d = (x[i] || 0) - (y[i] || 0); if (d) return d > 0 ? 1 : -1; }
    return 0;
  }
  function get(url, binary) {
    url += (url.indexOf('?') < 0 ? '?' : '&') + 't=' + Date.now(); // 캐시 피하기
    if (!hasNode) return fetch(url).then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return binary ? r.arrayBuffer() : r.text(); });
    var https = require('https');
    return new Promise(function (ok, no) {
      function go(u, n) {
        https.get(u, { headers: { 'User-Agent': 'SIMOri-AE' } }, function (res) {
          if (res.statusCode >= 300 && res.statusCode < 400 && res.headers.location && n < 5) { res.resume(); return go(res.headers.location, n + 1); }
          if (res.statusCode !== 200) { res.resume(); return no(new Error('HTTP ' + res.statusCode + ' ' + u.split('?')[0])); }
          var chunks = []; res.on('data', function (c) { chunks.push(c); });
          res.on('end', function () { var b = Buffer.concat(chunks); ok(binary ? b : b.toString('utf8')); });
        }).on('error', no).setTimeout(20000, function () { this.destroy(new Error('시간 초과')); });
      }
      go(url, 0);
    });
  }
  function parseVersion(txt) {
    var lines = txt.replace(/^﻿/, '').split(/\r?\n/);
    return { version: (lines[0] || '').trim(), notes: lines.slice(1).filter(function (l) { return /^\s*-/.test(l); }).map(function (l) { return l.replace(/^\s*-\s*/, ''); }) };
  }
  function parseFiles(txt) {
    return txt.split(/\r?\n/).map(function (l) { return l.trim(); }).filter(Boolean).map(function (l) {
      var m = l.match(/^([0-9a-f]{64})\s+\*?(.+)$/); return m ? { sha: m[1], path: m[2] } : null;
    }).filter(Boolean);
  }
  function safeRel(p) { return p && p.indexOf('..') < 0 && !/^[\\/]/.test(p) && !/^[a-zA-Z]:/.test(p); }

  var U = {
    local: '0.0.0', extDir: '', stageRoot: '',
    init: function (localVer, extDir, baseDir) { this.local = localVer; this.extDir = extDir; this.stageRoot = hasNode ? path.join(baseDir, 'update') : ''; },
    // 최신 정보 { version, notes, newer }
    check: function () {
      var self = this;
      return get(RAW + 'version.txt').then(function (t) { var v = parseVersion(t); v.newer = cmp(v.version, self.local) > 0; return v; });
    },
    // 새 버전 파일을 모두 받아 검사값 확인 후 대기 폴더에 둔다. onProg(0~1)
    download: function (ver, onProg) {
      if (!hasNode) return Promise.reject(new Error('Node 가 꺼져 있어 받을 수 없습니다'));
      var self = this, dir = path.join(this.stageRoot, ver);
      return get(RAW + 'files.txt').then(function (t) {
        var list = parseFiles(t);
        if (!list.length) throw new Error('files.txt 가 비어 있습니다');
        var i = 0;
        function next() {
          if (i >= list.length) { fs.writeFileSync(path.join(dir, '.complete'), JSON.stringify({ version: ver, files: list }), 'utf8'); return dir; }
          var it = list[i++];
          if (!safeRel(it.path)) throw new Error('잘못된 경로: ' + it.path);
          return get(RAW + 'ext/' + it.path.split('/').map(encodeURIComponent).join('/'), true).then(function (buf) {
            var h = crypto.createHash('sha256').update(buf).digest('hex');
            if (h !== it.sha) throw new Error('검사값이 맞지 않음: ' + it.path);
            var out = path.join(dir, it.path);
            fs.mkdirSync(path.dirname(out), { recursive: true });
            fs.writeFileSync(out, buf);
            if (onProg) onProg(i / list.length);
            return next();
          });
        }
        if (fs.existsSync(dir)) fs.rmSync(dir, { recursive: true, force: true });
        fs.mkdirSync(dir, { recursive: true });
        return next();
      });
    },
    staged: function (ver) {
      if (!hasNode) return false;
      return fs.existsSync(path.join(this.stageRoot, ver, '.complete'));
    },
    // 대기 폴더 → 확장 폴더. 바꾸기 전 파일은 backup 폴더에 남긴다(되돌리기용)
    install: function (ver) {
      if (!hasNode) throw new Error('Node 가 꺼져 있습니다');
      var dir = path.join(this.stageRoot, ver), meta = JSON.parse(fs.readFileSync(path.join(dir, '.complete'), 'utf8'));
      var bak = path.join(this.stageRoot, 'backup-' + this.local);
      fs.mkdirSync(bak, { recursive: true });
      var self = this;
      meta.files.forEach(function (it) {
        var dst = path.join(self.extDir, it.path);
        if (fs.existsSync(dst)) { var b = path.join(bak, it.path); fs.mkdirSync(path.dirname(b), { recursive: true }); fs.copyFileSync(dst, b); }
        fs.mkdirSync(path.dirname(dst), { recursive: true });
        fs.copyFileSync(path.join(dir, it.path), dst);
      });
      fs.rmSync(dir, { recursive: true, force: true });
      return meta.files.length;
    },
    cmp: cmp, parseVersion: parseVersion, parseFiles: parseFiles
  };
  root.SIMOriUpdater = U;
  if (typeof module !== 'undefined' && module.exports) module.exports = U;
})(typeof window !== 'undefined' ? window : this);
