// 学習画面の補助機能（第十四陣の 4 個: U4001・U4002 の学習データの作成の部品）の入力欄の検査と、翻訳の検査結果の表（U4003）の確認。
// 確かめること: (a) 4 個すべてが UTILITY_FIELDS・UTILITY_TITLES・UTILITY_OPS にあり、欄の形が決まっている、(b) 要求の形が Python 側の op と合う、(c) 翻訳の検査の結果を表の行と文言にする。
// 通信と画面は使わない。実行: cd tools/gui && node --test test_utility_fields_r14.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const panel = require('../../gui/learn/utility_panel.js');

// 第十四陣の op の名前（画面の op 名は utility_ を付ける）
const R14_NAMES = ['text_chunks', 'code_records', 'rule_pairs', 'translation_check'];

// 入力欄の型として認める名前（utility_panel.js の field() で使われている型）
const KINDS = ['text', 'textarea', 'number', 'integer', 'json', 'select'];

// {"責務":{"checkFields":"一つの op の入力欄の並びが、名前・表示名・型の決まった形になっているかを確かめる"},
//  "処理":["欄の並びが空でないか確かめる","欄の名前が空でなく、重複が無いか確かめる","表示名が空でない文字列か確かめる","型が KINDS の中にあるか確かめる"],
//  "引数":{"fields":"UTILITY_FIELDS の一つの op の欄の配列"},"戻り値":"なし（形が違えば assert で失敗する）"}
function checkFields(fields) {
  assert.ok(Array.isArray(fields) && fields.length > 0, '入力欄が一つ以上ある');
  const keys = fields.map((f) => f.key);
  for (const f of fields) {
    assert.ok(typeof f.key === 'string' && f.key.length > 0, `欄の名前が空でない文字列: ${JSON.stringify(f)}`);
    assert.ok(typeof f.label === 'string' && f.label.length > 0, `欄 ${f.key} の表示名がある`);
    assert.ok(KINDS.indexOf(f.kind) >= 0, `欄 ${f.key} の型 ${f.kind} は既知の型`);
  }
  assert.strictEqual(new Set(keys).size, keys.length, `欄の名前が重複しない: ${keys.join(',')}`);
}

for (const name of R14_NAMES) {
  const op = `utility_${name}`;
  test(`R14 ${op} の入力欄の形`, () => {
    // 4 個すべてが UTILITY_FIELDS に定義されていること（skip は使わない）
    assert.ok(Object.prototype.hasOwnProperty.call(panel.UTILITY_FIELDS, op), `${op} が UTILITY_FIELDS にある`);
    checkFields(panel.UTILITY_FIELDS[op]);
    // 表示名（UTILITY_TITLES）が空でない文字列であること
    assert.ok(typeof panel.UTILITY_TITLES[op] === 'string' && panel.UTILITY_TITLES[op].length > 0, `${op} の表示名がある`);
    // op の一覧に一度ずつ入っていること
    assert.strictEqual(panel.UTILITY_OPS.filter((x) => x === op).length, 1, `${op} は UTILITY_OPS に一度だけ入る`);
  });
}

test('R14 text_chunks: 字数を省くと既定の値を送らず、文書だけを送る', () => {
  const files = '[{"name": "a.txt", "text": "本文"}]';
  const chk = panel.validateUtility('utility_text_chunks', { files: files, max_chars: '', overlap: '' });
  assert.strictEqual(chk.ok, true, JSON.stringify(chk.errors));
  assert.deepStrictEqual(chk.req, { files: [{ name: 'a.txt', text: '本文' }] });
});

