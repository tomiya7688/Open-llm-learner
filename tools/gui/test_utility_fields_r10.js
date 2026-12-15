// 学習画面の補助機能（U3512）の入力欄の検査。U3501〜U3508 の 8 個の op の入力欄が gui/learn/utility_panel.js の UTILITY_FIELDS にあるかを確かめる。
// 確かめること: (a) 定義がある op は、欄が空でなく、欄の名前が重複せず、欄の名前・表示名・型が決まった形であること、
// (b) 8 個すべてが UTILITY_FIELDS・UTILITY_TITLES・UTILITY_OPS にあり、skip は無い（U3514 で定義を足した後の形）。
// 通信と画面は使わない。実行: cd tools/gui && node --test test_utility_fields_r10.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const panel = require('../../gui/learn/utility_panel.js');

// U3501〜U3508 の op の名前（design: docs/design/user-utilities-10.md）。画面の op 名は utility_ を付ける
const R10_NAMES = [
  'musicxml_read', 'crossref_query', 'barcode_scan', 'moe_gguf_plan',
  'interp_pipeline', 'choreo_steps', 'musicxml_to_abc', 'crossref_to_bibtex',
];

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

for (const name of R10_NAMES) {
  const op = `utility_${name}`;
  test(`U3514 ${op} の入力欄の形`, () => {
    // 8 個すべてが UTILITY_FIELDS に定義されていること（skip は使わない）
    assert.ok(Object.prototype.hasOwnProperty.call(panel.UTILITY_FIELDS, op), `${op} が UTILITY_FIELDS にある`);
    checkFields(panel.UTILITY_FIELDS[op]);
    // 表示名（UTILITY_TITLES）が空でない文字列であること
    assert.ok(typeof panel.UTILITY_TITLES[op] === 'string' && panel.UTILITY_TITLES[op].length > 0, `${op} の表示名がある`);
    // op の一覧に入っていること
    assert.ok(panel.UTILITY_OPS.indexOf(op) >= 0, `${op} が UTILITY_OPS にある`);
  });
}
