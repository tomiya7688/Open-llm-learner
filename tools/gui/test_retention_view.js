// 保持計画の表示文（gui/learn/retention_view.js）の試験。
// 空の計画、削除候補あり、合計バイトの形式、欠けたフィールド・不正な入力で例外が出ないことを確かめる。
// 実行: node tools/gui/test_retention_view.js  成功時は「OK <件数>件」を出す。失敗時は内容を出して終了コード 1。
'use strict';
const path = require('path');
const assert = require('assert');

const V = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'retention_view.js'));
const text = V.retentionText;
const line = V.retentionLine;

// {"責務":{"cases":"試験の名前と検査の関数の組を並べる"},"処理":["各ケースを順に実行し、失敗したら例外を投げる"],"引数":{},"戻り値":"なし","エラー":"失敗したケースの例外をそのまま上げる"}
const cases = [
  ['空の keep と delete', function () {
    assert.strictEqual(text({ keep: [], delete: [] }),
      '残す: なし\n削除候補: なし');
  }],
  ['削除候補がある時は実際には消さないと明記する', function () {
    assert.strictEqual(text({ keep: ['a.pt', 'b.pt'], delete: ['c.pt'] }),
      '残す: a.pt、b.pt\n削除候補（実際には消しません）: c.pt');
  }],
  ['kept_bytes を「残す合計」の行にする', function () {
    assert.strictEqual(text({ keep: ['a.pt'], delete: [], kept_bytes: 1024 }),
      '残す: a.pt\n残す合計: 1024 バイト\n削除候補: なし');
    assert.strictEqual(text({ keep: [], delete: [], kept_bytes: 0 }),
      '残す: なし\n残す合計: 0 バイト\n削除候補: なし');
    assert.strictEqual(text({ keep: [], delete: [], kept_bytes: 10.6 }),
      '残す: なし\n残す合計: 11 バイト\n削除候補: なし');
  }],
  ['kept_bytes が数でなければ行を出さない', function () {
    assert.strictEqual(text({ keep: [], delete: [], kept_bytes: 'x' }),
      '残す: なし\n削除候補: なし');
    assert.strictEqual(text({ keep: [], delete: [], kept_bytes: NaN }),
      '残す: なし\n削除候補: なし');
  }],
  ['欠けたフィールドや不正な入力で例外を投げない', function () {
    assert.strictEqual(text({}), '残す: なし\n削除候補: なし');
    assert.strictEqual(text(null), '残す: なし\n削除候補: なし');
    assert.strictEqual(text(undefined), '残す: なし\n削除候補: なし');
    assert.strictEqual(text([]), '残す: なし\n削除候補: なし');
    assert.strictEqual(text('abc'), '残す: なし\n削除候補: なし');
    assert.strictEqual(text({ keep: 'a.pt', delete: 5 }), '残す: なし\n削除候補: なし');
  }],
  ['delete だけ欠けていても keep は表示する', function () {
    assert.strictEqual(text({ keep: ['a.pt'] }),
      '残す: a.pt\n削除候補: なし');
  }],
  ['retentionLine: 該当イベントが無ければ空文字', function () {
    assert.strictEqual(line([]), '');
    assert.strictEqual(line([{ name: 'progress', data: { step: 1 } }]), '');
    assert.strictEqual(line(null), '');
    assert.strictEqual(line([{ name: 'checkpoint_retention', data: { keep: 'x', delete: 1, applied: true } }]), '');
  }],
  ['retentionLine: keep 2 delete 1 applied false の一行', function () {
    assert.strictEqual(
      line([{ name: 'checkpoint_retention', data: { keep: 2, delete: 1, applied: false } }]),
      '保持: 残す 2 件・削除候補 1 件（削除はしない）');
  }],
  ['retentionLine: applied true は削除を適用と出す', function () {
    assert.strictEqual(
      line([{ name: 'checkpoint_retention', data: { keep: 3, delete: 0, applied: true } }]),
      '保持: 残す 3 件・削除候補 0 件（削除を適用）');
  }],
  ['retentionLine: 複数あれば最後の出力が勝つ', function () {
    assert.strictEqual(
      line([
        { name: 'checkpoint_retention', data: { keep: 5, delete: 4, applied: true } },
        { name: 'progress', data: { step: 9 } },
        { name: 'checkpoint_retention', data: { keep: 2, delete: 1, applied: false } },
      ]),
      '保持: 残す 2 件・削除候補 1 件（削除はしない）');
  }],
];

let failed = 0;
for (const [name, fn] of cases) {
  try {
    fn();
  } catch (e) {
    failed += 1;
    console.log('not ok - ' + name + '\n' + (e && e.message));
  }
}

if (failed > 0) {
  process.exit(1);
}
console.log('OK ' + cases.length + '件');
