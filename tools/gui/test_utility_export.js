// 学習画面の補助機能の書き出し（U3307）の試験。gui/learn/utility_export.js の純粋な関数を確かめる（通信と画面は使わない）。
// 確かめること: (a) CSV の正常系・引用符と改行の扱い、(b) Markdown の正常系・| と改行のエスケープ、
// (c) 形が合わない入力（列名・行・セル型）は Error で拒否される、(d) Python 版（utility_export.py）と同じ期待値になる。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const exp = require('../../gui/learn/utility_export.js');

test('CSV の正常系: 列名の行と行が LF で並び、末尾に改行が付く', () => {
  assert.strictEqual(exp.tableToCsv(['話者', '開始'], [['A', '0'], ['B', '3']]), '話者,開始\nA,0\nB,3\n');
});

test('CSV: 行が無い時は列名の行だけになる', () => {
  assert.strictEqual(exp.tableToCsv(['a'], []), 'a\n');
});

test('CSV: 引用符・カンマ・改行を含むセルは囲まれ、引用符は二重になる', () => {
  const out = exp.tableToCsv(['x', 'y'], [['say "hi"', 'a,b'], ['line1\nline2', 'cr\rhere']]);
  assert.strictEqual(out, 'x,y\n"say ""hi""","a,b"\n"line1\nline2","cr\rhere"\n');
});

test('CSV: 単一の列の空のセルは "" と書かれる（Python 版と同じ）', () => {
  assert.strictEqual(exp.tableToCsv(['only'], [['']]), 'only\n""\n');
});

test('CSV: 複数の列の空のセルは囲まない。null は空文字、整数は十進', () => {
  assert.strictEqual(exp.tableToCsv(['a', 'b'], [[null, 12]]), 'a,b\n,12\n');
  assert.strictEqual(exp.tableToCsv(['a', 'b'], [['', 'z']]), 'a,b\n,z\n');
});

test('Markdown の正常系: 見出し・区切り（---）・本文の行', () => {
  assert.strictEqual(
    exp.tableToMarkdown(['話者', '本文'], [['A', 'こんにちは']]),
    '| 話者 | 本文 |\n| --- | --- |\n| A | こんにちは |\n',
  );
});

test('Markdown: 本文が無い時は見出しと区切りだけになる', () => {
  assert.strictEqual(exp.tableToMarkdown(['a', 'b'], []), '| a | b |\n| --- | --- |\n');
});

test('Markdown: セルの | は \\| になり、列の数が崩れない', () => {
  assert.strictEqual(exp.tableToMarkdown(['a|b'], [['x|y|z']]), '| a\\|b |\n| --- |\n| x\\|y\\|z |\n');
});

test('Markdown: セルの改行（LF・CRLF・CR）は空白になり、行が崩れない', () => {
  const out = exp.tableToMarkdown(['t'], [['1\n2'], ['3\r\n4'], ['5\r6']]);
  assert.strictEqual(out, '| t |\n| --- |\n| 1 2 |\n| 3 4 |\n| 5 6 |\n');
  assert.strictEqual(out.split('\n').length, 6);
});

test('列名が空・空白だけ・配列でない時は拒否される', () => {
  const bad = [[], [''], ['  '], [1], 'ab', null];
  for (const cols of bad) {
    assert.throws(() => exp.tableToCsv(cols, []), Error, `CSV: ${JSON.stringify(cols)}`);
    assert.throws(() => exp.tableToMarkdown(cols, []), Error, `Markdown: ${JSON.stringify(cols)}`);
  }
});

test('行の長さが列名と合わない時は拒否される', () => {
  assert.throws(() => exp.tableToCsv(['a', 'b'], [['only one']]), Error);
  assert.throws(() => exp.tableToMarkdown(['a'], [['x', 'y']]), Error);
});

test('行が配列でない・行の一覧が配列でない時は拒否される', () => {
  assert.throws(() => exp.tableToCsv(['a'], ['xyz']), Error);
  assert.throws(() => exp.tableToMarkdown(['a'], [null]), Error);
  assert.throws(() => exp.tableToCsv(['a'], 'x'), Error);
});

test('セルが小数・真偽値・他の型の時は拒否される', () => {
  for (const bad of [1.5, true, { k: 1 }, [1], undefined]) {
    assert.throws(() => exp.tableToCsv(['a'], [[bad]]), Error, `CSV: ${String(bad)}`);
    assert.throws(() => exp.tableToMarkdown(['a'], [[bad]]), Error, `Markdown: ${String(bad)}`);
  }
});

test('入力の配列は書き換えない', () => {
  const cols = ['a'];
  const rows = [['x']];
  exp.tableToCsv(cols, rows);
  exp.tableToMarkdown(cols, rows);
  assert.deepStrictEqual(cols, ['a']);
  assert.deepStrictEqual(rows, [['x']]);
});

// 結果の JSON から表の形を取り出す関数（utility_panel.js の tableFromPayload）の試験。表の形でない結果は null になる。
const panel = require('../../gui/learn/utility_panel.js');

test('tableFromPayload: 同じ項目名の平らなオブジェクトの一覧は列と行になる（値は文字列）', () => {
  const t = panel.tableFromPayload([{ name: 'a', n: 1, ok: true, memo: null }, { name: 'b', n: 2.5, ok: false, memo: 'x' }]);
  assert.deepStrictEqual(t, {
    columns: ['name', 'n', 'ok', 'memo'],
    rows: [['a', '1', 'true', ''], ['b', '2.5', 'false', 'x']],
  });
});

test('tableFromPayload: 空の一覧・配列でない・項目が違う・入れ子の値は表にしない', () => {
  assert.strictEqual(panel.tableFromPayload([]), null);
  assert.strictEqual(panel.tableFromPayload({ turns: [] }), null);
  assert.strictEqual(panel.tableFromPayload(['x']), null);
  assert.strictEqual(panel.tableFromPayload([{ a: 1 }, { b: 2 }]), null);
  assert.strictEqual(panel.tableFromPayload([{ a: { x: 1 } }]), null);
  assert.strictEqual(panel.tableFromPayload([{ a: [1] }]), null);
  assert.strictEqual(panel.tableFromPayload([{ '': 1 }]), null);
});
