// 長い処理の進捗・取り消しの表示（N301）の試験。gui/learn/progress_view.js の純粋な部品を確かめる（通信と画面は使わない）。
// 確かめること: (a) progress の EVENT が step・loss の一行になる、(b) 進捗以外・壊れた形は空文字、(c) 列の最後の進捗を拾う、
// (d) 経過の秒が切り捨てで出て、負の時間は 0 秒になる、(e) 取り消しの文は正直な注記を含む、(f) 取り消せる実行中だけ取り消しを押せる。
// 失敗があれば終了コード 1。実行: node tools/gui/test_progress_view.js
'use strict';
const assert = require('node:assert');
const V = require('../../gui/learn/progress_view.js');

const cases = [
  ['(a) progress の EVENT は step と loss の一行になる', () => {
    assert.strictEqual(
      V.progressLineText({ name: 'progress', data: { step: 3, steps: 10, loss: 1.23456 } }),
      'step 3 / 10　loss 1.2346'
    );
  }],
  ['(a2) steps が無ければ step だけを出す', () => {
    assert.strictEqual(V.progressLineText({ name: 'progress', data: { step: 7 } }), 'step 7');
  }],
  ['(b) 進捗以外・壊れた形は空文字になる', () => {
    assert.strictEqual(V.progressLineText({ name: 'log', data: { line: 'x' } }), '');
    assert.strictEqual(V.progressLineText({ name: 'progress', data: null }), '');
    assert.strictEqual(V.progressLineText(null), '');
    assert.strictEqual(V.progressLineText({ name: 'progress', data: { step: -1 } }), '');
  }],
  ['(c) EVENT の列では最後の進捗を拾い、進捗が無ければ空文字', () => {
    const events = [
      { name: 'progress', data: { step: 1, steps: 4 } },
      { name: 'log', data: { line: 'ok' } },
      { name: 'progress', data: { step: 2, steps: 4, loss: 0.5 } },
      { name: 'log', data: { line: 'end' } },
    ];
    assert.strictEqual(V.lastProgressText(events), 'step 2 / 4　loss 0.5000');
    assert.strictEqual(V.lastProgressText([{ name: 'log', data: {} }]), '');
    assert.strictEqual(V.lastProgressText('not-an-array'), '');
  }],
  ['(d) 経過の秒は切り捨てで出し、負の時間は 0 秒になる', () => {
    assert.strictEqual(V.elapsedText('評価', 1000, 12999), '評価の実行中です（経過 11 秒）');
    assert.strictEqual(V.elapsedText('評価', 5000, 1000), '評価の実行中です（経過 0 秒）');
  }],
  ['(e) 取り消しの文は、サーバー側が止まらない場合があることを添える', () => {
    const t = V.cancelledText('評価');
    assert.ok(t.startsWith('評価を取り消しました。'));
    assert.ok(t.indexOf('サーバー側の処理は止まらない場合があります') >= 0);
  }],
  ['(f) 取り消しは取り消せる処理の実行中だけ押せる。開始は実行中だけ押せない', () => {
    assert.deepStrictEqual(V.controlState(true, true), { startDisabled: true, cancelDisabled: false });
    assert.deepStrictEqual(V.controlState(true, false), { startDisabled: true, cancelDisabled: true });
    assert.deepStrictEqual(V.controlState(false, true), { startDisabled: false, cancelDisabled: true });
  }],
];

let fail = 0;
for (const [name, fn] of cases) {
  try {
    fn();
    console.log('ok   - ' + name);
  } catch (e) {
    fail += 1;
    console.log('FAIL - ' + name + ': ' + e.message);
  }
}
console.log(cases.length - fail + ' pass / ' + fail + ' fail');
process.exit(fail === 0 ? 0 : 1);
