// 学習画面の「学習の種類（ngram / gru）」の欄（Y81）の試験。
// 確かめること: (a) 欄は「構造の欄に従う」（既定・空）と ngram と gru の三つ、(b) 欄の値は validateTrain で req.arch に入る、
// (c) 欄が空・無い時は従来どおり arch（transformer・lstm）を使い、既存の値は変わらない、(d) 欄と arch の誤りは拒否する。
// 実際の学習画面（Playwright の Chromium）で validateTrain を呼ぶ。通信はしない（/ops/* は呼ばれない）。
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

// {"責務":"学習の入力の既定の見本（検査を通る値）に、与えた差分を重ねて validateTrain で検査する","引数":{"v":"既定から変える項目の辞書"},"戻り値":"Promise<{ok, req, errors}>"}
function check(v) {
  const base = { dataset: 'data.txt', out_dir: 'models/m1', arch: 'transformer', steps: '200', batch_size: '16', lr: '0.003',
    seed: '0', valid_fraction: '0.1', d_model: '64', n_layer: '2', n_head: '4', context: '64', device: 'auto',
    precision: 'fp32', resume: false };
  return page.evaluate((input) => window.LearnApp.validateTrain(input), Object.assign(base, v));
}

test('Y81: 学習の種類の欄は「構造の欄に従う」（既定）・ngram・gru の三つ', async () => {
  const info = await page.evaluate(() => {
    const sel = document.getElementById('t-kind');
    return { values: Array.from(sel.options).map((o) => o.value), value: sel.value };
  });
  assert.deepStrictEqual(info.values, ['', 'ngram', 'gru']);
  assert.strictEqual(info.value, '');
});

test('Y81: 欄の値（ngram・gru）は req.arch に入る', async () => {
  const n = await check({ kind: 'ngram' });
  assert.strictEqual(n.ok, true);
  assert.strictEqual(n.req.arch, 'ngram');
  const g = await check({ kind: 'gru' });
  assert.strictEqual(g.ok, true);
  assert.strictEqual(g.req.arch, 'gru');
});

test('Y81: 欄の値は、構造（arch）の値より優先して req.arch に入る', async () => {
  const r = await check({ kind: 'gru', arch: 'lstm' });
  assert.strictEqual(r.req.arch, 'gru');
});

test('Y81: 欄が空（空白だけ）や無い時は、従来どおり arch の値（transformer・lstm）を使う', async () => {
  assert.strictEqual((await check({ arch: 'transformer' })).req.arch, 'transformer');
  assert.strictEqual((await check({ arch: 'lstm' })).req.arch, 'lstm');
  assert.strictEqual((await check({ kind: '', arch: 'lstm' })).req.arch, 'lstm');
  assert.strictEqual((await check({ kind: '  ', arch: 'transformer' })).req.arch, 'transformer');
});

test('Y81: 既存の transformer・lstm の検査は変わらず、ngram・gru も arch として受ける', async () => {
  assert.strictEqual((await check({ arch: 'ngram' })).ok, true);
  assert.strictEqual((await check({ arch: 'gru' })).ok, true);
  const bad = await check({ arch: 'xx' });
  assert.strictEqual(bad.ok, false);
  assert.ok(bad.errors.arch);
});

test('Y81: 欄の未知の値は拒否し、req に arch を入れない', async () => {
  const r = await check({ kind: 'transformer' });
  assert.strictEqual(r.ok, false);
  assert.ok(r.errors.kind);
  assert.deepStrictEqual(r.req, {});
});

test('Y81: 学習の種類の欄が画面の読み取り（TRAIN_MAP）につながっている', async () => {
  const fs2 = fs.readFileSync(path.join(LEARN_DIR, 'app.js'), 'utf8');
  assert.match(fs2, /kind:\s*"t-kind"/);
});
