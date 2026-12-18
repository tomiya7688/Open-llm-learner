// gui/learn の時間帯（run_window）の入力の試験（W17）。
// 学習画面（Playwright の Chromium）で validateTrain を呼び、時間帯の欄の値が要求の run_window に入ること、
// 空なら何も入らないこと、不正な形式は拒否されて req に入らないことを確かめる。通信はしない。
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

// {"責務":"学習の入力の既定の見本（検査を通る値）を作る","戻り値":"validateTrain に渡す辞書"}
function trainBase() {
  return { dataset: 'data.txt', out_dir: 'models/m1', arch: 'transformer', steps: '200', batch_size: '16', lr: '0.003',
    seed: '0', valid_fraction: '0.1', d_model: '64', n_layer: '2', n_head: '4', context: '64', device: 'auto',
    precision: 'fp32', resume: false };
}

// {"責務":"学習の検査を、ブラウザの中の validateTrain で行う","引数":{"v":"入力の辞書（既定からの差分を重ねる）"},"戻り値":"Promise<{ok, req, errors}>"}
function checkTrain(v) {
  return page.evaluate((input) => LearnApp.validateTrain(input), Object.assign(trainBase(), v));
}

test('W17: 時間帯の欄が画面にあり、既定は空（時間帯を使わない）', async () => {
  const vals = await page.evaluate(() => [
    document.getElementById('t-win-start').value,
    document.getElementById('t-win-end').value,
  ]);
  assert.deepStrictEqual(vals, ['', '']);
});

test('W17: 開始と終了（0〜23 の整数）は run_window {start, end} として送る', async () => {
  const r = await checkTrain({ run_window_start: '22', run_window_end: '6' });
  assert.strictEqual(r.ok, true);
  assert.deepStrictEqual(r.req.run_window, { start: 22, end: 6 });
  const z = await checkTrain({ run_window_start: ' 0 ', run_window_end: '23' });
  assert.deepStrictEqual(z.req.run_window, { start: 0, end: 23 });
});

test('W17: 両方空なら run_window を送らない（従来どおり）', async () => {
  assert.ok(!('run_window' in (await checkTrain({ run_window_start: '', run_window_end: '' })).req));
  assert.ok(!('run_window' in (await checkTrain({})).req));
  assert.ok(!('run_window' in (await checkTrain({ run_window_start: '  ', run_window_end: '' })).req));
});

test('W17: 片方だけ空、範囲外、時刻の書式（22:00 など）、同じ時は拒否し、run_window を送らない', async () => {
  const bad = [
    [{ run_window_start: '22', run_window_end: '' }, 'run_window_end'],
    [{ run_window_start: '', run_window_end: '6' }, 'run_window_start'],
    [{ run_window_start: '24', run_window_end: '6' }, 'run_window_start'],
    [{ run_window_start: '22', run_window_end: '-1' }, 'run_window_end'],
    [{ run_window_start: '22:00', run_window_end: '6' }, 'run_window_start'],
    [{ run_window_start: 'abc', run_window_end: '6' }, 'run_window_start'],
    [{ run_window_start: '6', run_window_end: '6' }, 'run_window_end'],
  ];
  for (const [input, key] of bad) {
    const r = await checkTrain(input);
    assert.strictEqual(r.ok, false, JSON.stringify(input));
    assert.ok(r.errors[key], `${key} の理由: ${JSON.stringify(input)}`);
    assert.ok(!('run_window' in r.req), `送らない: ${JSON.stringify(input)}`);
  }
});

test('W17: 時間帯の検査は既存の学習の検査（steps など）を変えない', async () => {
  const r = await checkTrain({ steps: '0', run_window_start: '22', run_window_end: '6' });
  assert.strictEqual(r.ok, false);
  assert.ok(r.errors.steps);
  assert.ok(!('run_window' in r.req));
});
