// 深い検証の報告の表示（validation_report_view.js の validationReportText）の試験。通信と画面は使わない。
// 確かめること: (a) 全体の正解率と件数の行、(b) 区分ごとの行、(c) 頻出の誤り組の行、(d) 入力長のずれの行、(e) 件数 0 で正解率なし、(f) 誤りや区分が無い時の行、(g) 報告が無い時は一行の案内。
// 失敗があれば終了コード 1。実行: node tools/gui/test_validation_report_view.js
'use strict';
const assert = require('node:assert');
const V = require('../../gui/learn/validation_report_view.js');

const report = {
  total: 4,
  correct: 3,
  accuracy: 0.75,
  bucket_accuracy: {
    '短い': { count: 2, correct: 2, accuracy: 1.0 },
    '長い': { count: 2, correct: 1, accuracy: 0.5 },
  },
  top_error_pairs: [{ gold: '猫', pred: '犬', count: 1 }],
  drift: { mean_length: 12.5, reference_mean_length: 10, reference_min: 3, reference_max: 40, outside_ratio: 0.25 },
};

const cases = [
  ['(a) 全体の正解率と件数の行が先頭に出る', () => {
    const lines = V.validationReportText(report);
    assert.strictEqual(lines[0], '全体の正解率: 75.0%（3 / 4 件）');
  }],
  ['(b) 区分ごとの正解率が区分の順に一行ずつ出る', () => {
    const lines = V.validationReportText(report);
    assert.strictEqual(lines[1], '長さ 短い: 正解率 100.0%（2 件）');
    assert.strictEqual(lines[2], '長さ 長い: 正解率 50.0%（2 件）');
  }],
  ['(c) 頻出の誤り組が「正解 → 予測」と件数で出る', () => {
    const lines = V.validationReportText(report);
    assert.strictEqual(lines[3], '誤り 「猫」→「犬」: 1 件');
  }],
  ['(d) 最後の行は入力長のずれ（平均・参照・範囲外の割合）', () => {
    const lines = V.validationReportText(report);
    assert.strictEqual(lines[lines.length - 1], '入力の長さ: 平均 12.5 文字（参照の平均 10.0 文字）、参照の範囲外 25.0%');
    assert.strictEqual(lines.length, 5);
  }],
  ['(e) 件数 0 では正解率が「なし」になり、件数も出ない', () => {
    const empty = { total: 0, correct: 0, accuracy: null, bucket_accuracy: {}, top_error_pairs: [], drift: { mean_length: null, reference_mean_length: 10, outside_ratio: null } };
    const lines = V.validationReportText(empty);
    assert.strictEqual(lines[0], '全体の正解率: なし（0 / 0 件）');
    assert.strictEqual(lines[1], '区分ごとの結果はありません');
    assert.strictEqual(lines[2], '誤りはありません');
    assert.strictEqual(lines[3], '入力の長さ: 平均 なし 文字（参照の平均 10.0 文字）、参照の範囲外 なし');
  }],
  ['(f) 報告が辞書でない時は一行の案内を返す', () => {
    assert.deepStrictEqual(V.validationReportText(null), ['検証の結果がありません']);
    assert.deepStrictEqual(V.validationReportText('x'), ['検証の結果がありません']);
    assert.deepStrictEqual(V.validationReportText(undefined), ['検証の結果がありません']);
  }],
  ['(g) 区分と誤り組の欄が無い形でも落ちず、欠けた項目は「なし」で出す', () => {
    const lines = V.validationReportText({ total: 2, correct: 2, accuracy: 1 });
    assert.strictEqual(lines[0], '全体の正解率: 100.0%（2 / 2 件）');
    assert.strictEqual(lines[1], '区分ごとの結果はありません');
    assert.strictEqual(lines[2], '誤りはありません');
    assert.strictEqual(lines[3], '入力の長さ: 平均 なし 文字（参照の平均 なし 文字）、参照の範囲外 なし');
  }],
];

let failed = 0;
for (const [name, fn] of cases) {
  try {
    fn();
    console.log('ok - ' + name);
  } catch (err) {
    failed += 1;
    console.log('not ok - ' + name + '\n  ' + err.message);
  }
}
console.log(`# ${cases.length - failed} / ${cases.length} passed`);
if (failed > 0) { process.exitCode = 1; }
