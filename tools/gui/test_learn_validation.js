// gui/learn/app.js の入力検査の試験（U491）。学習（validateTrain）と評価（validateEval）の検査を、
// 実際の学習画面（Playwright の Chromium）で呼んで確かめる。通信はしない（/ops/* は呼ばれない）。
// 確かめること: dataset・out_dir の空・空白だけ・型の誤り、相対パスと絶対パスの扱い、上限と下限（長さ・桁数）、
// 誤った値は req に入らない（送られない）こと。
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

// {"責務":"学習の検査を、ブラウザの中の validateTrain で行う","引数":{"v":"入力の辞書（既定からの差分を重ねる）"},"戻り値":"Promise<{ok, req, errors}>"}
function checkTrain(v) {
  return page.evaluate((input) => LearnApp.validateTrain(input), Object.assign(trainBase(), v));
}

// {"責務":"評価の検査を、ブラウザの中の validateEval で行う","引数":{"v":"入力の辞書"},"戻り値":"Promise<{ok, req, errors}>"}
function checkEval(v) {
  return page.evaluate((input) => LearnApp.validateEval(input), v);
}

test('U491: dataset と out_dir が空・空白だけ・文字列でない時は拒否し、req に入れない', async () => {
  for (const key of ['dataset', 'out_dir']) {
    for (const bad of ['', '   ', '\t', null, undefined, 12]) {
      const r = await checkTrain({ [key]: bad });
      assert.strictEqual(r.ok, false, `${key}=${JSON.stringify(bad)}`);
      assert.ok(r.errors[key], `${key} の理由がある`);
      assert.strictEqual(Object.keys(r.req).length, 0, '不正なら req は空');
    }
  }
});

test('U491: dataset と out_dir は前後の空白を除いて送る（中の空白は残す）', async () => {
  const r = await checkTrain({ dataset: '  my data.txt  ', out_dir: '\tmodels/my model\n' });
  assert.strictEqual(r.ok, true);
  assert.strictEqual(r.req.dataset, 'my data.txt');
  assert.strictEqual(r.req.out_dir, 'models/my model');
});

test('U491: 相対パスと絶対パスは書き換えずに送る（解決は学習の側で行う）', async () => {
  for (const p of ['./data/train.txt', '../shared/out', 'models/m', '/abs/path/out', 'C:\\data\\out']) {
    const r = await checkTrain({ dataset: p, out_dir: p });
    assert.strictEqual(r.ok, true, p);
    assert.strictEqual(r.req.dataset, p);
    assert.strictEqual(r.req.out_dir, p);
  }
});

test('U491: 評価の model_dir と dataset は空・空白だけを拒否し、前後の空白を除いて送る', async () => {
  for (const bad of ['', '  ', undefined, null]) {
    const r = await checkEval({ model_dir: bad, dataset: 'v.txt', device: 'auto' });
    assert.strictEqual(r.ok, false, `model_dir=${JSON.stringify(bad)}`);
    assert.strictEqual(Object.keys(r.req).length, 0);
    const r2 = await checkEval({ model_dir: 'models/m', dataset: bad, device: 'auto' });
    assert.strictEqual(r2.ok, false, `dataset=${JSON.stringify(bad)}`);
  }
  const ok = await checkEval({ model_dir: ' models/m ', dataset: ' v.txt ', device: 'cpu' });
  assert.deepStrictEqual(ok.req, { model_dir: 'models/m', dataset: 'v.txt', device: 'cpu' });
});

test('U491: steps・context・batch_size・d_model の上限と下限（長さの範囲）を守る', async () => {
  const cases = [
    ['steps', '1', true], ['steps', '1000000', true], ['steps', '1000001', false], ['steps', '0', false],
    ['context', '1024', true], ['context', '1025', false], ['context', '1', true],
    ['batch_size', '1', true], ['batch_size', '0', false], ['d_model', '1', true], ['n_layer', '0', false],
  ];
  for (const [key, val, want] of cases) {
    const base = key === 'd_model' ? { d_model: '64', n_head: '1' } : { d_model: '64', n_head: '4' }; // d_model=1 は n_head=4 で割れないので 1 にする
    const r = await checkTrain(Object.assign(base, { [key]: val }));
    assert.strictEqual(r.ok, want, `${key}=${val}`);
    if (want) { assert.strictEqual(r.req[key], Number(val)); } else { assert.ok(r.errors[key], `${key}=${val} の理由`); }
  }
});

test('U491: 桁が多すぎる整数は拒否する（Infinity や丸めを送らない）', async () => {
  const huge = '1' + '0'.repeat(400); // Number にすると Infinity になる桁数
  const exact = '9007199254740993'; // 2 の 53 乗を超え、丸めで別の値になる
  for (const key of ['batch_size', 'steps', 'seed', 'n_layer']) {
    for (const val of [huge, exact]) {
      const r = await checkTrain({ [key]: val, d_model: '64', n_head: '4' });
      assert.strictEqual(r.ok, false, `${key}=${val.slice(0, 20)}…`);
      assert.ok(r.errors[key]);
      assert.ok(!('batch_size' in r.req) || Number.isSafeInteger(r.req.batch_size), '送るのは安全な整数だけ');
    }
  }
});

test('U491: seed は 0 から 4294967295 まで、lr は 0 より大きく 1 未満、valid_fraction は 0 以上 0.5 未満', async () => {
  assert.strictEqual((await checkTrain({ seed: '0' })).ok, true);
  assert.strictEqual((await checkTrain({ seed: '4294967295' })).ok, true);
  assert.strictEqual((await checkTrain({ seed: '4294967296' })).ok, false);
  assert.strictEqual((await checkTrain({ seed: '-1' })).ok, false);
  assert.strictEqual((await checkTrain({ lr: '1e-3' })).ok, true);
  assert.strictEqual((await checkTrain({ lr: '0' })).ok, false);
  assert.strictEqual((await checkTrain({ lr: '1' })).ok, false);
  assert.strictEqual((await checkTrain({ lr: 'NaN' })).ok, false);
  assert.strictEqual((await checkTrain({ valid_fraction: '0' })).ok, true);
  assert.strictEqual((await checkTrain({ valid_fraction: '0.5' })).ok, false);
  assert.strictEqual((await checkTrain({ valid_fraction: '-0.1' })).ok, false);
});

test('U491: d_model は n_head で割り切れる時だけ通す。arch・device・precision は既知の語だけ', async () => {
  assert.strictEqual((await checkTrain({ d_model: '30', n_head: '4' })).ok, false);
  assert.strictEqual((await checkTrain({ d_model: '32', n_head: '4' })).ok, true);
  assert.strictEqual((await checkTrain({ arch: 'gru' })).ok, true); // Y81: validateTrain は ngram・gru の両方を受ける
  assert.strictEqual((await checkTrain({ arch: 'lstm' })).ok, true);
  assert.strictEqual((await checkTrain({ device: 'gpu' })).ok, false);
  assert.strictEqual((await checkTrain({ precision: 'fp16' })).ok, false);
  assert.strictEqual((await checkTrain({ precision: 'bf16' })).ok, true);
});

test('U491: resume は真の時だけ送り、真偽でない値は送らない', async () => {
  assert.strictEqual((await checkTrain({ resume: true })).req.resume, true);
  assert.ok(!('resume' in (await checkTrain({ resume: false })).req));
  assert.ok(!('resume' in (await checkTrain({ resume: 'yes' })).req));
});
