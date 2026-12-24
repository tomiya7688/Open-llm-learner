// gui/chat/attach_check.js（N1）の試験。画像の添付サイズの表示文を確かめる。
// 確かめること: (a) 上限より小さいサイズは「上限内」、(b) 上限ちょうども「上限内」、(c) 上限を超えると MB 付きの「大きすぎます」、
// (d) 上限が 0 は Error（日本語）、(e) サイズが負は Error（日本語）、(f) 上限が負は Error、(g) 小数の MB も書ける。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const check = require('../../gui/chat/attach_check.js');

const LIMIT = 5000000; // 学習側の画像の上限（バイト）

test('上限より小さいサイズは「上限内」になる', () => {
  assert.strictEqual(check.attachCheckText(1000, LIMIT), '上限内');
});

test('上限ちょうどは「上限内」になる', () => {
  assert.strictEqual(check.attachCheckText(LIMIT, LIMIT), '上限内');
});

test('上限を超えると MB 付きの「大きすぎます」になる', () => {
  assert.strictEqual(check.attachCheckText(LIMIT + 1, LIMIT), '大きすぎます（上限 5 MB）');
});

test('上限が 0 の時は日本語の Error になる', () => {
  assert.throws(() => check.attachCheckText(10, 0), (e) => e instanceof Error && e.message.includes('上限は 0 より大きい数'));
});

test('サイズが負の時は日本語の Error になる', () => {
  assert.throws(() => check.attachCheckText(-1, LIMIT), (e) => e instanceof Error && e.message.includes('0 以上の数'));
});

test('上限が負の時も日本語の Error になる', () => {
  assert.throws(() => check.attachCheckText(10, -5), (e) => e instanceof Error && e.message.includes('上限は 0 より大きい数'));
});

test('小数の MB の上限も書ける', () => {
  assert.strictEqual(check.attachCheckText(1500001, 1500000), '大きすぎます（上限 1.5 MB）');
});
