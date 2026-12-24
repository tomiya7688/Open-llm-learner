// 層の一覧の日本語の表示文（gui/learn/layer_list_text.js・Z216）の試験。
// 確かめること: (a) 大きい順に並び MB が小数 1 桁、(b) 合計の行、(c) 空の一覧、(d) 同じ大きさの順は保たれる、(e) 型・範囲が違えば例外、(f) 入力の配列は変えない。
// 失敗があれば終了コード 1。実行: node tools/gui/test_layer_list_text.js
'use strict';
const assert = require('node:assert');
const T = require('../../gui/learn/layer_list_text.js');

const MB = 1024 * 1024;

// {"責務":"試験の名前と検査の関数の組を並べ、順に実行する","処理":["各ケースを実行し、失敗があれば記録する","失敗数で終了コードを決める"],"引数":{},"戻り値":"なし","副作用":"結果を標準出力に出し、失敗時は終了コード 1"}
const cases = [
  ['(a) バイト数の大きい順に並び、MB は小数 1 桁になる', () => {
    assert.strictEqual(T.layerListText([
      { name: 'embed', bytes: 1 * MB },
      { name: 'attn', bytes: 3.5 * MB },
      { name: 'mlp', bytes: 2 * MB },
    ]), 'attn  3.5 MB\nmlp  2.0 MB\nembed  1.0 MB\n合計 6.5 MB');
  }],
  ['(b) 合計の行は全体の和を出す', () => {
    const lines = T.layerListText([{ name: 'a', bytes: 1024 * 1024 * 10 }, { name: 'b', bytes: 0 }]).split('\n');
    assert.strictEqual(lines[lines.length - 1], '合計 10.0 MB');
  }],
  ['(c) 空の一覧は「層はありません」になる', () => {
    assert.strictEqual(T.layerListText([]), '層はありません');
  }],
  ['(d) 同じバイト数の層は元の順のまま並ぶ', () => {
    assert.strictEqual(T.layerListText([
      { name: 'x', bytes: MB }, { name: 'y', bytes: MB }, { name: 'z', bytes: 2 * MB },
    ]), 'z  2.0 MB\nx  1.0 MB\ny  1.0 MB\n合計 4.0 MB');
  }],
  ['(e) 配列でない・要素の型や範囲が違うと例外になる', () => {
    assert.throws(() => T.layerListText(null), /配列/);
    assert.throws(() => T.layerListText({ name: 'a', bytes: 1 }), /配列/);
    assert.throws(() => T.layerListText([{ name: 1, bytes: 1 }]), /name/);
    assert.throws(() => T.layerListText([{ name: 'a', bytes: -1 }]), /bytes/);
    assert.throws(() => T.layerListText([{ name: 'a', bytes: 1.5 }]), /bytes/);
    assert.throws(() => T.layerListText([{ name: 'a', bytes: '1' }]), /bytes/);
    assert.throws(() => T.layerListText([null]), /オブジェクト/);
  }],
  ['(f) 入力の配列は並べ替えで変わらない', () => {
    const input = [{ name: 'a', bytes: 1 }, { name: 'b', bytes: 5 }];
    T.layerListText(input);
    assert.deepStrictEqual(input.map((l) => l.name), ['a', 'b']);
  }],
];

let failed = 0;
for (const [name, fn] of cases) {
  try { fn(); console.log('ok   - ' + name); }
  catch (e) { failed++; console.log('FAIL - ' + name + '\n  ' + e.message); }
}
console.log(failed === 0 ? `OK ${cases.length}件` : `NG ${failed}件 / ${cases.length}件`);
process.exit(failed === 0 ? 0 : 1);
