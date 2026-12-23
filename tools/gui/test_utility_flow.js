// 学習画面の補助機能の「入力欄 → 要求 → 結果の表示」の流れを、通信と画面なしで確かめる試験（G103）。
// 確かめること: (a) 必須の欄を空にすると validateUtility が errors に欄の文言を入れ、要求は作られない、
// (b) 正常な入力では要求が想定どおりの欄の値になり、op の名前が errors.op で拒否されない、
// (c) formatOpResult が結果から非空の平文を作り、見出しに op の名前と結果のキーを含む、
// (d) formatOpResult は null と undefined の結果で例外を投げず「結果はありません」を返す。
// 実行: node tools/gui/test_utility_flow.js  （終了コード 0 が成功。追加の依存は無い）
'use strict';
const assert = require('node:assert');
const path = require('node:path');

const ROOT = path.resolve(__dirname, '..', '..');
const panel = require(path.join(ROOT, 'gui', 'learn', 'utility_panel.js'));
const view = require(path.join(ROOT, 'gui', 'learn', 'op_result_view.js'));

// 試験の対象の 3 個の op（UTILITY_FIELDS にある名前）
const OPS = ['utility_eta_op', 'utility_dms_to_decimal_op', 'utility_classify_char_op'];

// 正常な入力（画面と同じく文字列）と、期待する要求の欄の値
const VALID = {
  utility_eta_op: {
    values: { done_steps: '30', total_steps: '100', elapsed_s: '120' },
    req: { done_steps: 30, total_steps: 100, elapsed_s: 120 },
  },
  utility_dms_to_decimal_op: {
    values: { degrees: '35', minutes: '40', seconds: '12.5', hemisphere: 'N' },
    req: { degrees: 35, minutes: 40, seconds: 12.5, hemisphere: 'N' },
  },
  utility_classify_char_op: {
    values: { ch: '猫' },
    req: { ch: '猫' },
  },
};

// 操作の結果の見本（画面で受け取る形に近いオブジェクト）
const SAMPLE_RESULT = {
  utility_eta_op: { eta_s: 210, rate_per_s: 0.25 },
  utility_dms_to_decimal_op: { decimal: 35.6700 },
  utility_classify_char_op: { kind: 'kanji' },
};

let passed = 0;
let failed = 0;

// {"責務":"一件の試験を実行し、結果を ok / not ok の一行で出す","処理":["関数を実行する","成功なら ok の行を出して件数を増やす","失敗なら not ok と理由を出して件数を増やす"],"引数":{"name":"試験の名前","fn":"試験の関数"},"戻り値":"なし","副作用":"標準出力に一行出す","エラー":"fn の例外は捕まえて not ok にする","補足":"途中で止めず全件を走らせる"}
function check(name, fn) {
  try {
    fn();
    passed += 1;
    console.log('ok - ' + name);
  } catch (e) {
    failed += 1;
    console.log('not ok - ' + name + ': ' + (e && e.message ? e.message.split('\n')[0] : String(e)));
  }
}

// (a) 必須の欄を空にすると検査が誤りを返し、要求は作られない
for (const op of OPS) {
  check('(a) 空の必須欄は検査で拒否される: ' + op, () => {
    const fields = panel.UTILITY_FIELDS[op];
    assert.ok(Array.isArray(fields) && fields.length > 0, '欄の定義がある');
    const values = Object.assign({}, VALID[op].values);
    const key = fields[0].key;
    values[key] = '';
    const r = panel.validateUtility(op, values);
    assert.strictEqual(r.ok, false, '空の欄は ok=false');
    assert.ok(typeof r.errors[key] === 'string' && r.errors[key] !== '', 'errors.' + key + ' に文言がある');
    assert.deepStrictEqual(r.req, {}, '要求は作られない');
  });
}

// (b) 正常な入力では要求が想定どおりの欄の値になる
for (const op of OPS) {
  check('(b) 正常な入力で要求の欄が想定どおりになる: ' + op, () => {
    const r = panel.validateUtility(op, VALID[op].values);
    assert.strictEqual(r.ok, true, '誤り: ' + JSON.stringify(r.errors));
    assert.ok(!('op' in r.errors), 'op の名前は拒否されない');
    assert.deepStrictEqual(r.req, VALID[op].req);
  });
}

// (c) 結果から非空の平文を作り、見出しに op の名前と結果のキーを含む
for (const op of OPS) {
  check('(c) formatOpResult が op の名前と結果のキーを含む文字列を返す: ' + op, () => {
    const result = SAMPLE_RESULT[op];
    const text = view.formatOpResult(op, result);
    assert.strictEqual(typeof text, 'string');
    assert.ok(text.length > 0, '空でない');
    assert.ok(text.includes(op), '見出しに op の名前がある');
    for (const key of Object.keys(result)) {
      assert.ok(text.includes(key), '結果のキー ' + key + ' が含まれる');
    }
  });
}

// (d) null と undefined の結果で例外を投げない
for (const op of OPS) {
  for (const bad of [null, undefined]) {
    check('(d) 結果が ' + String(bad) + ' でも例外を投げない: ' + op, () => {
      let text;
      assert.doesNotThrow(() => { text = view.formatOpResult(op, bad); });
      assert.strictEqual(typeof text, 'string');
      assert.ok(text.includes('結果はありません'), '結果はありませんを返す');
    });
  }
}

console.log('');
console.log(failed === 0 ? 'ok ' + passed + '件' : 'not ok ' + failed + '件 失敗（成功 ' + passed + '件）');
process.exit(failed === 0 ? 0 : 1);
