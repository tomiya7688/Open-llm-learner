// 学習の残り時間の推定（W38・gui/learn/eta_estimate.js）の試験。
// 確かめること: (a) 経過と割合から残りの秒を見込む、(b) 割合が 0 や情報が無い時は null・「推定できません」、
// (c) 完了の時は残り 0 分、(d) 「残り 約 N 分」の切り上げ、(e) 不正な入力で例外にしない。通信と DOM は使わない。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const path = require('path');

const ETA = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'eta_estimate.js'));

test('estimateRemainingSeconds: 経過と割合から残りの秒を直線で見込む', () => {
  // 100 秒で 25%（1/4）進んだ → 残りは 100 × 0.75 ÷ 0.25 = 300 秒
  assert.strictEqual(ETA.estimateRemainingSeconds(100, 25, 100), 300);
  // 半分なら残りは経過と同じ
  assert.strictEqual(ETA.estimateRemainingSeconds(60, 50, 100), 60);
});

test('estimateRemainingSeconds: 割合が 0 の時は見込めないので null', () => {
  assert.strictEqual(ETA.estimateRemainingSeconds(100, 0, 100), null);
});

test('estimateRemainingSeconds: 情報が無い・不正な時は null', () => {
  assert.strictEqual(ETA.estimateRemainingSeconds(undefined, 10, 100), null);
  assert.strictEqual(ETA.estimateRemainingSeconds(100, undefined, 100), null);
  assert.strictEqual(ETA.estimateRemainingSeconds(100, 10, undefined), null);
  assert.strictEqual(ETA.estimateRemainingSeconds(100, 10, 0), null);
  assert.strictEqual(ETA.estimateRemainingSeconds(-1, 10, 100), null);
  assert.strictEqual(ETA.estimateRemainingSeconds(NaN, 10, 100), null);
  assert.strictEqual(ETA.estimateRemainingSeconds(100, 10, Infinity), null);
  assert.strictEqual(ETA.estimateRemainingSeconds('100', 10, 100), null);
});

test('estimateRemainingSeconds: 完了（step が steps 以上）の時は残り 0 秒', () => {
  assert.strictEqual(ETA.estimateRemainingSeconds(100, 100, 100), 0);
  assert.strictEqual(ETA.estimateRemainingSeconds(100, 120, 100), 0);
});

test('remainingText: 見込めた時は「残り 約 N 分」（1 秒でもあれば切り上げ）', () => {
  // 残り 300 秒 → 5 分
  assert.strictEqual(ETA.remainingText(100, 25, 100), '残り 約 5 分');
  // 残り 61 秒 → 2 分（切り上げ）
  assert.strictEqual(ETA.remainingText(61, 50, 100), '残り 約 2 分');
  // 残り 1 秒 → 1 分
  assert.strictEqual(ETA.remainingText(1, 50, 100), '残り 約 1 分');
});

test('remainingText: 完了の時は残り 約 0 分', () => {
  assert.strictEqual(ETA.remainingText(100, 100, 100), '残り 約 0 分');
});

test('remainingText: 見込めない時は「残り時間は推定できません」', () => {
  assert.strictEqual(ETA.remainingText(100, 0, 100), '残り時間は推定できません');
  assert.strictEqual(ETA.remainingText(undefined, undefined, undefined), '残り時間は推定できません');
  assert.strictEqual(ETA.remainingText(100, 10, 0), '残り時間は推定できません');
});

// W43: 残り時間は一つだけ出す。サーバーの eta_seconds（整えた文字）を優先し、無い時だけ推定を出す。
test('chooseRemainingText: サーバーの文字があればそれだけを返し、推定は足さない', () => {
  assert.strictEqual(ETA.chooseRemainingText('残り約 2分0秒', 100, 25, 100), '残り約 2分0秒');
  assert.strictEqual(ETA.chooseRemainingText('残り約 2分0秒', undefined, undefined, undefined), '残り約 2分0秒');
});

test('chooseRemainingText: サーバーの文字が無い時だけ推定（「残り 約 N 分」か「推定できません」）を出す', () => {
  assert.strictEqual(ETA.chooseRemainingText('', 100, 25, 100), '残り 約 5 分');
  assert.strictEqual(ETA.chooseRemainingText(undefined, 100, 0, 100), '残り時間は推定できません');
  assert.strictEqual(ETA.chooseRemainingText(null, 100, 25, 100), '残り 約 5 分');
});

test('chooseRemainingText: 結果は必ず一つの文字列（残り時間の行が二つにならない）', () => {
  const out = ETA.chooseRemainingText('残り約 1分0秒', 100, 25, 100);
  assert.strictEqual(typeof out, 'string');
  assert.strictEqual(out.split('残り').length - 1, 1);
});

test('app.js: 残り時間を parts に入れるのは一箇所だけ（eta_seconds と推定を二重に出さない）', () => {
  const fs = require('fs');
  const src = fs.readFileSync(path.join(__dirname, '..', '..', 'gui', 'learn', 'app.js'), 'utf8');
  const pushes = src.split('\n').filter((l) => /parts\.push\(.*(残り約|remainingText|chooseRemainingText)/.test(l));
  assert.strictEqual(pushes.length, 1, '残り時間の push は一つだけのはず: ' + pushes.join(' | '));
  assert.ok(src.includes('OllEtaEstimate.chooseRemainingText(serverEta'));
});
