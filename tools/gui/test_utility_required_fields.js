// 学習画面の補助機能（V4125）の入力欄の必須項目の試験。必須の欄が空（空白だけを含む）の時は、要求が作られず（req が空・ok が偽）、その欄の文言が errors に入ることを確かめる。
// 確かめること: (a) 全 op で、欄がすべて空の時は要求が作られない、(b) 代表の op の必須の欄を一つずつ空にすると、その欄の文言が出て要求が作られない、(c) 任意の欄を空にしても必須の欄が揃っていれば拒否されない、(d) 既存の op の一覧と欄の定義が全件そろう。
// 通信と画面は使わない。実行: cd tools/gui && node --test test_utility_required_fields.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const panel = require('../../gui/learn/utility_panel.js');

// 必須の欄を確かめる代表の op。values は全欄が揃った正常な入力（画面と同じく文字列）、required は必須の欄の名前、optional は空でもよい欄の名前
const REQUIRED_CASES = {
  utility_unit: {
    values: { value: '1', src: 'inch', dst: 'cm' },
    required: ['value', 'src', 'dst'],
    optional: [],
  },
  utility_deadline: {
    values: { today: '2026-12-01', deadline: '2026-12-31', holidays: '' },
    required: ['today', 'deadline'],
    optional: ['holidays'],
  },
  utility_model_card_md: {
    values: { name: 'm', base_model: 'gpt2', purpose: '文の作成', data_summary: '文例', limits: '長文は不可' },
    required: ['name', 'base_model', 'purpose', 'data_summary', 'limits'],
    optional: [],
  },
  utility_jsonl: {
    // max_chars は空だと拒否される（整数の欄として扱う）。現状の仕様をそのまま確かめる
    values: { text: '{"q": 1}', required_keys: '["q"]', max_chars: '100' },
    required: ['text', 'max_chars'],
    optional: ['required_keys'],
  },
};

// {"責務":{"blankOut":"入力の辞書のうち、指定した欄の値だけを空（または空白だけ）にした辞書を作る"},
//  "処理":["入力の辞書を複製する","指定した欄の値を空文字か空白だけの文字列にする"],
//  "引数":{"values":"正常な入力の辞書（欄の名前 → 文字列）","keys":"空にする欄の名前の配列","blank":"空の値（空文字か空白）"},
//  "戻り値":"空にした欄を含む新しい入力の辞書（元の辞書は変えない）",
//  "副作用":"なし",
//  "エラー":"なし"}
function blankOut(values, keys, blank) {
  const out = Object.assign({}, values);
  for (const k of keys) { out[k] = blank; }
  return out;
}

// {"責務":{"assertRefused":"検査が要求を作らず拒否し、指定した欄の文言が errors に入ることを確かめる"},
//  "処理":["ok が偽であることを確かめる","req が空であることを確かめる（実行されない）","errors に指定の欄の文言があることを確かめる"],
//  "引数":{"result":"validateUtility の戻り値","keys":"文言が出ているべき欄の名前の配列"},
//  "戻り値":"なし（違えば assert で失敗する）",
//  "副作用":"なし",
//  "エラー":"なし（違えば assert で失敗する）"}
function assertRefused(result, keys) {
  assert.strictEqual(result.ok, false, '必須が空の時は ok が偽');
  assert.deepStrictEqual(result.req, {}, '必須が空の時は要求を作らない（実行されない）');
  for (const k of keys) {
    assert.ok(typeof result.errors[k] === 'string' && result.errors[k].length > 0, `欄 ${k} の文言が errors にある`);
  }
}

test('全 op で、欄がすべて空の時は要求が作られない', () => {
  // 既存の op の一覧すべてについて、欄を空にして拒否されることを確かめる（欄の定義が無い op は失敗にする）
  for (const op of panel.UTILITY_OPS) {
    // 入力欄の無い op（ひな形の一覧・プリセットの一覧）は、空の入力が正しい入力なので、欄が空の定義と通ることを確かめる
    if (op === 'utility_template_names' || op === 'preset_list') {
      assert.deepStrictEqual(panel.UTILITY_FIELDS[op], [], `${op} は入力欄が無い`);
      const none = panel.validateUtility(op, {});
      assert.strictEqual(none.ok, true, `${op} は入力が無くても通る`);
      continue;
    }
    assert.ok(Array.isArray(panel.UTILITY_FIELDS[op]) && panel.UTILITY_FIELDS[op].length > 0, `${op} に入力欄の定義がある`);
    const empty = {};
    panel.UTILITY_FIELDS[op].forEach((f) => { empty[f.key] = ''; });
    // 絞り込みが全て省略可の op（監査記録の閲覧）は、空の入力で全件を読む要求になるのが正しい（欄の必須は無い）
    if (op === 'audit_view') {
      const all = panel.validateUtility(op, empty);
      assert.strictEqual(all.ok, true, `${op} は絞り込みが全て省略可`);
      continue;
    }
    const r = panel.validateUtility(op, empty);
    assert.strictEqual(r.ok, false, `${op} は空の入力で実行されない`);
    assert.deepStrictEqual(r.req, {}, `${op} は空の入力で要求を作らない`);
    assert.ok(Object.keys(r.errors).length > 0, `${op} は空の入力で文言を出す`);
  }
});

for (const op of Object.keys(REQUIRED_CASES)) {
  const c = REQUIRED_CASES[op];
  test(`${op} の正常な入力は通り、必須の欄を一つずつ空にすると拒否される`, () => {
    // 正常な入力は要求を作ること（試験の土台を確かめる）
    const base = panel.validateUtility(op, c.values);
    assert.strictEqual(base.ok, true, `${op} の正常な入力は通る: ${JSON.stringify(base.errors)}`);
    // 必須の欄を一つずつ空にすると、その欄の文言が出て実行されないこと（空白だけも同じ扱い）
    for (const k of c.required) {
      assertRefused(panel.validateUtility(op, blankOut(c.values, [k], '')), [k]);
      assertRefused(panel.validateUtility(op, blankOut(c.values, [k], '   ')), [k]);
    }
  });

  test(`${op} は任意の欄を空にしても、必須が揃っていれば拒否されない`, () => {
    // 任意の欄は空でもよいこと（必須を増やしすぎていないことの確認）
    for (const k of c.optional) {
      const r = panel.validateUtility(op, blankOut(c.values, [k], ''));
      assert.strictEqual(r.ok, true, `${op} の任意の欄 ${k} を空にしても通る: ${JSON.stringify(r.errors)}`);
    }
  });
}
