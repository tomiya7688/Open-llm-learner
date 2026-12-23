// 学習画面の補助機能の追加の 12 個（入力欄の定義と検査）の試験。gui/learn/utility_panel.js の純粋な部品だけを使う（通信と画面は使わない）。
// 確かめること: (a) 12 個すべてが UTILITY_FIELDS にあり、欄の名前・表示名・型が決まっている、(b) 正常系の入力で要求の形が想定どおりになる、
// (c) 必須の欄を空にすると validateUtility の errors に欄の名前が入る、(d) 省略可の欄を空にしても要求は作られる。
// 実行: cd tools/gui && node --test test_utility_panel_extra.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const panel = require('../../gui/learn/utility_panel.js');

// 追加の 12 個の op の名前（LEARN_OPS の名前と同じく _op を含む）
const EXTRA_OPS = [
  'utility_batch_fit_op',
  'utility_bracket_balance_op',
  'utility_char_split_op',
  'utility_classify_char_op',
  'utility_close_brackets_suffix_op',
  'utility_code_comment_strip_op',
  'utility_code_token_split_op',
  'utility_csv_column_consistency_op',
  'utility_date_format_ja_op',
  'utility_dms_to_decimal_op',
  'utility_eta_op',
  'utility_export_filename_op',
];

// 入力欄の型として認める名前（utility_panel.js の field() で使われている型）
const KINDS = ['text', 'textarea', 'number', 'integer', 'json', 'select'];

// 12 個の op の正常系の入力（欄の値は画面と同じく文字列）と、期待する要求
const CASES = {
  utility_batch_fit_op: {
    values: { free_bytes: '8589934592', bytes_per_sample: '4194304', reserve_bytes: '1073741824' },
    req: { free_bytes: 8589934592, bytes_per_sample: 4194304, reserve_bytes: 1073741824 },
  },
  utility_bracket_balance_op: {
    values: { text: '(a[b]{c})' },
    req: { text: '(a[b]{c})' },
  },
  utility_char_split_op: {
    values: { text: '猫ab', mode: 'inventory' },
    req: { text: '猫ab', mode: 'inventory' },
  },
  utility_classify_char_op: {
    values: { ch: '猫' },
    req: { ch: '猫' },
  },
  utility_close_brackets_suffix_op: {
    values: { text: 'f(a, [1, 2' },
    req: { text: 'f(a, [1, 2' },
  },
  utility_code_comment_strip_op: {
    values: { language: 'python', text: 'x = 1  # 注釈' },
    req: { language: 'python', text: 'x = 1  # 注釈' },
  },
  utility_code_token_split_op: {
    values: { text: 'total = count + 1' },
    req: { text: 'total = count + 1' },
  },
  utility_csv_column_consistency_op: {
    values: { text: '名前,年齢\n太郎,20', delimiter: ';' },
    req: { text: '名前,年齢\n太郎,20', delimiter: ';' },
  },
  utility_date_format_ja_op: {
    values: { year: '2026', month: '12', day: '14' },
    req: { year: 2026, month: 12, day: 14 },
  },
  utility_dms_to_decimal_op: {
    values: { degrees: '35', minutes: '40', seconds: '12.5', hemisphere: 'N' },
    req: { degrees: 35, minutes: 40, seconds: 12.5, hemisphere: 'N' },
  },
  utility_eta_op: {
    values: { done_steps: '30', total_steps: '100', elapsed_s: '120' },
    req: { done_steps: 30, total_steps: 100, elapsed_s: 120 },
  },
  utility_export_filename_op: {
    values: { model: ' my-model ', version: 'v1' },
    req: { model: 'my-model', version: 'v1' },
  },
};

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

// {"責務":"欄の表示名から、その欄が省略可かを決める（表示名に「省略可」を含む欄は省略できる）","引数":{"field":"入力欄の定義 1 件"},"戻り値":"真偽（省略可なら真）"}
function isOptional(field) {
  return field.label.indexOf('省略可') >= 0;
}

