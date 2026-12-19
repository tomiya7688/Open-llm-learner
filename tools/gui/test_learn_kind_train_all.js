// 学習の種類（t-kind）の三つの値（構造の欄に従う・ngram・gru）を、一括実行（train_all）の要求まで通す試験（Z97）。
// 確かめること: (a) 学習画面の t-kind の選択肢の実際の値が三つである、(b) ngram と gru の値は train_all の要求の arch にそのまま入る、
// (c) 空（構造の欄に従う）は train_all の既定（ngram）になり、transformer・lstm を一括実行の要求に入れない、
// (d) 学習画面の t-kind が空でなければ一括実行（runTrainAll）の arch に使い、空なら trainall-arch の値を使う（配線済み）。
// 実際の学習画面（Playwright の Chromium）で選択肢を読み、一括実行の要求は純粋な部品で作る。配線の試験だけは実行ボタンを押し、/ops/train_all を横取りして要求を見る（サーバーには届かない）。
'use strict';
const { test, before, after } = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const t = require('../../gui/learn/train_all_request.js');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');
const BASE = { dataset: './data/c.txt', outDir: './models/a', packageDir: './pkg/a', exportTarget: '', exportDir: '' };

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

// {"責務":"学習画面の学習の種類の欄（t-kind）の選択肢の値を、画面から実際に読み取る","引数":{},"戻り値":"Promise<string[]>（記載の順の value の配列）"}
function readKindValues() {
  return page.evaluate(() => Array.from(document.getElementById('t-kind').options).map((o) => o.value));
}

// {"責務":"学習画面の種類の値を、一括実行の要求の作り方（buildTrainAllRequest）に渡し、要求の arch を返す","引数":{"kind":"t-kind の値（空・ngram・gru）"},"戻り値":"{ok, op, req, error}（buildTrainAllRequest の結果そのまま）","副作用":"なし"}
function trainAllFromKind(kind) {
  return t.buildTrainAllRequest({ ...BASE, arch: kind });
}

test('Z97: 学習の種類の欄の実際の値は三つ（構造の欄に従う＝空・ngram・gru）', async () => {
  assert.deepStrictEqual(await readKindValues(), ['', 'ngram', 'gru']);
});

test('Z97: 種類 ngram は一括実行の要求の arch に ngram として入る', () => {
  const r = trainAllFromKind('ngram');
  assert.strictEqual(r.ok, true);
  assert.strictEqual(r.op, 'train_all');
  assert.strictEqual(r.req.arch, 'ngram');
});

test('Z97: 種類 gru は一括実行の要求の arch に gru として入る', () => {
  const r = trainAllFromKind('gru');
  assert.strictEqual(r.ok, true);
  assert.strictEqual(r.op, 'train_all');
  assert.strictEqual(r.req.arch, 'gru');
});

test('Z97: 種類が空（構造の欄に従う）の時は、一括実行の既定の ngram になり、transformer・lstm は要求に入らない', async () => {
  const kinds = await readKindValues();
  const empty = kinds[0];
  assert.strictEqual(empty, '');
  const r = trainAllFromKind(empty);
  assert.strictEqual(r.ok, true);
  assert.strictEqual(r.req.arch, 'ngram');
  assert.notStrictEqual(r.req.arch, 'transformer');
  assert.notStrictEqual(r.req.arch, 'lstm');
});

test('Z97: 三つの値の要求は、それぞれ既存の必須の欄・配信なしの形を保つ', async () => {
  for (const kind of await readKindValues()) {
    const r = trainAllFromKind(kind);
    assert.strictEqual(r.ok, true);
    assert.deepStrictEqual(Object.keys(r.req).sort(), ['arch', 'dataset', 'out_dir', 'package_dir']);
  }
});

// {"責務":"学習画面で一括実行の入力を埋め、学習の種類を二つの欄に設定して実行ボタンを押し、送られた train_all の要求を捕まえる","引数":{"kind":"t-kind の値（空・ngram・gru）","arch":"trainall-arch の値（ngram・gru）"},"戻り値":"Promise<object>（/ops/train_all に送られた要求の JSON）","副作用":"画面の入力欄を書き換え、/ops/train_all の通信を横取りして空の成功応答を返す（サーバーには届かない）"}
async function runTrainAllAndCapture(kind, arch) {
  let captured = null;
  await page.route('**/ops/train_all', async (route) => {
    captured = route.request().postDataJSON();
    await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ result: { ok: true, steps: [] } }) });
  });
  await page.evaluate(({ kind, arch }) => {
    document.getElementById('t-kind').value = kind;
    document.getElementById('trainall-arch').value = arch;
    document.getElementById('trainall-dataset').value = './data/c.txt';
    document.getElementById('trainall-out-dir').value = './models/a';
    document.getElementById('trainall-package-dir').value = './pkg/a';
    document.getElementById('trainall-window').value = '';
    document.getElementById('trainall-export-target').value = '';
    document.getElementById('trainall-export-dir').value = '';
  }, { kind, arch });
  await page.click('#trainall-run');
  for (let i = 0; i < 50 && captured === null; i += 1) await new Promise((r) => setTimeout(r, 50));
  await page.unroute('**/ops/train_all');
  return captured;
}

test('Z97: 学習の種類（t-kind）が gru なら、一括実行の要求の arch は trainall-arch の値によらず gru になる', async () => {
  const req = await runTrainAllAndCapture('gru', 'ngram');
  assert.ok(req, '/ops/train_all の要求が送られていません');
  assert.strictEqual(req.arch, 'gru');
});

test('Z97: 学習の種類（t-kind）が空なら、一括実行の欄（trainall-arch）の値が arch になる', async () => {
  const req = await runTrainAllAndCapture('', 'gru');
  assert.ok(req, '/ops/train_all の要求が送られていません');
  assert.strictEqual(req.arch, 'gru');
});
