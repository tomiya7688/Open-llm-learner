// 長い処理の進捗・取り消しの表示（N301）の試験。gui/learn/progress_view.js の純粋な部品を確かめる（通信と画面は使わない）。
// 確かめること: (a) progress の EVENT が step・loss の一行になる、(b) 進捗以外・壊れた形は空文字、(c) 列の最後の進捗を拾う、
// (d) 経過の秒が切り捨てで出て、負の時間は 0 秒になる、(e) 取り消しの文は正直な注記を含む、(f) 取り消せる実行中だけ取り消しを押せる、(g) progressLine の進捗の一行と不正な値、(h) etaText の見積もり、(i) stopStatusText の停止の文。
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
  ['(g1) progressLine は「進捗: 3/10 件」の形になる', () => {
    assert.strictEqual(V.progressLine(3, 10, '件'), '進捗: 3/10 件');
  }],
  ['(g2) progressLine は単位を省くと数だけの形になる', () => {
    assert.strictEqual(V.progressLine(3, 10), '進捗: 3/10');
  }],
  ['(g3) progressLine は総数が null か 0 の時に総数が不明と出す', () => {
    assert.strictEqual(V.progressLine(2, null, '件'), '進捗: 2 件（総数が不明）');
    assert.strictEqual(V.progressLine(0, 0, '件'), '進捗: 0 件（総数が不明）');
  }],
  ['(g4) progressLine は負・数でない値で Error を投げる（日本語）', () => {
    assert.throws(() => V.progressLine(-1, 10, '件'), /完了数は 0 以上の数/);
    assert.throws(() => V.progressLine(NaN, 10, '件'), /完了数は 0 以上の数/);
    assert.throws(() => V.progressLine(1, -5, '件'), /総数は 0 以上の数か null/);
    assert.throws(() => V.progressLine(1, 'x', '件'), /総数は 0 以上の数か null/);
  }],
  ['(h1) etaText は完了が 0 の時に見積もり中と返す', () => {
    assert.strictEqual(V.etaText(30, 0, 10), '見積もり中');
  }],
  ['(h2) etaText は 1 件あたりの時間から残りを分に切り上げて出す', () => {
    // 60 秒で 2 件終わり、残り 8 件 → 240 秒 → 4 分
    assert.strictEqual(V.etaText(60, 2, 10), '残り約 4 分');
    // 90 秒で 1 件、残り 2 件 → 180 秒 → 3 分
    assert.strictEqual(V.etaText(90, 1, 3), '残り約 3 分');
    // 残り 61 秒相当は 2 分に切り上げ
    assert.strictEqual(V.etaText(61, 1, 2), '残り約 2 分');
  }],
  ['(h3) etaText は完了済みなら残り約 0 分になり、超過でも負にならない', () => {
    assert.strictEqual(V.etaText(60, 10, 10), '残り約 0 分');
    assert.strictEqual(V.etaText(60, 12, 10), '残り約 0 分');
  }],
  ['(h4) etaText は総数が不明（null か 0）の時は見積もり中と返す', () => {
    assert.strictEqual(V.etaText(60, 5, null), '見積もり中');
    assert.strictEqual(V.etaText(60, 5, 0), '見積もり中');
  }],
  ['(h5) etaText は引数が不正なら Error を投げる（日本語）', () => {
    assert.throws(() => V.etaText(-1, 1, 10), /経過秒は 0 以上の数/);
    assert.throws(() => V.etaText(10, -1, 10), /完了数は 0 以上の数/);
    assert.throws(() => V.etaText(10, 1, -10), /総数は 0 以上の数か null/);
  }],
  ['(i1) stopStatusText は running を「実行中」と返す', () => {
    assert.strictEqual(V.stopStatusText('running'), '実行中');
  }],
  ['(i2) stopStatusText は stopping を「停止を要求しました」と返す', () => {
    assert.strictEqual(V.stopStatusText('stopping'), '停止を要求しました');
  }],
  ['(i3) stopStatusText は stopped を「停止しました」と返す', () => {
    assert.strictEqual(V.stopStatusText('stopped'), '停止しました');
  }],
  ['(i4) stopStatusText は三つ以外の状態で Error を投げる（日本語）', () => {
    assert.throws(() => V.stopStatusText('idle'), /running・stopping・stopped/);
    assert.throws(() => V.stopStatusText(undefined), /running・stopping・stopped/);
    assert.throws(() => V.stopStatusText(''), /running・stopping・stopped/);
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