for (const op of EXTRA_OPS) {
  const c = CASES[op];

  test(`${op} の入力欄の形（UTILITY_FIELDS に定義があり、名前・表示名・型が決まっている）`, () => {
    assert.ok(Object.prototype.hasOwnProperty.call(panel.UTILITY_FIELDS, op), `${op} が UTILITY_FIELDS にある`);
    checkFields(panel.UTILITY_FIELDS[op]);
    // 正常系の入力の欄が、定義の欄とぴったり一致すること（欄の抜けや余りを見つける）
    const defined = panel.UTILITY_FIELDS[op].map((f) => f.key).sort();
    assert.deepStrictEqual(Object.keys(c.values).sort(), defined, `${op} の試験の入力と欄が一致する`);
  });

  test(`${op} の正常系の入力で、要求が想定どおりに作られる`, () => {
    const r = panel.validateUtility(op, c.values);
    assert.strictEqual(r.ok, true, `${op} は正常系で通る: ${JSON.stringify(r.errors)}`);
    assert.deepStrictEqual(r.req, c.req, `${op} の要求の形`);
  });

  test(`${op} の必須の欄を空にすると、errors に欄の名前が入り要求は作られない`, () => {
    const required = panel.UTILITY_FIELDS[op].filter((f) => !isOptional(f));
    assert.ok(required.length > 0, `${op} に必須の欄が一つ以上ある`);
    for (const f of required) {
      const values = Object.assign({}, c.values, { [f.key]: '' });
      const r = panel.validateUtility(op, values);
      assert.strictEqual(r.ok, false, `${op}: 必須の欄 ${f.key} が空なら拒否される`);
      assert.strictEqual(Object.keys(r.req).length, 0, `${op}: 拒否時は要求を作らない`);
      assert.ok(typeof r.errors[f.key] === 'string' && r.errors[f.key].length > 0,
        `${op}: 欄 ${f.key} の文言が errors に入る`);
    }
  });

  test(`${op} の省略可の欄を空にしても、要求は作られる（省略された項目は要求に入らない）`, () => {
    const optional = panel.UTILITY_FIELDS[op].filter((f) => isOptional(f));
    for (const f of optional) {
      const values = Object.assign({}, c.values, { [f.key]: '' });
      const r = panel.validateUtility(op, values);
      assert.strictEqual(r.ok, true, `${op}: 省略可の欄 ${f.key} を空にしても通る: ${JSON.stringify(r.errors)}`);
      assert.ok(!Object.prototype.hasOwnProperty.call(r.req, f.key), `${op}: 省略された ${f.key} は要求に入らない`);
    }
  });
}

test('追加の 12 個は validateUtility の op 名の検査で未知の名前として拒否されない', () => {
  for (const op of EXTRA_OPS) {
    const r = panel.validateUtility(op, {});
    assert.ok(!(r.errors && r.errors.op), `${op} は既知の op として扱われる`);
  }
});

test('選択欄の値は一覧にないと拒否される（char_split・dms_to_decimal・code_comment_strip）', () => {
  let r = panel.validateUtility('utility_char_split_op', { text: 'a', mode: 'other' });
  assert.strictEqual(r.ok, false);
  assert.ok(r.errors.mode, 'mode の文言');

  r = panel.validateUtility('utility_dms_to_decimal_op', { degrees: '35', minutes: '40', seconds: '1', hemisphere: 'X' });
  assert.strictEqual(r.ok, false);
  assert.ok(r.errors.hemisphere, 'hemisphere の文言');

  r = panel.validateUtility('utility_code_comment_strip_op', { language: 'ruby', text: 'x' });
  assert.strictEqual(r.ok, false);
  assert.ok(r.errors.language, 'language の文言');
});

test('1 文字の欄は 2 文字以上を拒否し、CSV の区切り文字も 1 文字に限る', () => {
  let r = panel.validateUtility('utility_classify_char_op', { ch: '猫猫' });
  assert.strictEqual(r.ok, false);
  assert.ok(r.errors.ch, 'ch の文言');

  r = panel.validateUtility('utility_csv_column_consistency_op', { text: 'a,b', delimiter: ',,' });
  assert.strictEqual(r.ok, false);
  assert.ok(r.errors.delimiter, 'delimiter の文言');
});

test('整数の欄に小数や文字を入れると拒否される（date_format_ja・eta）', () => {
  let r = panel.validateUtility('utility_date_format_ja_op', { year: '2026.5', month: '12', day: '14' });
  assert.strictEqual(r.ok, false);
  assert.ok(r.errors.year, 'year の文言');

  r = panel.validateUtility('utility_eta_op', { done_steps: 'abc', total_steps: '100', elapsed_s: '120' });
  assert.strictEqual(r.ok, false);
  assert.ok(r.errors.done_steps, 'done_steps の文言');
});
