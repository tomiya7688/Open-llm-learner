// 学習画面の補助機能の雛形（差し込み・一覧）と記録の表の画面の試験（U4132）。新しい雛形と表の操作の入力欄と、必須の区分が一致していることを確かめる。
// 確かめること: (a) 入力欄の鍵と要求の鍵が一致する、(b) 必須の欄を一つずつ空にすると、その欄の文言が出て要求が作られない、(c) 選択肢と形式の欄が画面の定義どおり、(d) 一覧の op は入力欄が無く空の入力で通る。
// 通信と本物の画面は使わない。実行: cd tools/gui && node --test test_template_table.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const panel = require('../../gui/learn/utility_panel.js');

// 試験する op と、その正常な入力（画面と同じく文字列）、必須の欄（画面の必須の区分）
const CASES = {
  utility_template_render: {
    values: { name: '議事録', values: '{"日付": "1月5日", "件名": "会議"}' },
    required: ['name', 'values'],
  },
  utility_records_table: {
    values: { records: '[{"name": "a", "n": "1"}]', columns: '["name", "n"]', format: 'markdown' },
    required: ['records', 'columns', 'format'],
  },
};

// {"責務":{"blankOut":"正常な入力の欄を一つだけ空（空白）にした入力を作る"},"処理":["入力を複製する","指定の欄を空白だけの文字列にする"],"引数":{"values":"正常な入力の辞書（欄の名前から文字列）","key":"空にする欄の名前"},"戻り値":"空にした欄を含む新しい辞書（元は変えない）","副作用":"なし","エラー":"なし"}
function blankOut(values, key) {
  const out = Object.assign({}, values);
  out[key] = '   ';
  return out;
}

// {"責務":{"assertRefusedAt":"検査が要求を作らず拒否し、指定の欄の文言が errors にあることを確かめる"},"処理":["ok が偽であることを確かめる","req が空であることを確かめる","errors に欄の文言があることを確かめる"],"引数":{"result":"validateUtility の戻り値","key":"文言が出ているべき欄の名前"},"戻り値":"なし（違えば assert で失敗する）","副作用":"なし","エラー":"なし（違えば assert で失敗する）"}
function assertRefusedAt(result, key) {
  assert.strictEqual(result.ok, false, `${key} が空の時は ok が偽`);
  assert.deepStrictEqual(result.req, {}, `${key} が空の時は要求を作らない`);
  assert.ok(typeof result.errors[key] === 'string' && result.errors[key].length > 0, `欄 ${key} の文言が errors にある`);
}

test('入力欄の鍵と要求の鍵が一致し、正常な入力は通る', () => {
  // 画面の欄の鍵（UTILITY_FIELDS）と、検査が作る要求の鍵が同じ集合であることを確かめる
  for (const op of Object.keys(CASES)) {
    const fieldKeys = panel.UTILITY_FIELDS[op].map((f) => f.key).sort();
    assert.deepStrictEqual(fieldKeys, [...CASES[op].required].sort(), `${op} の欄の鍵が必須の区分と一致する`);
    const r = panel.validateUtility(op, CASES[op].values);
    assert.strictEqual(r.ok, true, `${op} の正常な入力は通る`);
    assert.deepStrictEqual(Object.keys(r.req).sort(), fieldKeys, `${op} の要求の鍵が欄の鍵と一致する`);
    assert.deepStrictEqual(r.errors, {}, `${op} は文言を出さない`);
  }
});

test('必須の欄を一つずつ空にすると、その欄の文言が出て要求が作られない', () => {
  // 必須の区分にある欄は、どれか一つでも空なら拒否されることを確かめる
  for (const op of Object.keys(CASES)) {
    for (const key of CASES[op].required) {
      const r = panel.validateUtility(op, blankOut(CASES[op].values, key));
      assertRefusedAt(r, key);
    }
  }
});

test('選択肢と形式の欄は画面の定義どおりで、範囲外の値は拒否される', () => {
  // ひなの選択肢は 9 件で、形式の選択肢は Markdown と CSV の二つ。範囲外の値は、その欄の文言で拒否する
  const nameField = panel.UTILITY_FIELDS.utility_template_render.find((f) => f.key === 'name');
  assert.strictEqual(nameField.kind, 'select', 'ひなの欄は選択の欄');
  assert.strictEqual(nameField.options.length, 9, 'ひなの選択肢は 9 件');
  const formatField = panel.UTILITY_FIELDS.utility_records_table.find((f) => f.key === 'format');
  assert.deepStrictEqual(formatField.options.map((o) => o[0]), ['markdown', 'csv'], '形式の選択肢は markdown と csv');

  const badName = panel.validateUtility('utility_template_render', { name: '存在しない名前', values: '{"a": "b"}' });
  assert.strictEqual(badName.ok, false, 'ひなの名前が範囲外なら拒否');
  assert.ok(typeof badName.errors.name === 'string', 'ひなの欄に文言が出る');

  const badFormat = panel.validateUtility('utility_records_table', { records: '[{"a": "1"}]', columns: '["a"]', format: 'xlsx' });
  assert.strictEqual(badFormat.ok, false, '形式が範囲外なら拒否');
  assert.ok(typeof badFormat.errors.format === 'string', '形式の欄に文言が出る');
});

test('一覧の op は入力欄が無く、空の入力で通る', () => {
  // 雛形の一覧は入力が要らないので、欄の定義は空で、空の入力が正しい入力になることを確かめる
  assert.deepStrictEqual(panel.UTILITY_FIELDS.utility_template_names, [], '一覧の op は欄が無い');
  const r = panel.validateUtility('utility_template_names', {});
  assert.strictEqual(r.ok, true, '一覧は入力が無くても通る');
  assert.deepStrictEqual(r.req, {}, '一覧の要求は空');
});
