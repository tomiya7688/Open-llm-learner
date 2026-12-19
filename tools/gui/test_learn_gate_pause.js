// gui/learn の時間帯の外での停止（W27）の試験。
// 学習画面（Playwright の Chromium）で gatePauseText を呼び、paused_by_gate が真の時だけ
// 「時間帯の外」の理由と保存先が出ること、それ以外（完走・通常の停止）は何も出さないことを確かめる。通信はしない。
'use strict';
const { test, before, after } = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');

let server = null;
let browser = null;
let page = null;

// {"責務":"gui/learn を配る一時サーバーを起動し、一つのブラウザで学習画面を開いておく","副作用":"サーバーとブラウザを起動する"}
before(async () => {
  server = http.createServer((req, res) => {
    const name = req.url === '/learn/' || req.url === '/learn' ? 'index.html' : path.basename(req.url.split('?')[0]);
    const file = path.join(LEARN_DIR, name);
    if (!fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
    res.end(fs.readFileSync(file));
  });
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  browser = await chromium.launch();
  page = await browser.newPage();
  await page.goto(`http://127.0.0.1:${server.address().port}/learn/`);
});

// {"責務":"ブラウザを閉じ、サーバーを止める","副作用":"ブラウザとサーバーを終わらせる"}
after(async () => {
  if (browser) await browser.close();
  if (server) server.close();
});

test('W27: 時間帯の外で止まった時だけ理由（時間帯の外）と保存先を出し、それ以外は何も出さない', async () => {
  const out = 'models/night1';
  const r = await page.evaluate((o) => ({
    gate: LearnApp.gatePauseText({ paused_by_gate: true, paused: true, paused_step: 3 }, o),
    absent: LearnApp.gatePauseText({ paused: false }, o),
    completed: LearnApp.gatePauseText({ paused_by_gate: false }, o),
    empty: LearnApp.gatePauseText(null, o),
  }), out);
  assert.ok(r.gate.includes('時間帯の外'), '理由「時間帯の外」が出る');
  assert.ok(r.gate.includes('一時停止'), '一時停止と分かる');
  assert.ok(r.gate.endsWith(out), '保存先が末尾に出る');
  assert.strictEqual(r.absent, '');
  assert.strictEqual(r.completed, '');
  assert.strictEqual(r.empty, '');
});

test('Z96: paused が真かつ reason が outside_window なら、理由を一行で出す', async () => {
  const out = 'models/night2';
  const r = await page.evaluate((o) => ({
    pausedReason: LearnApp.gatePauseText({ paused: true, reason: 'outside_window' }, o),
    pausedOnly: LearnApp.gatePauseText({ paused: true, reason: 'user_active' }, o),
    reasonOnly: LearnApp.gatePauseText({ paused: false, reason: 'outside_window' }, o),
    detectPaused: LearnApp.isOutsideWindowPause({ paused: true, reason: 'outside_window' }),
    detectGate: LearnApp.isOutsideWindowPause({ paused_by_gate: true }),
    detectNone: LearnApp.isOutsideWindowPause({ paused: false }),
    detectNull: LearnApp.isOutsideWindowPause(null),
  }), out);
  assert.ok(r.pausedReason.includes('時間帯の外'), 'paused と outside_window で理由「時間帯の外」が出る');
  assert.ok(r.pausedReason.endsWith(out), '保存先が末尾に出る');
  assert.ok(!r.pausedReason.includes('\n'), '理由は一行');
  assert.strictEqual(r.pausedOnly, '', '別の理由（user_active）では出さない');
  assert.strictEqual(r.reasonOnly, '', 'paused が偽なら出さない');
  assert.strictEqual(r.detectPaused, true);
  assert.strictEqual(r.detectGate, true, '従来の paused_by_gate の印も真');
  assert.strictEqual(r.detectNone, false);
  assert.strictEqual(r.detectNull, false);
});
