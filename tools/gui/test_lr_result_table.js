// 学習画面の学習率の比較の結果の表（U3905）の試験。utility_panel.js の lrResultRows（行の作成）を確かめる。
// 確かめること: (a) 点数の小さい順に並ぶ、(b) best_lr と同じ学習率だけ「最良」になる、(c) 有限でない点数は除く、
// (d) scores が無い・オブジェクトでない時は空の一覧、(e) 行は表の形（tableFromPayload）として通る。通信と DOM は使わない。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const panel = require('../../gui/learn/utility_panel.js');

test('lrResultRows: 点数の小さい順に並び、項目は 学習率・点数・最良 になる', () => {
  const rows = panel.lrResultRows({ best_lr: 0.0003, scores: { '0.001': 0.42, '0.0003': 0.37 } });
  assert.deepStrictEqual(rows, [
    { '学習率': '0.0003', '点数': '0.37', '最良': '最良' },
    { '学習率': '0.001', '点数': '0.42', '最良': '' },
  ]);
});

test('lrResultRows: best_lr と一致する学習率だけ最良になり、一致が無ければ誰も最良にならない', () => {
  const rows = panel.lrResultRows({ best_lr: 0.5, scores: { '0.1': 1, '0.2': 2 } });
  assert.strictEqual(rows.filter((r) => r['最良'] === '最良').length, 0);
  assert.strictEqual(rows.length, 2);
});

test('lrResultRows: 有限でない点数の学習率は表から除く', () => {
  const rows = panel.lrResultRows({ best_lr: 0.1, scores: { '0.1': 0.2, '0.2': 'x', '0.3': null } });
  assert.deepStrictEqual(rows.map((r) => r['学習率']), ['0.1']);
});

test('lrResultRows: scores が無い・オブジェクトでない・結果が空の時は空の一覧', () => {
  assert.deepStrictEqual(panel.lrResultRows({ best_lr: 0.1 }), []);
  assert.deepStrictEqual(panel.lrResultRows({ best_lr: 0.1, scores: [0.1, 0.2] }), []);
  assert.deepStrictEqual(panel.lrResultRows(null), []);
  assert.deepStrictEqual(panel.lrResultRows(undefined), []);
});

test('lrResultRows: 行は tableFromPayload で表の形になる（列名と本文の文字列）', () => {
  const rows = panel.lrResultRows({ best_lr: 0.001, scores: { '0.001': 0.42, '0.0003': 0.37 } });
  const t = panel.tableFromPayload(rows);
  assert.deepStrictEqual(t.columns, ['学習率', '点数', '最良']);
  assert.deepStrictEqual(t.rows[1], ['0.001', '0.42', '最良']);
});

test('lrResultRows: 元の結果の値を書き換えない', () => {
  const result = { best_lr: 0.1, scores: { '0.1': 0.2 } };
  panel.lrResultRows(result);
  assert.deepStrictEqual(result, { best_lr: 0.1, scores: { '0.1': 0.2 } });
});

test('lrResultRows: 点数が空（scores が空のオブジェクト）なら空の表になり、表の形も作らない', () => {
  assert.deepStrictEqual(panel.lrResultRows({ best_lr: 0.1, scores: {} }), []);
  assert.strictEqual(panel.tableFromPayload([]), null);
});

test('lrResultRows: 点数が 4 件のとき、点数の小さい順に並び、最良は点数が最小の一件だけ', () => {
  const rows = panel.lrResultRows({
    best_lr: 0.001,
    scores: { '0.01': 0.5, '0.1': 0.9, '0.001': 0.2, '0.0001': 0.7 },
  });
  assert.deepStrictEqual(rows.map((r) => r['点数']), ['0.2', '0.5', '0.7', '0.9']);
  assert.deepStrictEqual(rows.map((r) => r['最良']), ['最良', '', '', '']);
});
