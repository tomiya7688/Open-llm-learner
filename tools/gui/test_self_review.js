// self_review.js の試験。一時的な静的サーバーで gui/chat を配って確かめる。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFile } = require('child_process');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const SCRIPT = path.join(__dirname, 'self_review.js');
const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');

/** {"責務":"フォルダを配る一時サーバーを起動","引数":{"dir":"配るフォルダ"},"戻り値":"{server,port}"} */
function serve(dir) {
  const server = http.createServer((req, res) => {
    const name = req.url.split('?')[0] === '/' ? 'index.html' : path.basename(req.url.split('?')[0]);
    const file = path.join(dir, name);
    if (!fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
    res.end(fs.readFileSync(file));
  });
  return new Promise((resolve) => server.listen(0, '127.0.0.1', () => resolve({ server, port: server.address().port })));
}

/** {"責務":"self_review.js を別プロセスで走らせる（サーバーを止めないよう非同期）","引数":{"port":"ポート"},"戻り値":"Promise<{status,json}>"} */
function run(port) {
  return new Promise((resolve) => {
    execFile('node', [SCRIPT, String(port)], { encoding: 'utf8' }, (err, stdout, stderr) => {
      resolve({ status: err ? err.code : 0, json: JSON.parse(stdout), stderr });
    });
  });
}

test('self_review: 終了コードと JSON の形', async () => {
  const { server, port } = await serve(CHAT_DIR);
  try {
    const { status, json } = await run(port);
    assert.ok([0, 1].includes(status));
    for (const k of ['viewports', 'axe_violations', 'console_errors', 'screenshots']) {
      assert.ok(Array.isArray(json[k]), k);
    }
    assert.deepStrictEqual(json.viewports.map((v) => v.width), [390, 1280]);
    assert.strictEqual(json.screenshots.length, 2);
    json.screenshots.forEach((p) => assert.ok(fs.existsSync(p)));
    assert.strictEqual(status, json.axe_violations.length || json.console_errors.length ? 1 : 0);
  } finally { server.close(); }
});

test('self_review: ラベルの無い input を axe が検出する', async () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'gui-broken-'));
  fs.writeFileSync(path.join(tmp, 'index.html'),
    '<!DOCTYPE html><html lang="ja"><head><title>x</title></head><body><main><input type="text"></main></body></html>');
  const { server, port } = await serve(tmp);
  try {
    const { status, json } = await run(port);
    assert.strictEqual(status, 1);
    assert.ok(json.axe_violations.length > 0);
    assert.ok(json.axe_violations.some((v) => v.id === 'label'));
  } finally { server.close(); fs.rmSync(tmp, { recursive: true, force: true }); }
});