test('R14 text_chunks: 字数を入れると整数で送り、重なりが最大字数以上なら拒否する', () => {
  const files = '[{"name": "a.txt", "text": "本文"}]';
  const ok = panel.validateUtility('utility_text_chunks', { files: files, max_chars: '500', overlap: '50' });
  assert.deepStrictEqual(ok.req, { files: [{ name: 'a.txt', text: '本文' }], max_chars: 500, overlap: 50 });
  const bad = panel.validateUtility('utility_text_chunks', { files: files, max_chars: '100', overlap: '100' });
  assert.strictEqual(bad.ok, false);
  assert.ok(bad.errors.overlap, '重なりが最大字数以上は拒否する');
  // 最大字数だけを入れた時は、既定の重なり 200 と比べる
  const small = panel.validateUtility('utility_text_chunks', { files: files, max_chars: '150', overlap: '' });
  assert.strictEqual(small.ok, false);
  assert.ok(small.errors.overlap);
});

test('R14 text_chunks: 文書がオブジェクトの列でなければ拒否する', () => {
  const chk = panel.validateUtility('utility_text_chunks', { files: '["a.txt"]', max_chars: '', overlap: '' });
  assert.strictEqual(chk.ok, false);
  assert.ok(chk.errors.files);
});

test('R14 code_records: {path, text} の列を送り、空の列は拒否する', () => {
  const chk = panel.validateUtility('utility_code_records', { files: '[{"path": "main.py", "text": "print(1)"}]' });
  assert.strictEqual(chk.ok, true, JSON.stringify(chk.errors));
  assert.deepStrictEqual(chk.req, { files: [{ path: 'main.py', text: 'print(1)' }] });
  const empty = panel.validateUtility('utility_code_records', { files: '[]' });
  assert.strictEqual(empty.ok, false);
  assert.ok(empty.errors.files);
});

test('R14 rule_pairs: ルールのオブジェクトの列を rules として送る', () => {
  const rules = '[{"rule": "丁寧語にする", "examples": [{"input": "行く", "output": "行きます"}]}]';
  const chk = panel.validateUtility('utility_rule_pairs', { rules: rules });
  assert.strictEqual(chk.ok, true, JSON.stringify(chk.errors));
  assert.deepStrictEqual(chk.req, { rules: [{ rule: '丁寧語にする', examples: [{ input: '行く', output: '行きます' }] }] });
  const bad = panel.validateUtility('utility_rule_pairs', { rules: '["丁寧語"]' });
  assert.strictEqual(bad.ok, false);
  assert.ok(bad.errors.rules);
});

test('R14 translation_check: 改行で行に分け、末尾の改行による空の行は除く', () => {
  const v = { lines: '{"src": "猫", "dst": "cat"}\r\n\n{"src": ""}\n' };
  const chk = panel.validateUtility('utility_translation_check', v);
  assert.strictEqual(chk.ok, true, JSON.stringify(chk.errors));
  assert.deepStrictEqual(chk.req, { lines: ['{"src": "猫", "dst": "cat"}', '', '{"src": ""}'] });
});

test('R14 translation_check: 空の入力は拒否する', () => {
  const chk = panel.validateUtility('utility_translation_check', { lines: '  \n ' });
  assert.strictEqual(chk.ok, false);
  assert.ok(chk.errors.lines);
});

test('R14 translationCheckRows: 誤りを行番号と理由の行にし、形が違えば空にする', () => {
  const rows = panel.translationCheckRows({ ok: 1, errors: [{ line: 2, reason: '空行です' }, { line: 3, reason: 'dst は空でない文字列にしてください' }] });
  assert.deepStrictEqual(rows, [
    { '行番号': '2', '理由': '空行です' },
    { '行番号': '3', '理由': 'dst は空でない文字列にしてください' },
  ]);
  assert.deepStrictEqual(panel.translationCheckRows({ ok: 2, errors: [] }), []);
  assert.deepStrictEqual(panel.translationCheckRows(null), []);
});

test('R14 translationCheckSummary: 正しい行の数と誤りの数を文言にする', () => {
  assert.strictEqual(panel.translationCheckSummary({ ok: 3, errors: [{ line: 4, reason: 'x' }] }), '正しい行 3 件、誤り 1 件');
  assert.strictEqual(panel.translationCheckSummary(null), '正しい行 0 件、誤り 0 件');
});
