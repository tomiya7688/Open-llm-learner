// 学習の損失の傾きの一行表示（U3306・gui/learn/loss_trend_label.js）の試験。
// 判定の四つの文言（下がっている・止まった・上がっている・データ不足）、損失の列の取り方、不正な入力で例外にしないことを確かめる。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const path = require('path');

const LT = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'loss_trend_label.js'));

// {"責務":{"ev":"progress の EVENT 行を作る"},"引数":{"loss":"損失（省略可）"},"戻り値":"{name, data} の行"}
function ev(loss, step) {
  const data = { step: step };
  if (loss !== undefined) data.loss = loss;
  return { name: 'progress', data: data };
}

// {"責務":{"series":"損失の列から progress の行の列を作る"},"引数":{"losses":"損失の配列"},"戻り値":"EVENT 行の配列"}
function series(losses) {
  return losses.map((l, i) => ev(l, i + 1));
}

test('判定: 直近の平均が前より小さければ下がっている', () => {
  const losses = [4, 4, 4, 4, 4, 2, 2, 2, 2, 2];
  assert.strictEqual(LT.judgeTrend(losses, 5, 0.01), 'down');
  assert.strictEqual(LT.labelFor('down'), '損失: 下がっている');
});

test('判定: 直近の平均が前より大きければ上がっている', () => {
  const losses = [2, 2, 2, 2, 2, 4, 4, 4, 4, 4];
  assert.strictEqual(LT.judgeTrend(losses, 5, 0.01), 'up');
  assert.strictEqual(LT.labelFor('up'), '損失: 上がっている');
});

test('判定: 相対変化が flat_ratio 以下なら止まった（境界は止まったに含める）', () => {
  // 直近 1.0、前 1.0 は変化 0
  assert.strictEqual(LT.judgeTrend([1, 1, 1, 1, 1, 1, 1, 1, 1, 1], 5, 0.01), 'flat');
  // 前 100、直近 99: 相対変化はちょうど 0.01 で止まった
  const edge = [100, 100, 100, 100, 100, 99, 99, 99, 99, 99];
  assert.strictEqual(LT.judgeTrend(edge, 5, 0.01), 'flat');
  assert.strictEqual(LT.labelFor('flat'), '損失: 止まった');
});

test('判定: 損失が足りなければデータ不足（直近と前の両方の区間が要る）', () => {
  assert.strictEqual(LT.judgeTrend([3, 2, 1], 5, 0.01), 'insufficient');
  assert.strictEqual(LT.judgeTrend([1, 2, 3, 4, 5, 6, 7, 8, 9], 5, 0.01), 'insufficient');
  assert.strictEqual(LT.labelFor('insufficient'), '損失: データ不足');
});

test('判定: 古い値は判定に影響しない（末尾の 2 区間だけを見る）', () => {
  const a = [100, 50, 1, 1, 1, 1, 1, 0.5, 0.5, 0.5, 0.5, 0.5];
  const b = [1, 1, 1, 1, 1, 1, 1, 0.5, 0.5, 0.5, 0.5, 0.5];
  assert.strictEqual(LT.judgeTrend(a, 5, 0.01), 'down');
  assert.strictEqual(LT.judgeTrend(b, 5, 0.01), 'down');
});

test('損失の列: data.loss が有限の数の行だけを取る', () => {
  const events = [ev(3, 1), ev(undefined, 2), ev(NaN, 4),
    ev(Infinity, 5), ev('2', 6), ev(2, 7), { name: 'progress' }, null];
  assert.deepStrictEqual(LT.lossSeries(events), [3, 2]);
  assert.deepStrictEqual(LT.lossSeries(undefined), []);
});

test('一行の文言: trainEvents から「損失: 〜」を作る（データ不足の時も一行）', () => {
  assert.strictEqual(LT.trendText([]), '損失: データ不足');
  assert.strictEqual(LT.trendText(series([5, 5, 5, 5, 5, 3, 3, 3, 3, 3])), '損失: 下がっている');
  assert.strictEqual(LT.trendText(series([3, 3, 3, 3, 3, 5, 5, 5, 5, 5])), '損失: 上がっている');
  assert.strictEqual(LT.trendText(series([3, 3, 3, 3, 3, 3, 3, 3, 3, 3])), '損失: 止まった');
});

test('不正な入力で例外にせず、データ不足として扱う', () => {
  assert.strictEqual(LT.judgeTrend('abc', 5, 0.01), 'insufficient');
  assert.strictEqual(LT.judgeTrend([1, 2, 3], 0, 0.01), 'insufficient');
  assert.strictEqual(LT.judgeTrend([1, 2, 3], 1.5, 0.01), 'insufficient');
  assert.strictEqual(LT.judgeTrend([1, 2, 3], 1, 0), 'insufficient');
  assert.strictEqual(LT.labelFor('unknown'), '損失: データ不足');
});

test('既定の値（窓 5・相対 0.01）が表示に使われる', () => {
  assert.strictEqual(LT.WINDOW, 5);
  assert.strictEqual(LT.FLAT_RATIO, 0.01);
});
