// 学習画面の補助機能（第十一陣・第十二陣の 17 個）の入力欄の検査。第十一陣の 9 個（U3601〜U3609）と第十二陣の 8 個（U3610〜U3617）の入力欄が gui/learn/utility_panel.js の UTILITY_FIELDS にあるかを確かめる。
// 確かめること: (a) 定義がある op は、欄が空でなく、欄の名前が重複せず、欄の名前・表示名・型が決まった形であること、
// (b) 17 個すべてが UTILITY_FIELDS・UTILITY_TITLES・UTILITY_OPS にあり、skip は無い（r10 と同じ形）。
// 通信と画面は使わない。実行: cd tools/gui && node --test test_utility_fields_r12.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const panel = require('../../gui/learn/utility_panel.js');

// 第十一陣（U3601〜U3609）と第十二陣（U3610〜U3617）の op の名前。画面の op 名は utility_ を付ける
const R12_NAMES = [
  'win_record', 'wind', 'attendance', 'period_span', 'setlist', 'serial', 'yield', 'sport_pace', 'repair_log',
  'reading_list', 'frame_size', 'observation_log', 'proof_log', 'process_log', 'reorder_list', 'sales_period', 'order_slip',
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

for (const name of R12_NAMES) {
  const op = `utility_${name}`;
  test(`R12 ${op} の入力欄の形`, () => {
    // 17 個すべてが UTILITY_FIELDS に定義されていること（skip は使わない）
    assert.ok(Object.prototype.hasOwnProperty.call(panel.UTILITY_FIELDS, op), `${op} が UTILITY_FIELDS にある`);
    checkFields(panel.UTILITY_FIELDS[op]);
    // 表示名（UTILITY_TITLES）が空でない文字列であること
    assert.ok(typeof panel.UTILITY_TITLES[op] === 'string' && panel.UTILITY_TITLES[op].length > 0, `${op} の表示名がある`);
    // op の一覧に入っていること
    assert.ok(panel.UTILITY_OPS.indexOf(op) >= 0, `${op} が UTILITY_OPS にある`);
  });
}

test('R12 17 個の op は UTILITY_OPS に重複なく、一度ずつ入る', () => {
  // 17 個の名前が UTILITY_OPS に重複なく入っていること
  const names = R12_NAMES.map((n) => `utility_${n}`);
  assert.strictEqual(new Set(names).size, names.length);
  for (const op of names) {
    assert.ok(panel.UTILITY_OPS.filter((x) => x === op).length === 1, `${op} は一度だけ入る`);
  }
});
