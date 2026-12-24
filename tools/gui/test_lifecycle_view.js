// 成果物の段階の操作の結果の表示文（gui/learn/lifecycle_view.js）の試験。
// 確かめること: promote・rollback の新しい正本の行、gc_plan の 0 件と 25 件（20 行の後に「ほか 5 件」）、gc_apply の件数、空の入力と形の違う結果で例外が出ないこと。
// 実行: node tools/gui/test_lifecycle_view.js  成功時は「OK <件数>件」を出す。失敗時は内容を出して終了コード 1。
'use strict';
const path = require('path');
const assert = require('assert');

const V = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'lifecycle_view.js'));
const text = V.lifecycleText;

// {"責務":{"cases":"試験の名前と検査の関数の組を並べる"},"処理":["各ケースを順に実行し、失敗したら例外を投げる"],"引数":{},"戻り値":"なし","エラー":"失敗したケースの例外をそのまま上げる"}
const cases = [
  ['昇格: 新しい正本の名前（昇格したファイル）と退避の件数を出す', function () {
    assert.strictEqual(text({ result: { promoted: ['model.pt', 'config.json'], backed_up: ['old.pt'] } }),
      '新しい正本: model.pt、config.json\n退避先に元の正本を 1 件残しました');
  }],
  ['昇格: 退避が無ければ退避の行を出さず、包まれていない形も受け付ける', function () {
    assert.strictEqual(text({ promoted: ['model.pt'], backed_up: [] }), '新しい正本: model.pt');
  }],
  ['巻き戻し: 戻した後の正本の名前を出す。0 件なら説明を出す', function () {
    assert.strictEqual(text({ result: { restored: ['model.pt'] } }), '新しい正本: model.pt');
    assert.strictEqual(text({ result: { restored: [] } }), '戻したファイルはありません');
  }],
  ['整理の計画 0 件: 削除候補なしの一行だけにする', function () {
    assert.strictEqual(text({ result: { keep: ['a'], delete: [], protected: [] } }), '削除候補: なし');
  }],
  ['整理の計画 25 件: 件数の行・20 行の一覧・「ほか 5 件」にする', function () {
    const files = [];
    for (let i = 1; i <= 25; i++) { files.push('run' + i + '.pt'); }
    const out = text({ result: { keep: [], delete: files, protected: [] } }).split('\n');
    assert.strictEqual(out[0], '削除候補: 25 件（実際には消しません）');
    assert.strictEqual(out[1], 'run1.pt');
    assert.strictEqual(out[20], 'run20.pt');
    assert.strictEqual(out[21], 'ほか 5 件');
    assert.strictEqual(out.length, 22);
  }],
  ['整理の計画 20 件ちょうど: 「ほか」の行は出さない', function () {
    const files = [];
    for (let i = 1; i <= 20; i++) { files.push('r' + i); }
    const out = text({ result: { keep: [], delete: files } }).split('\n');
    assert.strictEqual(out.length, 21);
    assert.ok(out.indexOf('ほか 0 件') < 0 && out[20] === 'r20');
  }],
  ['整理の実行: 消した件数を出す', function () {
    assert.strictEqual(text({ result: { deleted: ['a', 'b', 'c'] } }), '削除: 3 件');
    assert.strictEqual(text({ result: { deleted: [] } }), '削除: 0 件');
  }],
  ['空の入力・形の違う結果で例外を出さず、説明の文を返す', function () {
    assert.strictEqual(text(null), '結果がありません');
    assert.strictEqual(text(undefined), '結果がありません');
    assert.strictEqual(text({}), '結果を読めませんでした');
    assert.strictEqual(text({ result: 'x' }), '結果を読めませんでした');
    assert.strictEqual(text({ result: { deleted: 'not-a-list' } }), '削除: 0 件');
  }],
];

let failed = 0;
for (const [name, fn] of cases) {
  try {
    fn();
  } catch (err) {
    failed += 1;
    console.error('NG ' + name + '\n' + (err && err.message ? err.message : err));
  }
}

if (failed > 0) {
  console.error('FAIL ' + failed + '件 / ' + cases.length + '件');
  process.exit(1);
}
console.log('OK ' + cases.length + '件');
