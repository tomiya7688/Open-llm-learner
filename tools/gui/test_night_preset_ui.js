// 学習画面の「夜間コードレビュー」の組の選択欄（U1001）の試験。
// 実際の学習画面（Playwright の Chromium）で確かめる。/ops/train は途中で受け取って中身を見るだけで、本物の学習は動かさない。
// 確かめること:
//   (a) 組を選ばない時、送る要求（/ops/train の本文）に review_preset が無い（従来と同じ）
//   (b) 組を選ぶと、送る要求の review_preset が夜間コードレビューの名前になる
//   (c) 画面の組の名前が core/cmd/mods/train/night_review.py の PRESET_NAME と一致する（文字列の比較）
'use strict';
const { test, before, after } = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const REPO = path.join(__dirname, '..', '..');
const LEARN_DIR = path.join(REPO, 'gui', 'learn');
const NIGHT_PY = path.join(REPO, 'core', 'cmd', 'mods', 'train', 'night_review.py');

let server = null;
let browser = null;
let page = null;

// {"責務":"night_review.py の PRESET_NAME の文字列を、ソースから読んで取り出す","戻り値":"PRESET_NAME の文字列"}
function readPythonPresetName() {
  const src = fs.readFileSync(NIGHT_PY, 'utf8');
  const m = src.match(/^PRESET_NAME\s*=\s*"([^"]+)"/m);
  assert.ok(m, 'night_review.py に PRESET_NAME が見つかりません');
  return m[1];
}

// {"責務":"学習画面の app.js の組の名前の定数を、ソースから読んで取り出す","戻り値":"NIGHT_REVIEW_PRESET の文字列"}
function readUiPresetName() {
  const src = fs.readFileSync(path.join(LEARN_DIR, 'app.js'), 'utf8');
  const m = src.match(/var NIGHT_REVIEW_PRESET = "([^"]+)";/);
  assert.ok(m, 'app.js に NIGHT_REVIEW_PRESET が見つかりません');
  return m[1];
}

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

// {"責務":"学習画面で学習を開始し、/ops/train に送られた要求の本文を取り出す（送信は途中で止め、学習は動かさない）","引数":{"preset":"選ぶ組の値（空なら使わない）"},"戻り値":"送られた要求の本文（JSON の辞書）"}
async function captureTrainRequest(preset) {
  let body = null;
  await page.route('**/ops/train', (route) => {
    body = JSON.parse(route.request().postData() || '{}');
    route.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ error: 'test-stub' }) });
  });
  await page.fill('#t-dataset', 'data.txt');
  await page.fill('#t-out', 'models/night-test');
  await page.selectOption('#t-night-preset', preset);
  await page.click('#train-start');
  await page.waitForFunction(() => document.getElementById('train-status').className.indexOf('error') >= 0, null, { timeout: 10000 });
  await page.unroute('**/ops/train');
  assert.ok(body, '/ops/train に要求が送られていません（検査で止まった可能性があります）');
  return body;
}

test('(a) 組を選ばない時、送る要求に review_preset のキーが無い（従来と同じ）', async () => {
  const body = await captureTrainRequest('');
  assert.ok(!Object.prototype.hasOwnProperty.call(body, 'review_preset'), '組を選ばない時は review_preset を入れない');
  assert.strictEqual(body.dataset, 'data.txt');
});

test('(b) 組を選ぶと、送る要求の review_preset が夜間コードレビューの名前になる', async () => {
  const name = readUiPresetName();
  const body = await captureTrainRequest(name);
  assert.strictEqual(body.review_preset, '夜間コードレビュー');
  assert.strictEqual(body.review_preset, name);
});

test('(c) 画面の組の名前が night_review.py の PRESET_NAME と一致する（文字列の比較）', async () => {
  const py = readPythonPresetName();
  const ui = readUiPresetName();
  assert.strictEqual(ui, py);
  const shown = await page.$eval('#t-night-preset option:last-child', (o) => o.value);
  assert.strictEqual(shown, py, '選択欄の選択肢の値も同じ名前である');
});
