// 学習画面の補助機能（第十三陣の 4 個: U3804・U3805・U3807・U3808）の入力欄の検査。
// 確かめること: (a) 4 個すべてが UTILITY_FIELDS・UTILITY_TITLES・UTILITY_OPS にあり、skip は無い（r12 と同じ形）、
// (b) 欄の名前・表示名・型が決まった形で、欄の名前が重複しない、(c) UTILITY_OPS に一度ずつ入り、要求の形が Python 側の op と合う。
// 通信と画面は使わない。実行: cd tools/gui && node --test test_utility_fields_r13.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const panel = require('../../gui/learn/utility_panel.js');

// 第十三陣の op の名前（画面の op 名は utility_ を付ける）
const R13_NAMES = ['modelfile', 'model_card_md', 'lr_pick', 'stability'];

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

for (const name of R13_NAMES) {
  const op = `utility_${name}`;
  test(`R13 ${op} の入力欄の形`, () => {
    // 4 個すべてが UTILITY_FIELDS に定義されていること（skip は使わない）
    assert.ok(Object.prototype.hasOwnProperty.call(panel.UTILITY_FIELDS, op), `${op} が UTILITY_FIELDS にある`);
    checkFields(panel.UTILITY_FIELDS[op]);
    // 表示名（UTILITY_TITLES）が空でない文字列であること
    assert.ok(typeof panel.UTILITY_TITLES[op] === 'string' && panel.UTILITY_TITLES[op].length > 0, `${op} の表示名がある`);
    // op の一覧に入っていること
    assert.ok(panel.UTILITY_OPS.indexOf(op) >= 0, `${op} が UTILITY_OPS にある`);
  });
}

test('R13 4 個の op は UTILITY_OPS に重複なく、一度ずつ入る', () => {
  const names = R13_NAMES.map((n) => `utility_${n}`);
  assert.strictEqual(new Set(names).size, names.length);
  for (const op of names) {
    assert.strictEqual(panel.UTILITY_OPS.filter((x) => x === op).length, 1, `${op} は一度だけ入る`);
  }
});

test('R13 modelfile の必須欄は gguf_path だけで、SYSTEM とパラメータは省略できる', () => {
  const chk = panel.validateUtility('utility_modelfile', { gguf_path: '/m/out.gguf', system_prompt: '', parameters: '' });
  assert.strictEqual(chk.ok, true, JSON.stringify(chk.errors));
  assert.deepStrictEqual(chk.req, { gguf_path: '/m/out.gguf' });
});

test('R13 model_card_md は五つの項目を必須にして info に送る', () => {
  const v = { name: 'm', base_model: 'b', purpose: 'p', data_summary: 'd', limits: 'l' };
  const chk = panel.validateUtility('utility_model_card_md', v);
  assert.strictEqual(chk.ok, true);
  assert.deepStrictEqual(chk.req, { info: v });
  const miss = panel.validateUtility('utility_model_card_md', { ...v, limits: ' ' });
  assert.strictEqual(miss.ok, false);
  assert.ok(miss.errors.limits);
});

test('R13 lr_pick は候補の件数の上限と点数の形を確かめる', () => {
  const nine = JSON.stringify([1, 2, 3, 4, 5, 6, 7, 8, 9]);
  const over = panel.validateUtility('utility_lr_pick', { candidates: nine, scores: '{}' });
  assert.ok(over.errors.candidates, '9 件は拒否する');
  const badScore = panel.validateUtility('utility_lr_pick', { candidates: '[0.1]', scores: '{"0.1": "x"}' });
  assert.ok(badScore.errors.scores, '点数が数でなければ拒否する');
});

test('R13 stability は比率を入力した時だけ送り、正の数でなければ拒否する', () => {
  const none = panel.validateUtility('utility_stability', { outputs: '["a", "bb"]', max_len_ratio: '' });
  assert.strictEqual(none.ok, true);
  assert.deepStrictEqual(none.req, { outputs: ['a', 'bb'] });
  const set = panel.validateUtility('utility_stability', { outputs: '["a"]', max_len_ratio: '2.5' });
  assert.deepStrictEqual(set.req, { outputs: ['a'], max_len_ratio: 2.5 });
  const neg = panel.validateUtility('utility_stability', { outputs: '["a"]', max_len_ratio: '-1' });
  assert.ok(neg.errors.max_len_ratio);
});
