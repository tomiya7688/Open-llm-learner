// 資源の上限の日本語の表示文（gui/learn/resource_limit_text.js・Z215）の試験。
// 確かめること: (a) 正常な値の三行、(b) CPU の範囲外・型違い、(c) VRAM の範囲外・型違い、(d) 時間帯の形が違う時、(e) 境界値（CPU 1 と 100、VRAM の小数）、(f) オブジェクトでない入力。
// 失敗があれば終了コード 1。実行: node tools/gui/test_resource_limit_text.js
'use strict';
const assert = require('node:assert');
const T = require('../../gui/learn/resource_limit_text.js');

const ok = {
  cpu_percent: 50, vram_gb: 8, window: { start: '22:00', end: '06:30' },
};

// {"責務":"試験の名前と検査の関数の組を並べ、順に実行する","処理":["各ケースを実行し、失敗があれば記録する","失敗数で終了コードを決める"],"引数":{},"戻り値":"なし","副作用":"結果を標準出力に出し、失敗時は終了コード 1"}
const cases = [
  ['(a) 正常な値は三行の日本語になる', () => {
    assert.strictEqual(T.resourceLimitText(ok),
      'CPU は 50% まで\nVRAM は 8 GB まで\n時間帯: 22:00〜06:30');
  }],
  ['(b) CPU が範囲外・整数でない・型違いは例外になる', () => {
    assert.throws(() => T.resourceLimitText({ ...ok, cpu_percent: 0 }), /CPU/);
    assert.throws(() => T.resourceLimitText({ ...ok, cpu_percent: 101 }), /CPU/);
    assert.throws(() => T.resourceLimitText({ ...ok, cpu_percent: 50.5 }), /CPU/);
    assert.throws(() => T.resourceLimitText({ ...ok, cpu_percent: '50' }), /CPU/);
  }],
  ['(c) VRAM が 0 以下・有限でない・型違いは例外になる', () => {
    assert.throws(() => T.resourceLimitText({ ...ok, vram_gb: 0 }), /VRAM/);
    assert.throws(() => T.resourceLimitText({ ...ok, vram_gb: -1 }), /VRAM/);
    assert.throws(() => T.resourceLimitText({ ...ok, vram_gb: NaN }), /VRAM/);
    assert.throws(() => T.resourceLimitText({ ...ok, vram_gb: Infinity }), /VRAM/);
    assert.throws(() => T.resourceLimitText({ ...ok, vram_gb: '8' }), /VRAM/);
  }],
  ['(d) 時間帯の形が HH:MM でなければ例外になる', () => {
    assert.throws(() => T.resourceLimitText({ ...ok, window: { start: '6:00', end: '07:00' } }), /時間帯/);
    assert.throws(() => T.resourceLimitText({ ...ok, window: { start: '24:00', end: '07:00' } }), /時間帯/);
    assert.throws(() => T.resourceLimitText({ ...ok, window: { start: '10:60', end: '07:00' } }), /時間帯/);
    assert.throws(() => T.resourceLimitText({ ...ok, window: { start: '10:00' } }), /時間帯/);
    assert.throws(() => T.resourceLimitText({ ...ok, window: null }), /時間帯/);
  }],
  ['(e) CPU の境界値 1 と 100、VRAM の小数は通る', () => {
    assert.strictEqual(T.resourceLimitText({ ...ok, cpu_percent: 1, vram_gb: 0.5 }),
      'CPU は 1% まで\nVRAM は 0.5 GB まで\n時間帯: 22:00〜06:30');
    assert.strictEqual(T.resourceLimitText({ ...ok, cpu_percent: 100 }).split('\n')[0],
      'CPU は 100% まで');
  }],
  ['(f) オブジェクトでない入力は例外になる', () => {
    assert.throws(() => T.resourceLimitText(null), /オブジェクト/);
    assert.throws(() => T.resourceLimitText(undefined), /オブジェクト/);
    assert.throws(() => T.resourceLimitText('x'), /オブジェクト/);
  }],
];

let failed = 0;
for (const [name, fn] of cases) {
  try { fn(); console.log('ok   - ' + name); }
  catch (e) { failed++; console.log('FAIL - ' + name + '\n  ' + e.message); }
}
console.log(failed === 0 ? `OK ${cases.length}件` : `NG ${failed}件 / ${cases.length}件`);
process.exit(failed === 0 ? 0 : 1);
