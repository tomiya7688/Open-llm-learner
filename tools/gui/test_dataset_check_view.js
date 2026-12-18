// 学習画面の入力データの検査（W39）の試験。gui/learn/dataset_check_view.js の純粋な関数を確かめる（通信と画面は使わない）。
// 確かめること: (a) 空のパスと未知の種類は送らない、(b) 正しい入力は dataset_check の要求になる、
// (c) 種類ごとの結果（件数・文字数・ラベル・重複・壊れた行・警告）が日本語の行になる、(d) 結果が無い時は返らなかった旨になる、
// (e) op の名前がサーバー側の dataset_check（trainer.py の OPS）と一致する。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const dcv = require('../../gui/learn/dataset_check_view.js');

test('空のパスと未知の種類は要求を作らず、理由を返す', () => {
  const empty = dcv.buildDatasetCheckRequest('text', '   ');
  assert.strictEqual(empty.ok, false);
  assert.strictEqual(empty.req, null);
  assert.match(empty.error, /パス/);
  const unknown = dcv.buildDatasetCheckRequest('audio', './a.wav');
  assert.strictEqual(unknown.ok, false);
  assert.strictEqual(unknown.req, null);
  assert.match(unknown.error, /種類/);
});

test('正しい入力は、前後の空白を除いた dataset_check の要求になる', () => {
  const chk = dcv.buildDatasetCheckRequest('labelled', '  ./data/train.tsv ');
  assert.strictEqual(chk.ok, true);
  assert.deepStrictEqual(chk.req, { kind: 'labelled', path: './data/train.tsv' });
});

test('テキストと画像の結果は、文字数・行数・件数・チャネルの行になる', () => {
  const text = dcv.summarizeDatasetCheck({ kind: 'dataset_check', result: { kind: 'text', result: { bytes: 12, distinct_bytes: 5, lines: 2 } } });
  assert.ok(text.includes('文字数（バイト数）: 12'));
  assert.ok(text.includes('改行の数（行数の目安）: 2'));
  const img = dcv.summarizeDatasetCheck({ result: { kind: 'images', result: { examples: 3, channels: 1 } } });
  assert.ok(img.includes('件数（組の数）: 3'));
  assert.ok(img.includes('チャネル数: 1（1 は濃淡、3 は色）'));
});

test('ラベル付きの結果は、件数・ラベルごとの件数・重複・壊れた行（行番号）を出す', () => {
  const lines = dcv.summarizeDatasetCheck({ result: { kind: 'labelled', result: {
    rows: 4, labels: { pos: 3, neg: 1 }, duplicates: 1, bad_lines: [5, 9], warnings: ['ラベル neg は 1 件しかありません'],
  } } });
  assert.ok(lines.includes('正しい行の件数: 4'));
  assert.ok(lines.includes('ラベルごとの件数: neg: 1 件、pos: 3 件'));
  assert.ok(lines.includes('重複した行: 1 件'));
  assert.ok(lines.includes('壊れた行: 2 件（行番号 5, 9）'));
  assert.ok(lines.includes('警告: ラベル neg は 1 件しかありません'));
});

test('結果が無い・形が違う時は、返らなかった旨の一行になる', () => {
  assert.deepStrictEqual(dcv.summarizeDatasetCheck({}), ['検査の結果が返りませんでした']);
  assert.deepStrictEqual(dcv.summarizeDatasetCheck(null), ['検査の結果が返りませんでした']);
});

test('op の名前は、サーバー側の OPS に登録された dataset_check と一致する', () => {
  assert.strictEqual(dcv.OP_NAME, 'dataset_check');
  const trainer = fs.readFileSync(path.join(__dirname, '..', '..', 'core', 'cmd', 'mods', 'train', 'trainer.py'), 'utf8');
  assert.match(trainer, /"dataset_check": dataset_check_op,/);
});
