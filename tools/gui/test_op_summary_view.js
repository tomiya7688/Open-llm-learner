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
  ['成果物の昇格は操作の種類と件数の行にする（{"result": …} の包みも読む）', () => {
    assert.strictEqual(
      summary('utility_artifact_lifecycle_op', { result: { promoted: ['a.bin', 'b.bin'], backed_up: ['old.bin'] } }),
      '操作: 昇格\n昇格した件数: 2 件\n退避した件数: 1 件'
    );
  }],
  ['成果物の整理の計画は残す件数と削除候補の件数を出す', () => {
    assert.strictEqual(
      summary('utility_artifact_lifecycle_op', { keep: ['r3', 'r4'], delete: ['r1'], protected: [] }),
      '操作: 整理の計画\n残す件数: 2 件\n削除候補の件数: 1 件'
    );
  }],
  ['成果物の整理の実行と巻き戻しは、その種類と件数を出す', () => {
    assert.strictEqual(summary('utility_artifact_lifecycle_op', { deleted: ['r1'] }), '操作: 整理の実行\n削除した件数: 1 件');
    assert.strictEqual(summary('utility_artifact_lifecycle_op', { result: { restored: [] } }), '操作: 巻き戻し\n復元した件数: 0 件');
  }],
  ['成果物の操作で件数の鍵が欠けたら、種類の行だけ出す', () => {
    assert.strictEqual(summary('utility_artifact_lifecycle_op', { promoted: ['a.bin'] }), '操作: 昇格\n昇格した件数: 1 件');
    assert.strictEqual(summary('utility_artifact_lifecycle_op', { promoted: 'x' }), FALLBACK);
  }],
  ['成果物の操作で種類を決める鍵が無い・結果が null なら案内の一行にする', () => {
    assert.strictEqual(summary('utility_artifact_lifecycle_op', { other: 1 }), FALLBACK);
    assert.strictEqual(summary('utility_artifact_lifecycle_op', null), FALLBACK);
  }],
  ['Dataset Mapping の検証は操作の種類の行にする（{"result": …} の包みも読む）', () => {
    assert.strictEqual(
      summary('utility_dataset_mapping', { result: { name: 'qa', input_kind: 'text', output_kind: 'text' } }),
      '操作: 検証'
    );
  }],
  ['Dataset Mapping の推薦は操作の種類の行にする', () => {
    assert.strictEqual(summary('utility_dataset_mapping', { presets: ['proofread-fast'] }), '操作: 推薦');
  }],
  ['Dataset Mapping の対応付けは最初の誤りの文を出す', () => {
    assert.strictEqual(
      summary('utility_dataset_mapping', { result: { rows: [{ a: 1 }], missing: [], bad_types: [2], check: { ok: false, rows: 1, valid: 0, errors: ['2 行目: 列「b」がありません', '3 行目: 列「c」がありません'] } } }),
      '操作: 対応付け\n最初の誤り: 2 行目: 列「b」がありません'
    );
  }],
  ['Dataset Mapping の対応付けで誤りが無ければ、誤りの行は省く', () => {
    assert.strictEqual(
      summary('utility_dataset_mapping', { rows: [], missing: [], bad_types: [], check: { ok: true, rows: 0, valid: 0, errors: [] } }),
      '操作: 対応付け'
    );
  }],
  ['Dataset Mapping で形が合わない結果は案内の一行にする', () => {
    assert.strictEqual(summary('utility_dataset_mapping', { unknown: 1 }), FALLBACK);
    assert.strictEqual(summary('utility_dataset_mapping', null), FALLBACK);
  }],
  ['Preset の一覧は件数の行にする（{"result": …} の包みも読む）', () => {
    assert.strictEqual(summary('utility_user_preset_op', { ok: true, action: 'list', names: ['a', 'b'] }), '操作: 一覧\n保存済みの Preset: 2 件');
    assert.strictEqual(summary('utility_user_preset_op', { result: { ok: true, action: 'list', names: [] } }), '操作: 一覧\n保存済みの Preset: 0 件');
  }],
  ['Preset の保存は保存先、読込は Preset 名の行を足す（config の中身は出さない）', () => {
    assert.strictEqual(
      summary('utility_user_preset_op', { ok: true, action: 'save', path: '/presets/mine.json' }),
      '操作: 保存\n保存先: /presets/mine.json'
    );
    assert.strictEqual(
      summary('utility_user_preset_op', { result: { ok: true, action: 'load', name: 'mine', config: { lr: 0.1 } } }),
      '操作: 読込\nPreset 名: mine'
    );
  }],
  ['Preset で鍵が欠けたら、種類の行だけ出す。未知の action は案内の一行にする', () => {
    assert.strictEqual(summary('utility_user_preset_op', { action: 'list' }), '操作: 一覧');
    assert.strictEqual(summary('utility_user_preset_op', { action: 'delete', names: [] }), FALLBACK);
    assert.strictEqual(summary('utility_user_preset_op', null), FALLBACK);
  }],
  ['設定の解決は変えた項目の件数と名前の行にする（{"result": …} の包みも読む）', () => {
    assert.strictEqual(
      summary('utility_config_resolve_op', { result: { resolved: { lr: 0.1, epochs: 3 }, changed_keys: ['lr', 'epochs'] } }),
      '変えた項目: 2 件\n項目: lr、epochs'
    );
  }],
  ['設定の解決で変えた項目が無ければ 0 件の一行にする', () => {
    assert.strictEqual(summary('utility_config_resolve_op', { resolved: {}, changed_keys: [] }), '変えた項目: 0 件');
  }],
  ['設定の解決で changed_keys が無ければ案内の一行にする', () => {
    assert.strictEqual(summary('utility_config_resolve_op', { resolved: {} }), FALLBACK);
    assert.strictEqual(summary('utility_config_resolve_op', [1]), FALLBACK);
  }],
  ['VRAM の記録の確認は件数と足りなかった件数の行にする（{"result": …} の包みも読む）', () => {
    assert.strictEqual(
      summary('utility_vram_record_op', { action: 'summarize', count: 3, shortage_count: 1, last: { enough: false } }),
      '操作: 記録の確認\n記録の件数: 3 件\n足りなかった件数: 1 件'
    );
    assert.strictEqual(
      summary('utility_vram_record_op', { result: { action: 'summarize', count: 0, shortage_count: 0, last: null } }),
      '操作: 記録の確認\n記録の件数: 0 件\n足りなかった件数: 0 件'
    );
  }],
  ['VRAM の退避の計画は記録の追加を一行にする', () => {
    assert.strictEqual(
      summary('utility_vram_record_op', { action: 'plan', record: { requester: 'a', enough: true } }),
      '操作: 退避の計画を記録\n記録: 追加しました'
    );
    assert.strictEqual(summary('utility_vram_record_op', { action: 'plan' }), '操作: 退避の計画を記録');
  }],
  ['VRAM の記録で件数が数でない・action が不明なら案内の一行にする', () => {
    assert.strictEqual(summary('utility_vram_record_op', { action: 'summarize' }), FALLBACK);
    assert.strictEqual(summary('utility_vram_record_op', { action: 'other', count: 1, shortage_count: 0 }), FALLBACK);
  }],
  ['未知の op は、新しく対応を足した後も案内の一行にする', () => {
    assert.strictEqual(summary('utility_dataset_mapping_v2', { presets: [] }), FALLBACK);
    assert.strictEqual(summary('utility_artifact_lifecycle', { promoted: [] }), FALLBACK);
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
