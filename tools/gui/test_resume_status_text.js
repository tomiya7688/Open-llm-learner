// 保存点からの再開の状態の日本語の表示文（gui/learn/resume_status_text.js・Z217）の試験。
// 確かめること: (a) 保存点があり step がある時の文、(b) 保存点が無い時の文（step が何でも）、(c) 保存点が有るのに step が無い・範囲外なら例外、(d) 形が違えば例外、(e) step 0 は有効。
// 失敗があれば終了コード 1。実行: node tools/gui/test_resume_status_text.js
'use strict';
const assert = require('node:assert');
const T = require('../../gui/learn/resume_status_text.js');

// {"責務":"試験の名前と検査の関数の組を並べ、順に実行する","処理":["各ケースを実行し、失敗があれば記録する","失敗数で終了コードを決める"],"引数":{},"戻り値":"なし","副作用":"結果を標準出力に出し、失敗時は終了コード 1"}
const cases = [
  ['(a) 保存点があり step があれば、再開できる文になる', () => {
    assert.strictEqual(T.resumeStatusText({ has_checkpoint: true, step: 120 }),
      '保存点から再開できます（step 120）');
  }],
  ['(b) 保存点が無ければ、最初から始まる文になる', () => {
    assert.strictEqual(T.resumeStatusText({ has_checkpoint: false, step: null }),
      '保存点がありません。最初から始まります');
    assert.strictEqual(T.resumeStatusText({ has_checkpoint: false, step: 5 }),
      '保存点がありません。最初から始まります');
  }],
  ['(c) 保存点があるのに step が無い・null・負・小数なら例外になる', () => {
    assert.throws(() => T.resumeStatusText({ has_checkpoint: true }), /step/);
    assert.throws(() => T.resumeStatusText({ has_checkpoint: true, step: null }), /step/);
    assert.throws(() => T.resumeStatusText({ has_checkpoint: true, step: -1 }), /step/);
    assert.throws(() => T.resumeStatusText({ has_checkpoint: true, step: 2.5 }), /step/);
  }],
  ['(d) has_checkpoint が真偽値でない・入力がオブジェクトでないと例外になる', () => {
    assert.throws(() => T.resumeStatusText({ has_checkpoint: 'yes', step: 1 }), /has_checkpoint/);
    assert.throws(() => T.resumeStatusText({ step: 1 }), /has_checkpoint/);
    assert.throws(() => T.resumeStatusText(null), /オブジェクト/);
    assert.throws(() => T.resumeStatusText(3), /オブジェクト/);
  }],
  ['(e) step 0 は保存点の有効な位置として通る', () => {
    assert.strictEqual(T.resumeStatusText({ has_checkpoint: true, step: 0 }),
      '保存点から再開できます（step 0）');
  }],
  ['(f) 文字列の step は例外になる', () => {
    assert.throws(() => T.resumeStatusText({ has_checkpoint: true, step: '3' }), /step/);
  }],
];

let failed = 0;
for (const [name, fn] of cases) {
  try { fn(); console.log('ok   - ' + name); }
  catch (e) { failed++; console.log('FAIL - ' + name + '\n  ' + e.message); }
}
console.log(failed === 0 ? `OK ${cases.length}件` : `NG ${failed}件 / ${cases.length}件`);
process.exit(failed === 0 ? 0 : 1);
