// 取得の進捗の表示（U3907）の試験。gui/learn/progress_format.js の formatProgress を確かめる。
// 確かめること: (a) 「12.3 MB / 45.0 MB (27%)」の形になる、(b) 完了の時だけ 100%、(c) 全体が不明な時は大きさだけ、
// (d) done が total を超えても 100% で止まる、(e) done が数でない・負の時は拒否される。通信と DOM は使わない。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const { formatProgress } = require('../../gui/learn/progress_format.js');

const MB = 1024 * 1024;

test('formatProgress: 大きさと全体と割合を一行にする', () => {
  assert.strictEqual(formatProgress(12.3 * MB, 45 * MB), '12.3 MB / 45.0 MB (27%)');
});

test('formatProgress: 完了の時だけ 100% になる', () => {
  assert.strictEqual(formatProgress(45 * MB, 45 * MB), '45.0 MB / 45.0 MB (100%)');
  assert.strictEqual(formatProgress(0, 45 * MB), '0.0 MB / 45.0 MB (0%)');
});

test('formatProgress: 全体が不明（0・null）の時は取得済みの大きさだけを出す', () => {
  assert.strictEqual(formatProgress(2 * MB, 0), '2.0 MB（全体の大きさは不明です）');
  assert.strictEqual(formatProgress(2 * MB, null), '2.0 MB（全体の大きさは不明です）');
});

test('formatProgress: done が total を超えても 100% で止まる', () => {
  assert.strictEqual(formatProgress(50 * MB, 45 * MB), '45.0 MB / 45.0 MB (100%)');
});

test('formatProgress: done が数でない・負・有限でない時は拒否する', () => {
  assert.throws(() => formatProgress('1', 10), /0 以上の数/);
  assert.throws(() => formatProgress(-1, 10), /0 以上の数/);
  assert.throws(() => formatProgress(NaN, 10), /0 以上の数/);
});
