// gui/learn の乱数の種（seed）の試験（W32）。学習画面の詳細設定の seed 欄を、実際の学習画面（Playwright の Chromium）で確かめる。
// 確かめること: 0 以上の整数は req.seed に入る、空（空白だけを含む）は req に入らない（送らない）、
// 負・小数・文字・上限超えは拒否して req に入らない。通信はしない（/ops/* は呼ばれない）。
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

// {"責務":"学習の入力の既定の見本（画面の既定と同じ・検査を通る値）を作る","戻り値":"validateTrain に渡す辞書"}
function trainBase() {
  return { dataset: 'data.txt', out_dir: 'models/m1', arch: 'transformer', steps: '200', batch_size: '16', lr: '0.003',
    seed: '0', valid_fraction: '0.1', d_model: '64', n_layer: '2', n_head: '4', context: '64', device: 'auto',
    precision: 'fp32', resume: false };
}

// {"責務":"seed の値だけを変えた学習の入力を、ブラウザの中の validateTrain で検査する","引数":{"seed":"seed 欄の文字列（undefined も可）"},"戻り値":"Promise<{ok, req, errors}>"}
function checkSeed(seed) {
  const input = trainBase();
  if (seed === undefined) { delete input.seed; } else { input.seed = seed; }
  return page.evaluate((v) => LearnApp.validateTrain(v), input);
}

test('W32: 0 以上の整数の seed は req.seed に入り、そのまま学習の入力に渡る', async () => {
  for (const [text, want] of [['0', 0], ['42', 42], [' 7 ', 7], ['4294967295', 4294967295]]) {
    const r = await checkSeed(text);
    assert.strictEqual(r.ok, true, `seed=${JSON.stringify(text)}`);
    assert.strictEqual(r.req.seed, want, `seed=${JSON.stringify(text)} は ${want} として送る`);
  }
});

test('W32: 空の seed（空・空白だけ）は req に入れない（送らない）', async () => {
  for (const text of ['', '   ', '\t']) {
    const r = await checkSeed(text);
    assert.strictEqual(r.ok, true, `seed=${JSON.stringify(text)} は拒否しない`);
    assert.ok(!('seed' in r.req), `seed=${JSON.stringify(text)} のとき req に seed を入れない`);
    assert.ok(!r.errors.seed, '理由は出さない');
  }
});

test('W32: 負・小数・文字・上限超えの seed は画面で拒否し、req に入れない', async () => {
  for (const text of ['-1', '1.5', '1e3', 'abc', '12x', '4294967296', '9007199254740993']) {
    const r = await checkSeed(text);
    assert.strictEqual(r.ok, false, `seed=${JSON.stringify(text)} は拒否する`);
    assert.ok(r.errors.seed, `seed=${JSON.stringify(text)} の理由がある`);
    assert.ok(!('seed' in r.req), '不正な値は req に入らない');
  }
});

test('W32: 詳細設定の seed 欄は空の時の案内（placeholder）を持つ', async () => {
  const placeholder = await page.getAttribute('#t-seed', 'placeholder');
  assert.ok(placeholder && placeholder.includes('空'), 'seed 欄に空の時の既定の案内がある');
});
