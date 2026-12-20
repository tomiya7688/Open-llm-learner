// 学習画面の容量の見積もり（H07・gui/learn/budget_estimate.js）の試験。
// 確かめること: (a) 式が checkpoint_budget_estimate.estimate_budget と同じ（合計バイトと GB の 10 の 9 乗換算）、
// (b) 0 件・0 バイトは合計 0、(c) 不正な入力（空・負・小数・符号・文字・bool 相当）は理由つきで止まる、
// (d) 安全な整数を超える合計は正確に出さない、(e) 画面の欄と app.js の配線が揃っている。通信と本物の画面は使わない。
// 実行: node --test tools/gui/test_budget_estimate.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');

const BUD = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'budget_estimate.js'));

const GUI_LEARN = path.join(__dirname, '..', '..', 'gui', 'learn');

test('estimateBudget: 合計バイト = 世代数 × 1 件のバイト、GB は 10 の 9 乗で割る（estimate_budget と同じ式）', () => {
  // 3 世代 × 1000000000 バイト = 3000000000 バイト = 3 GB
  const r = BUD.estimateBudget(3, 1000000000);
  assert.strictEqual(r.ok, true);
  assert.strictEqual(r.totalBytes, 3000000000);
  assert.strictEqual(r.totalGb, 3);
  // 文字列の入力（画面の欄の値）も同じ結果
  const s = BUD.estimateBudget(' 2 ', '500');
  assert.strictEqual(s.ok, true);
  assert.strictEqual(s.totalBytes, 1000);
  assert.strictEqual(s.totalGb, 1000 / 1000000000);
});

test('estimateBudget: 0 件または 0 バイトは合計 0（保存しない設定）', () => {
  assert.deepStrictEqual(
    [BUD.estimateBudget(0, 1000).totalBytes, BUD.estimateBudget(5, 0).totalBytes],
    [0, 0]
  );
  assert.strictEqual(BUD.estimateBudget(0, 0).totalGb, 0);
});

test('estimateBudget: 空・負・小数・符号・文字・bool 相当は理由つきで止まる', () => {
  const bad = [
    ['', 10], ['   ', 10], [undefined, 10], [null, 10],
    [-1, 10], ['-1', 10], [1.5, 10], ['1.5', 10], ['+3', 10], ['abc', 10],
    [true, 10], [false, 10], [3, 'x'], [3, -5], [3, 2.5],
  ];
  for (const [a, b] of bad) {
    const r = BUD.estimateBudget(a, b);
    assert.strictEqual(r.ok, false, '不正な入力が通った: ' + JSON.stringify([a, b]));
    assert.strictEqual(r.totalBytes, null);
    assert.strictEqual(r.totalGb, null);
    assert.ok(r.error.length > 0, '理由の文が無い: ' + JSON.stringify([a, b]));
  }
});

test('estimateBudget: 空の欄は「入力してください」、型の誤りは「整数で入力」と理由を分ける', () => {
  assert.match(BUD.estimateBudget('', 10).error, /入力してください/);
  assert.match(BUD.estimateBudget(3, 'x').error, /整数で入力/);
  assert.match(BUD.estimateBudget(-2, 10).error, /0 以上の整数/);
});

test('estimateBudget: 安全な整数を超える合計は正確な値として出さない', () => {
  // 2^53 を超えると桁が落ちるので、誤りとして止める
  const r = BUD.estimateBudget(Number.MAX_SAFE_INTEGER, 2);
  assert.strictEqual(r.ok, false);
  assert.match(r.error, /大きすぎ/);
  // 入力そのものが安全な整数の範囲外でも止まる
  assert.strictEqual(BUD.estimateBudget('9007199254740993', 1).ok, false);
});

test('budgetText: 計算できたら「合計 N バイト（約 X GB）」、誤りなら理由の文を返す', () => {
  assert.strictEqual(BUD.budgetText(3, 1000000000), '合計 3000000000 バイト（約 3.000 GB）');
  assert.strictEqual(BUD.budgetText(1, 1), '合計 1 バイト（約 0.000 GB）');
  assert.strictEqual(BUD.budgetText('', 1), '保存する世代の数を入力してください。');
});

test('BYTES_PER_GB は 10 の 9 乗（GiB ではない）', () => {
  assert.strictEqual(BUD.BYTES_PER_GB, 10 ** 9);
});

test('画面の配線: index.html に欄と結果の欄があり、budget_estimate.js を読み込む', () => {
  const html = fs.readFileSync(path.join(GUI_LEARN, 'index.html'), 'utf8');
  for (const id of ['bgt-count', 'bgt-size', 'bgt-result', 'budget-form']) {
    assert.ok(html.includes('id="' + id + '"'), '欄が無い: ' + id);
  }
  const scriptAt = html.indexOf('/learn/static/budget_estimate.js');
  const appAt = html.indexOf('/learn/static/app.js');
  assert.ok(scriptAt > 0 && scriptAt < appAt, 'budget_estimate.js は app.js より前に読む');
});

test('画面の配線: app.js は欄の入力で OllBudgetEstimate を使い、サーバーの op を呼ばない', () => {
  const js = fs.readFileSync(path.join(GUI_LEARN, 'app.js'), 'utf8');
  assert.ok(js.includes('OllBudgetEstimate.budgetText'));
  assert.ok(js.includes('"bgt-count"') && js.includes('"bgt-size"') && js.includes('"bgt-result"'));
  // 見積もりは画面側の計算だけ。この節の中で ops への通信を足していないこと
  const start = js.indexOf('renderBudgetEstimate()');
  const end = js.indexOf('// ---- 比較（U1201）');
  const block = js.slice(start, end);
  assert.ok(!/\/ops\//.test(block) && !/fetch\(/.test(block), '見積もりの節で通信している');
});
