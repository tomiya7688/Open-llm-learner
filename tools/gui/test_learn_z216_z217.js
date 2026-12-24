// 学習画面の層の一覧（Z216）と再開の状態（Z217）の純粋な表示文の試験。
// 確かめること: (a) 層の一覧は大きい順の行と合計の行になる、(b) 再開の状態は保存点の有無で文が変わる。
// 読み込むのは gui/learn/layer_list_text.js と gui/learn/resume_status_text.js だけ（画面の app.js は読まない）。
// 失敗があれば終了コード 1。実行: node tools/gui/test_learn_z216_z217.js
'use strict';
const assert = require('node:assert');
const Layer = require('../../gui/learn/layer_list_text.js');
const Resume = require('../../gui/learn/resume_status_text.js');

// {"責務":"試験の名前と検査の関数の組を並べ、順に実行する","処理":["各ケースを実行し、失敗があれば記録する","失敗数で終了コードを決める"],"引数":{},"戻り値":"なし","副作用":"結果を標準出力に出し、失敗時は終了コード 1"}
const cases = [
  ['Z216: 層の一覧は大きい順に並び、最後に合計の行が付く', () => {
    const MB = 1024 * 1024;
    assert.strictEqual(
      Layer.layerListText([{ name: 'embed', bytes: MB }, { name: 'attn', bytes: 3.5 * MB }]),
      'attn  3.5 MB\nembed  1.0 MB\n合計 4.5 MB'
    );
  }],
  ['Z217: 保存点があれば step を含む再開の文になり、無ければ最初から始まる文になる', () => {
    assert.strictEqual(
      Resume.resumeStatusText({ has_checkpoint: true, step: 120 }),
      '保存点から再開できます（step 120）'
    );
    assert.strictEqual(
      Resume.resumeStatusText({ has_checkpoint: false, step: null }),
      '保存点がありません。最初から始まります'
    );
  }],
];

// {"責務":"各ケースを実行し、失敗を数えて結果を標準出力に出す","処理":["cases を順に実行し、例外を捕まえて失敗として数える","成功と失敗の行を出す"],"引数":{},"戻り値":"失敗の件数","副作用":"標準出力への書き出し"}
function runAll() {
  let failed = 0;
  for (const [name, fn] of cases) {
    try {
      fn();
      console.log('ok   - ' + name);
    } catch (e) {
      failed += 1;
      console.log('FAIL - ' + name + '\n       ' + (e && e.message ? e.message : String(e)));
    }
  }
  console.log(`# ${cases.length - failed} passed, ${failed} failed`);
  return failed;
}

process.exitCode = runAll() === 0 ? 0 : 1;
