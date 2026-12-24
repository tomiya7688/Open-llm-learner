// 補助機能の結果の要点（gui/learn/op_summary_view.js の opSummaryText）の試験。
// 確かめること: 対応する op の要点の行、{"result": …} の包みの有無、null・空のオブジェクト・未知の op は案内の一行になること。
// 実行: node tools/gui/test_op_summary_view.js  全部通れば「OK <件数>件」、一つでも失敗すれば終了コード 1。
'use strict';
const path = require('path');
const assert = require('assert');

const V = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'op_summary_view.js'));
const summary = V.opSummaryText;
const FALLBACK = '結果: 件数などは表示できません（JSON を見てください）';

// {"責務":{"cases":"試験の名前と検査の関数の組を並べる"},"処理":["各ケースを順に実行し、失敗したら件数を数える"],"引数":{},"戻り値":"なし","エラー":"失敗したケースは名前と理由を標準エラーに出す"}
const cases = [
  ['残り時間は四捨五入した秒数の一行にする', () => {
    assert.strictEqual(summary('utility_eta_op', { eta_seconds: 12.4 }), '残り時間: 約 12 秒');
  }],
  ['残り時間が null（完了が 0）なら不明の一行にする', () => {
    assert.strictEqual(summary('utility_eta_op', { eta_seconds: null }), '残り時間: 不明（完了の数が 0 のため）');
  }],
  ['文字の分割は文字数、一覧は種類の数を出す', () => {
    assert.strictEqual(summary('utility_char_split_op', { chars: ['あ', 'い', 'う'] }), '文字数: 3');
    assert.strictEqual(summary('utility_char_split_op', { inventory: [['あ', 2], ['い', 1]] }), '種類: 2 種類');
  }],
  ['支払い・期限は区分ごとの件数を四行にする（{"result": …} の包みも読む）', () => {
    const r = { result: { summary: { overdue: [1], this_week: [1, 2], next_month: [], later: [1, 2, 3] } } };
    assert.strictEqual(
      summary('utility_bill_due_op', r),
      '期限切れ: 1 件\n今週: 2 件\n来月: 0 件\nそれ以降: 3 件'
    );
  }],
  ['列数の揃い方は判定・行数・不一致の件数・理由を出す', () => {
    assert.strictEqual(
      summary('utility_csv_column_consistency_op', { result: { 判定: '不一致', 列数: 3, 行数: 4, 不一致: [2], 理由: '列数の違う行がある' } }),
      '判定: 不一致\n行数: 4\n不一致の行: 1 件\n理由: 列数の違う行がある'
    );
  }],
  ['括弧の不一致は位置を 1 始まりの文字目で出す', () => {
    assert.strictEqual(
      summary('utility_bracket_balance_op', { result: { 判定: '不一致', 位置: 4, 文字: ')', 理由: '閉じ括弧に対応する開き括弧がない' } }),
      '判定: 不一致\n位置: 5 文字目\n理由: 閉じ括弧に対応する開き括弧がない'
    );
  }],
  ['取得計画は取得先（repo / filename）と保存先の二行にする（{"result": …} の包みも読む）', () => {
    const r = { result: { plan: { repo: 'owner/name', filename: 'model.safetensors', dest_dir: '/data/models', revision: 'main' } } };
    assert.strictEqual(summary('utility_hf_fetch_plan_op', r), '取得: owner/name / model.safetensors\n保存先: /data/models');
  }],
  ['取得計画でキーが欠けたら、その部分だけ省く（推測で埋めない）', () => {
    assert.strictEqual(summary('utility_hf_fetch_plan_op', { plan: { repo: 'owner/name' } }), '取得: owner/name');
    assert.strictEqual(summary('utility_hf_fetch_plan_op', { plan: { dest_dir: '/data' } }), '保存先: /data');
    assert.strictEqual(summary('utility_hf_fetch_plan_op', { plan: { revision: 'main' } }), FALLBACK);
  }],
  ['取得計画で plan が無い・非オブジェクトなら案内の一行にする', () => {
    assert.strictEqual(summary('utility_hf_fetch_plan_op', {}), FALLBACK);
    assert.strictEqual(summary('utility_hf_fetch_plan_op', { plan: 'x' }), FALLBACK);
    assert.strictEqual(summary('utility_hf_fetch_plan_op', null), FALLBACK);
  }],
  ['未知の op は案内の一行にする', () => {
    assert.strictEqual(summary('utility_no_such_op', { a: 1 }), FALLBACK);
  }],
  ['結果が null の対応 op は案内の一行にする', () => {
    assert.strictEqual(summary('utility_eta_op', null), FALLBACK);
  }],
  ['結果が空のオブジェクトでも対応できない時は案内の一行にする', () => {
    assert.strictEqual(summary('utility_char_split_op', {}), FALLBACK);
    assert.strictEqual(summary('utility_bill_due_op', {}), FALLBACK);
  }],
  ['配列や文字列の結果は例外を投げず案内の一行にする', () => {
    assert.strictEqual(summary('utility_eta_op', [1, 2]), FALLBACK);
    assert.strictEqual(summary('utility_csv_column_consistency_op', 'x'), FALLBACK);
  }],
];

let pass = 0;
let fail = 0;
for (const [name, fn] of cases) {
  try {
    fn();
    pass += 1;
  } catch (e) {
    fail += 1;
    process.stderr.write('FAIL: ' + name + '\n  ' + (e && e.message) + '\n');
  }
}

if (fail > 0) {
  process.stderr.write('NG ' + fail + '件失敗 / ' + cases.length + '件\n');
  process.exit(1);
}
process.stdout.write('OK ' + pass + '件\n');
