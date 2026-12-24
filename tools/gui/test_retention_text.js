// 保持結果の日本語の表示文（gui/learn/retention_text.js）の試験。
// 通常の結果、欠けたキー、空の結果、壊れた入力で例外が出ず行が省かれることを確かめる。
// 実行: node tools/gui/test_retention_text.js  成功時は「OK <件数>件」を出す。失敗時は内容を出して終了コード 1。
'use strict';
const path = require('path');
const assert = require('assert');

const T = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'retention_text.js'));
const summary = T.retentionSummaryText;

// {"責務":{"cases":"試験の名前と検査の関数の組を並べる"},"処理":["各ケースを順に実行し、失敗したら例外を投げる"],"引数":{},"戻り値":"なし","エラー":"失敗したケースの例外をそのまま上げる"}
const cases = [
  ['通常の結果は三つの行を出す', function () {
    assert.strictEqual(summary({
      keep: ['a.pt', 'b.pt'], delete: ['c.pt'],
      max_count: 2, max_bytes: 4096, delete_bytes: 1024,
    }), '保存する数: 2 件\n上限: 2 件、4096 バイト\n削除の予定: 1 件（1024 バイト）');
  }],
  ['削除の容量が無ければ件数だけを出す', function () {
    assert.strictEqual(summary({ keep: ['a.pt'], delete: ['b.pt', 'c.pt'] }),
      '保存する数: 1 件\n削除の予定: 2 件');
  }],
  ['上限が片方だけなら、その行だけを出す', function () {
    assert.strictEqual(summary({ keep: [], delete: [], max_bytes: 0 }),
      '保存する数: 0 件\n上限: 0 バイト\n削除の予定: 0 件');
    assert.strictEqual(summary({ keep: ['a.pt'], max_count: 3 }),
      '保存する数: 1 件\n上限: 3 件');
  }],
  ['空の結果（キーが無い）は空文字を返す', function () {
    assert.strictEqual(summary({}), '');
    assert.strictEqual(summary(), '');
    assert.strictEqual(summary(null), '');
  }],
  ['keep が無ければ「保存する数」の行を出さない', function () {
    assert.strictEqual(summary({ delete: ['x.pt'], max_count: 1 }),
      '上限: 1 件\n削除の予定: 1 件');
  }],
  ['delete が無ければ「削除の予定」の行を出さない', function () {
    assert.strictEqual(summary({ keep: ['a.pt'], delete_bytes: 10 }),
      '保存する数: 1 件');
  }],
  ['数でない値・負の値・小数は行を出さず、例外も出さない', function () {
    assert.strictEqual(summary({ keep: 'a.pt', delete: null, max_count: '3', max_bytes: -1 }), '');
    assert.strictEqual(summary({ keep: [], delete: [], max_count: 1.5, delete_bytes: 'x' }),
      '保存する数: 0 件\n削除の予定: 0 件');
    assert.strictEqual(summary({ keep: [], delete: [], delete_bytes: 10.6 }),
      '保存する数: 0 件\n削除の予定: 0 件（11 バイト）');
  }],
  ['配列や文字列など非オブジェクトの入力は空文字を返す', function () {
    assert.strictEqual(summary(['a.pt']), '');
    assert.strictEqual(summary('keep'), '');
    assert.strictEqual(summary(42), '');
  }],
  ['学習画面の配線: 保持の結果の欄と読み込みの順番が index.html にある', function () {
    const fs = require('fs');
    const html = fs.readFileSync(path.join(__dirname, '..', '..', 'gui', 'learn', 'index.html'), 'utf8');
    assert.ok(html.includes('id="ckpt-retention"'), 'ボタン ckpt-retention が無い');
    assert.ok(html.includes('id="retention-summary-result"'), '結果の欄 retention-summary-result が無い');
    const viewAt = html.indexOf('/learn/static/retention_view.js');
    const textAt = html.indexOf('/learn/static/retention_text.js');
    assert.ok(viewAt >= 0 && textAt > viewAt, 'retention_text.js の読み込みが retention_view.js の後に無い');
  }],
  ['学習画面の配線: app.js がボタンと checkpoint_retention_op と文の関数をつなぐ', function () {
    const fs = require('fs');
    const js = fs.readFileSync(path.join(__dirname, '..', '..', 'gui', 'learn', 'app.js'), 'utf8');
    assert.ok(js.includes('getElementById("ckpt-retention").addEventListener("click", showRetentionSummary)'), 'クリックの登録が無い');
    assert.ok(js.includes('callOp("checkpoint_retention_op", chk.req)'), '読むだけの op の呼び出しが無い');
    assert.ok(!js.includes('retentionPlanFromStatus'), '使われなくなった変換が残っている');
    assert.ok(js.includes('helper.retentionSummaryText((res && res.result) || {})'), '文の関数の呼び出しが無い');
  }],
];

let passed = 0;
for (const [name, fn] of cases) {
  try {
    fn();
    passed += 1;
  } catch (err) {
    console.error('NG: ' + name);
    console.error(err && err.message ? err.message : err);
    process.exit(1);
  }
}
console.log('OK ' + passed + '件');
