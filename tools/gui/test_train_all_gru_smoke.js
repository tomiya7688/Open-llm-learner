// 学習画面で arch を gru にして一括実行（train_all）を押した時、送られる要求の arch が gru になることを確かめる煙試験（Z104）。
// 確かめること: (a) 学習の種類（t-kind）の選択肢に gru がある、(b) 学習の種類を gru にして実行すると、一括実行の欄が ngram でも要求の arch は gru になる、
// (c) 一括実行の欄を gru にして学習の種類を空にして実行すると、要求の arch は gru になる、(d) 要求は既存の形（arch・dataset・out_dir・package_dir）を保つ。
// 実際の学習画面（Playwright の Chromium）で選択と実行ボタンを操作し、/ops/train_all を横取りして要求を見る（サーバーには届かない）。
// 作り方は test_learn_kind_train_all.js に従う。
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

// {"責務":"学習画面で学習の種類（t-kind）と一括実行の欄（trainall-arch）を選び、入力を埋めて一括実行を押し、送られた train_all の要求を捕まえる","引数":{"kind":"t-kind で選ぶ値（空・ngram・gru）","arch":"trainall-arch で選ぶ値（ngram・gru）"},"戻り値":"Promise<object|null>（/ops/train_all に送られた要求の JSON。届かなければ null）","副作用":"画面の入力欄を書き換え、/ops/train_all の通信を横取りして成功の空応答を返す（サーバーには届かない）"}
async function runTrainAllAndCapture(kind, arch) {
  let captured = null;
  await page.route('**/ops/train_all', async (route) => {
    captured = route.request().postDataJSON();
    await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ result: { ok: true, steps: [] } }) });
  });
  await page.selectOption('#t-kind', kind);
  await page.selectOption('#trainall-arch', arch);
  await page.fill('#trainall-dataset', './data/c.txt');
  await page.fill('#trainall-out-dir', './models/a');
  await page.fill('#trainall-package-dir', './pkg/a');
  await page.fill('#trainall-window', '');
  await page.$eval('#trainall-export-target', (el) => { el.value = ''; });
  await page.fill('#trainall-export-dir', '');
  await page.click('#trainall-run');
  for (let i = 0; i < 50 && captured === null; i += 1) await new Promise((r) => setTimeout(r, 50));
  await page.unroute('**/ops/train_all');
  return captured;
}

test('Z104: 学習の種類（t-kind）の選択肢に gru があり、学習画面から選べる', async () => {
  const values = await page.evaluate(() => Array.from(document.getElementById('t-kind').options).map((o) => o.value));
  assert.ok(values.includes('gru'), `t-kind に gru がありません: ${JSON.stringify(values)}`);
});

test('Z104: 学習の種類を gru にして一括実行すると、一括実行の欄が ngram でも要求の arch は gru になる', async () => {
  const req = await runTrainAllAndCapture('gru', 'ngram');
  assert.ok(req, '/ops/train_all の要求が送られていません');
  assert.strictEqual(req.arch, 'gru');
});

test('Z104: 学習の種類は空で一括実行の欄を gru にして一括実行すると、要求の arch は gru になる', async () => {
  const req = await runTrainAllAndCapture('', 'gru');
  assert.ok(req, '/ops/train_all の要求が送られていません');
  assert.strictEqual(req.arch, 'gru');
});

test('Z104: gru の一括実行の要求は既存の形（arch・dataset・out_dir・package_dir）を保つ', async () => {
  const req = await runTrainAllAndCapture('gru', 'gru');
  assert.ok(req, '/ops/train_all の要求が送られていません');
  assert.deepStrictEqual(Object.keys(req).sort(), ['arch', 'dataset', 'out_dir', 'package_dir']);
  assert.strictEqual(req.arch, 'gru');
});
