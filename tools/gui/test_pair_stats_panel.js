// 学習画面の補助機能の対訳データの統計（utility_pair_stats・H06）の試験。
// 入力欄の定義・要求の作り方・結果の表の行を、gui/learn/utility_panel.js の純粋な部品で確かめる（通信と本物の画面は使わない）。
// 確かめること: (a) op は一覧・表示名・入力欄に一度ずつ入る、(b) 正しい対訳の JSON は pairs の要求になる、
// (c) 空・不正な JSON・形の誤りは errors.pairs に入り、要求は作られない、(d) 空の列は 0 件として通る、
// (e) 結果の表の行は件数・平均・空の件数を並べる、(f) serve_main の許可リストと画面の欄が配線されている。
// 実行: cd tools/gui && node --test test_pair_stats_panel.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const panel = require('../../gui/learn/utility_panel.js');

const OP = 'utility_pair_stats';
const REPO = path.resolve(__dirname, '..', '..');

// 誤りの入力と、誤りの欄の名前（errors.pairs に入ること）
const BAD = [
  ['空の欄', ''],
  ['JSON として読めない', '[[1, 2]'],
  ['一覧でない（オブジェクト）', '{"pairs": []}'],
  ['組が 2 要素でない（1 要素）', '[["猫"]]'],
  ['組が 3 要素', '[["猫", "cat", "x"]]'],
  ['組が一覧でない（文字列）', '["猫と cat"]'],
  ['要素が文字列でない（数）', '[[1, "cat"]]'],
  ['要素が null', '[["猫", null]]'],
];

test('(a) op は UTILITY_OPS・表示名・入力欄に一度ずつ入る', () => {
  assert.strictEqual(panel.UTILITY_OPS.filter((x) => x === OP).length, 1, `${OP} は UTILITY_OPS に一度だけ入る`);
  assert.ok(typeof panel.UTILITY_TITLES[OP] === 'string' && panel.UTILITY_TITLES[OP].length > 0, '表示名がある');
  const fields = panel.UTILITY_FIELDS[OP];
  assert.deepStrictEqual(fields.map((f) => f.key), ['pairs'], '入力欄は pairs の一つだけ');
  assert.strictEqual(fields[0].kind, 'json', '入力欄は JSON');
});

test('(b) 正しい対訳の JSON は pairs の要求になる（空の訳文も通す）', () => {
  const chk = panel.validateUtility(OP, { pairs: '[["猫", "cat"], ["犬", ""]]' });
  assert.strictEqual(chk.ok, true, JSON.stringify(chk.errors));
  assert.deepStrictEqual(chk.req, { pairs: [['猫', 'cat'], ['犬', '']] });
});

test('(c) 不正な入力は errors.pairs に入り、要求は作られない', () => {
  for (const [label, text] of BAD) {
    const chk = panel.validateUtility(OP, { pairs: text });
    assert.strictEqual(chk.ok, false, `${label} は拒否する`);
    assert.ok(typeof chk.errors.pairs === 'string' && chk.errors.pairs.length > 0, `${label} の文言が出る`);
    assert.deepStrictEqual(chk.req, {}, `${label} は要求を作らない`);
  }
});

test('(d) 空の列は 0 件の対訳として通る', () => {
  const chk = panel.validateUtility(OP, { pairs: '[]' });
  assert.strictEqual(chk.ok, true, JSON.stringify(chk.errors));
  assert.deepStrictEqual(chk.req, { pairs: [] });
});

test('(e) 結果の表の行は件数・平均の長さ・空の件数を並べる', () => {
  const rows = panel.pairStatsRows({ count: 2, avg_src_len: 1.5, avg_tgt_len: 2, empty_count: 1 });
  assert.deepStrictEqual(rows.map((r) => r['項目']), [
    '件数', '原文の平均の長さ（文字）', '訳文の平均の長さ（文字）', '空の組の件数',
  ]);
  assert.deepStrictEqual(rows.map((r) => r['値']), ['2', '1.50', '2.00', '1']);
});

test('(e) 形の違う結果は空の表（有限でない値は空文字）', () => {
  assert.deepStrictEqual(panel.pairStatsRows(null), []);
  assert.deepStrictEqual(panel.pairStatsRows('x'), []);
  const rows = panel.pairStatsRows({ count: 0, avg_src_len: NaN, avg_tgt_len: 0.0, empty_count: 0 });
  assert.deepStrictEqual(rows.map((r) => r['値']), ['0', '', '0.00', '0']);
});

test('(f) 許可リストと画面の欄が配線されている', () => {
  const serve = fs.readFileSync(path.join(REPO, 'core/cmd/mods/train/serve_main.py'), 'utf8');
  assert.ok(/LEARN_OPS\s*=\s*LEARN_OPS\s*\+\s*\(\s*"utility_pair_stats",\s*\)/.test(serve), '許可リストに utility_pair_stats がある');
  const html = fs.readFileSync(path.join(REPO, 'gui/learn/index.html'), 'utf8');
  assert.ok(html.includes('id="util-pair-table"'), '結果の欄（util-pair-table）が画面にある');
  const app = fs.readFileSync(path.join(REPO, 'gui/learn/app.js'), 'utf8');
  assert.ok(app.includes('"utility_pair_stats"') && app.includes('pairStatsRows'), 'app.js が結果の表を出す');
});
