// 操作結果の表示文（gui/learn/op_result_view.js）の試験。
// null・スカラー・7 件の配列・オブジェクト・空の配列・入れ子の六つ（と非オブジェクトの入力）で、表示の形を確かめる。
// 実行: node tools/gui/test_op_result_view.js  成功時は「OK <件数>件」を出す。
'use strict';
const path = require('path');
const assert = require('assert');

const V = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'op_result_view.js'));
const fmt = V.formatOpResult;

// {"責務":{"cases":"試験の名前と検査の関数の組を並べる"},"処理":["各ケースを順に実行し、失敗したら例外を投げる"],"引数":{},"戻り値":"なし","エラー":"失敗したケースの例外をそのまま上げる"}
const cases = [
  ['null は結果はありません', () => {
    assert.strictEqual(fmt('学習', null), '【学習】結果はありません');
  }],
  ['スカラーは key: value の一行（数・文字列・真偽）', () => {
    assert.strictEqual(
      fmt('学習', { loss: 0.25, name: 'abc', done: true }),
      '【学習】\nloss: 0.25\nname: abc\ndone: true'
    );
  }],
  ['7 件の配列は件数と先頭 5 件だけを 、 で並べる', () => {
    assert.strictEqual(
      fmt('一覧', { items: ['a', 'b', 'c', 'd', 'e', 'f', 'g'] }),
      '【一覧】\nitems: 件数: 7、a、b、c、d、e'
    );
  }],
  ['オブジェクトは展開せず {…} にする', () => {
    assert.strictEqual(
      fmt('設定', { cfg: { lr: 0.1, epochs: 3 } }),
      '【設定】\ncfg: {…}'
    );
  }],
  ['空の配列は件数 0 だけを出す', () => {
    assert.strictEqual(fmt('一覧', { items: [] }), '【一覧】\nitems: 件数: 0');
  }],
  ['入れ子は上位キーだけを一行にし、中身を展開しない', () => {
    assert.strictEqual(
      fmt('結果', { outer: { inner: [1, 2, 3] }, ok: 1 }),
      '【結果】\nouter: {…}\nok: 1'
    );
  }],
  ['非オブジェクト（文字列・配列・数）は結果はありません', () => {
    assert.strictEqual(fmt('操作', 'text'), '【操作】結果はありません');
    assert.strictEqual(fmt('操作', [1, 2]), '【操作】結果はありません');
    assert.strictEqual(fmt('操作', 3), '【操作】結果はありません');
  }],
  ['配列の要素がオブジェクトや配列なら {…} と […] にする', () => {
    assert.strictEqual(
      fmt('一覧', { rows: [{ a: 1 }, [2], 'x'] }),
      '【一覧】\nrows: 件数: 3、{…}、[…]、x'
    );
  }],
];

// {"責務":{"run":"各ケースを実行し、通った件数を数える"},"処理":["ケースごとに実行し、失敗は表示して数えない"],"引数":{},"戻り値":"{passed, failed} の件数","エラー":"例外は個別に捕まえて表示する"}
function run() {
  let passed = 0;
  let failed = 0;
  for (const [name, fn] of cases) {
    try {
      fn();
      passed += 1;
    } catch (e) {
      failed += 1;
      console.log('NG ' + name + '\n' + (e && e.message ? e.message : String(e)));
    }
  }
  return { passed: passed, failed: failed };
}

const result = run();
if (result.failed === 0) {
  console.log('OK ' + result.passed + '件');
  process.exitCode = 0;
} else {
  console.log('NG ' + result.failed + '件（通過 ' + result.passed + '件）');
  process.exitCode = 1;
}
