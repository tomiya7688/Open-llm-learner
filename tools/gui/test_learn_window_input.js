// 学習画面の時間帯（trainall-window）の入力欄を、一括実行ボタンまで通す試験（Z106）。
// 確かめること: (a) 範囲外（25-7・7-24）、開始と終了が同じ（5-5）、形が違う（abc）の入力は、ボタンを押しても /ops/train_all に要求を送らない、
// (b) その時は欄の下の状態表示に、時間帯の案内の文が出る（エラーの色になる）、(c) 正しい入力（22-7）は要求に window として入る（対照の試験）。
// 純粋な部品（parseWindowText）の案内の文も同じ入力で確かめる。サーバーには届かない（/ops/train_all の通信は横取りする）。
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
const RANGE_MSG = '時間帯の時は 0〜23 の範囲で入れてください。';
const SAME_MSG = '時間帯の開始と終了は別の時にしてください。';
const FORM_MSG = '時間帯は 開始-終了 の時で入れてください（例: 22-7）。空にすると時間帯は使いません。';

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

// {"責務":"一括実行の入力欄を有効な値で埋め、時間帯の欄だけを指定の文字列にして、実行ボタンを押す。送られた /ops/train_all の要求と、画面の状態表示の文を返す","引数":{"windowText":"時間帯の欄に入れる文字列"},"戻り値":"Promise<{req, status, isError}>（req は送られた要求の JSON または null、status は状態表示の文、isError は誤りの色の有無）","副作用":"画面の入力欄を書き換え、/ops/train_all の通信を横取りして空の成功応答を返す（サーバーには届かない）"}
async function clickRunWithWindow(windowText) {
  let captured = null;
  await page.route('**/ops/train_all', async (route) => {
    captured = route.request().postDataJSON();
    await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ result: { ok: true, steps: [] } }) });
  });
  await page.evaluate((w) => {
    document.getElementById('t-kind').value = '';
    document.getElementById('trainall-arch').value = 'ngram';
    document.getElementById('trainall-dataset').value = './data/c.txt';
    document.getElementById('trainall-out-dir').value = './models/a';
    document.getElementById('trainall-package-dir').value = './pkg/a';
    document.getElementById('trainall-window').value = w;
    document.getElementById('trainall-export-target').value = '';
    document.getElementById('trainall-export-dir').value = '';
    document.getElementById('trainall-status').textContent = '';
  }, windowText);
  await page.click('#trainall-run');
  // 案内の文が出るまで待つ（誤りの時は同期で出る。正しい時は要求の送信後に「実行しています」の文が出る）
  await page.waitForFunction(() => document.getElementById('trainall-status').textContent !== '');
  const status = await page.textContent('#trainall-status');
  const isError = await page.evaluate(() => document.getElementById('trainall-status').classList.contains('error'));
  await page.unroute('**/ops/train_all');
  return { req: captured, status, isError };
}

test('Z106: 範囲外の時（25-7）は要求を送らず、時間帯の範囲の案内を出す', async () => {
  const r = await clickRunWithWindow('25-7');
  assert.strictEqual(r.req, null, '範囲外の時間帯で /ops/train_all に要求が送られました');
  assert.strictEqual(r.status, RANGE_MSG);
  assert.strictEqual(r.isError, true);
});

test('Z106: 範囲外の時（7-24）も要求を送らず、同じ範囲の案内を出す', async () => {
  const r = await clickRunWithWindow('7-24');
  assert.strictEqual(r.req, null, '範囲外の時間帯で /ops/train_all に要求が送られました');
  assert.strictEqual(r.status, RANGE_MSG);
  assert.strictEqual(r.isError, true);
});

test('Z106: 開始と終了が同じ時（5-5）は要求を送らず、開始と終了は別の時にする案内を出す', async () => {
  const r = await clickRunWithWindow('5-5');
  assert.strictEqual(r.req, null, '開始と終了が同じ時間帯で /ops/train_all に要求が送られました');
  assert.strictEqual(r.status, SAME_MSG);
  assert.strictEqual(r.isError, true);
});

test('Z106: 形が違う時（abc）は要求を送らず、入れ方の案内を出す', async () => {
  const r = await clickRunWithWindow('abc');
  assert.strictEqual(r.req, null, '形の違う時間帯で /ops/train_all に要求が送られました');
  assert.strictEqual(r.status, FORM_MSG);
  assert.strictEqual(r.isError, true);
});

test('Z106: 対照として正しい時間帯（22-7）は要求に window として入り、誤りの色は付かない', async () => {
  const r = await clickRunWithWindow('22-7');
  assert.ok(r.req, '正しい時間帯なのに /ops/train_all の要求が送られていません');
  assert.strictEqual(r.req.window, '22-7');
  assert.strictEqual(r.isError, false);
});

test('Z106: 純粋な部品（parseWindowText）も、範囲外・同じ時・形の違いを誤りとして返す', () => {
  assert.deepStrictEqual(t.parseWindowText('25-7'), { ok: false, value: '', error: RANGE_MSG });
  assert.deepStrictEqual(t.parseWindowText('5-5'), { ok: false, value: '', error: SAME_MSG });
  assert.deepStrictEqual(t.parseWindowText('abc'), { ok: false, value: '', error: FORM_MSG });
});
