// 学習率の探索の比較表示（Z202）の試験。gui/learn/tune_compare_view.js の tuneCompareText を確かめる（通信と画面は使わない）。
// 確かめること: (a) 空の列は結論だけ、(b) 検証値の大きい順に並ぶ、(c) 検証値なしは後ろに回る、(d) 失敗は「失敗: <error>」で出る、
// (e) 最良の候補の行が最後に出る、(f) 有効な検証値が無いと「良い候補はありません」になる。
// 失敗があれば終了コード 1。実行: node tools/gui/test_tune_compare_view.js
'use strict';
const assert = require('node:assert');
const V = require('../../gui/learn/tune_compare_view.js');

const cases = [
  ['(a) 空の列は結論の一行だけになる', () => {
    assert.deepStrictEqual(V.tuneCompareText([]), ['良い候補はありません']);
  }],
  ['(b) 検証値の大きい順に並ぶ', () => {
    const lines = V.tuneCompareText([
      { candidate: 'A', lr: 0.1, val: 0.5, error: null },
      { candidate: 'B', lr: 0.01, val: 0.9, error: null },
      { candidate: 'C', lr: 0.001, val: 0.7, error: null },
    ]);
    assert.strictEqual(lines.length, 4);
    assert.ok(lines[0].startsWith('B'));
    assert.ok(lines[1].startsWith('C'));
    assert.ok(lines[2].startsWith('A'));
  }],
  ['(c) 検証値なし（null）は一番後ろに回る', () => {
    const lines = V.tuneCompareText([
      { candidate: 'N', lr: 0.1, val: null, error: null },
      { candidate: 'M', lr: 0.01, val: 0.2, error: null },
    ]);
    assert.ok(lines[0].startsWith('M'));
    assert.ok(lines[1].startsWith('N'));
    assert.ok(lines[1].includes('検証なし'));
  }],
  ['(d) 失敗の試行は「失敗: <error>」で出る', () => {
    const lines = V.tuneCompareText([
      { candidate: 'X', lr: 0.1, val: null, error: 'out of memory' },
      { candidate: 'Y', lr: 0.01, val: 0.3, error: null },
    ]);
    assert.ok(lines.some((l) => l.includes('失敗: out of memory')));
    assert.ok(lines[1].startsWith('X'));
  }],
  ['(e) 最後の行は最良の候補の名前を示す', () => {
    const lines = V.tuneCompareText([
      { candidate: 'P', lr: 0.1, val: 0.4, error: null },
      { candidate: 'Q', lr: 0.01, val: 0.8, error: null },
    ]);
    assert.strictEqual(lines[lines.length - 1], '最良の候補: Q');
  }],
  ['(f) 有効な検証値が一つも無ければ「良い候補はありません」になる', () => {
    const lines = V.tuneCompareText([
      { candidate: 'R', lr: 0.1, val: null, error: 'nan loss' },
      { candidate: 'S', lr: 0.01, val: null, error: null },
    ]);
    assert.strictEqual(lines[lines.length - 1], '良い候補はありません');
    assert.strictEqual(lines.length, 3);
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
