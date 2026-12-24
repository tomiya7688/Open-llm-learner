// 学習データの事前検査の結果の表示（gui/learn/preflight_view.js）の試験。
// ok、問題が一つ、問題が 20 件を超える時の切り詰め、空の入力を確かめる。
// 実行: node tools/gui/test_preflight_view.js  成功時は「OK <件数>件」を出す。失敗時は内容を出して終了コード 1。
'use strict';
const path = require('path');
const assert = require('assert');

const V = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'preflight_view.js'));
const text = V.preflightText;

// {"責務":{"problems":"n 件の問題の文字列を作る"},"処理":["「問題 1」から順に n 件の配列を作る"],"引数":{"n":"件数"},"戻り値":"問題の文字列の配列"}
function problems(n) {
  const out = [];
  for (let i = 1; i <= n; i++) { out.push('問題 ' + i); }
  return out;
}

// {"責務":{"cases":"試験の名前と検査の関数の組を並べる"},"処理":["各ケースを順に実行し、失敗したら例外を投げる"],"引数":{},"戻り値":"なし","エラー":"失敗したケースの例外をそのまま上げる"}
const cases = [
  ['ok なら「問題なし」の一行', function () {
    assert.deepStrictEqual(text({ ok: true, errors: [], warnings: [] }), ['問題なし']);
  }],
  ['問題が一つなら、その一行だけを出す', function () {
    assert.deepStrictEqual(
      text({ ok: false, errors: ['1 行目: ラベル<TAB>文 の形ではありません'], warnings: [] }),
      ['1 行目: ラベル<TAB>文 の形ではありません']);
  }],
  ['誤りの後に警告を並べる', function () {
    assert.deepStrictEqual(
      text({ ok: false, errors: ['E1'], warnings: ['W1'] }),
      ['E1', 'W1']);
  }],
  ['問題が 20 件を超えると、19 件と「ほか N 件」の計 20 行にする', function () {
    const lines = text({ ok: false, errors: problems(25), warnings: [] });
    assert.strictEqual(lines.length, 20);
    assert.strictEqual(lines[0], '問題 1');
    assert.strictEqual(lines[18], '問題 19');
    assert.strictEqual(lines[19], 'ほか 6 件');
  }],
  ['ちょうど 20 件なら切り詰めない', function () {
    const lines = text({ ok: false, errors: problems(20), warnings: [] });
    assert.strictEqual(lines.length, 20);
    assert.strictEqual(lines[19], '問題 20');
  }],
  ['空の入力（null・undefined・配列）は「検査の結果がありません」の一行', function () {
    assert.deepStrictEqual(text(null), ['検査の結果がありません']);
    assert.deepStrictEqual(text(undefined), ['検査の結果がありません']);
    assert.deepStrictEqual(text([]), ['検査の結果がありません']);
  }],
  ['ok が偽で問題が無い時は、内容が返らなかった旨を出す（例外にしない）', function () {
    assert.deepStrictEqual(text({ ok: false }), ['問題があります（内容は返りませんでした）']);
  }],
];

let failed = 0;
for (const [name, fn] of cases) {
  try {
    fn();
  } catch (e) {
    failed += 1;
    console.error('NG: ' + name);
    console.error(e.message);
  }
}
if (failed > 0) {
  console.error('失敗 ' + failed + '件');
  process.exit(1);
}
console.log('OK ' + cases.length + '件');
