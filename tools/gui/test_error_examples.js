// 誤りの例の抽出（gui/learn/error_examples.js）の試験。
// 確かめること: (a) 一致した記録を元の順序で返す、(b) 既定の上限は 5 件、(c) limit で件数を絞り 0 なら空、
// (d) 一致が無ければ空の配列、(e) 入力の記録を書き換えない、(f) 型や値の誤りは日本語の Error を投げる。
// 通信・ブラウザは使わない（node:test と純粋な関数だけ）。
'use strict';
const { test } = require('node:test');
const assert = require('node:assert');
const path = require('path');

const { topErrorExamples } = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'error_examples.js'));

// {"責務":"試験用の記録の配列を作る","処理":["gold と pred を交互に持つ記録を n 件作る","input は通し番号の文字列にする"],"引数":{"n":"件数"},"戻り値":"{input, pred, gold} の配列","副作用":"なし","エラー":"なし"}
function makeRecords(n) {
  const out = [];
  for (let i = 0; i < n; i++) {
    out.push({ input: 'in' + i, pred: i % 2 === 0 ? 'b' : 'a', gold: 'a' });
  }
  return out;
}

// {"責務":"例外が日本語のメッセージで投げられたことを確かめる","処理":["関数を呼び、Error が投げられることを確かめる","メッセージに指定の文字列が含まれることを確かめる"],"引数":{"fn":"呼ぶ関数","part":"メッセージに含まれるべき文字列"},"戻り値":"なし","副作用":"なし","エラー":"期待と違えば試験が失敗する"}
function assertThrowsJa(fn, part) {
  assert.throws(fn, (err) => err instanceof Error && err.message.includes(part));
}

test('一致した記録を元の順序で返す', () => {
  const records = [
    { input: 'x1', pred: 'b', gold: 'a' },
    { input: 'x2', pred: 'a', gold: 'a' },
    { input: 'x3', pred: 'a', gold: 'b' },
    { input: 'x4', pred: 'b', gold: 'a' },
  ];
  const got = topErrorExamples(records, [['a', 'b']]);
  assert.deepStrictEqual(got.map((r) => r.input), ['x1', 'x4']);
  assert.deepStrictEqual(got[0], { input: 'x1', pred: 'b', gold: 'a' });
});

test('既定の上限は 5 件で、一致が多くても超えない', () => {
  const got = topErrorExamples(makeRecords(12), [['a', 'b']]);
  assert.strictEqual(got.length, 5);
  assert.deepStrictEqual(got.map((r) => r.input), ['in0', 'in2', 'in4', 'in6', 'in8']);
});

test('limit で件数を絞り、0 なら空の配列を返す', () => {
  const records = makeRecords(6);
  assert.strictEqual(topErrorExamples(records, [['a', 'b']], 2).length, 2);
  assert.deepStrictEqual(topErrorExamples(records, [['a', 'b']], 0), []);
});

test('一致する組が無ければ空の配列を返す', () => {
  const got = topErrorExamples(makeRecords(4), [['z', 'z']]);
  assert.deepStrictEqual(got, []);
});

test('入力の記録を書き換えず、返す値は新しい辞書になる', () => {
  const records = [{ input: 'x', pred: 'b', gold: 'a', extra: 1 }];
  const before = JSON.stringify(records);
  const got = topErrorExamples(records, [['a', 'b']]);
  assert.strictEqual(JSON.stringify(records), before);
  assert.deepStrictEqual(Object.keys(got[0]).sort(), ['gold', 'input', 'pred']);
  assert.notStrictEqual(got[0], records[0]);
});

test('不正な引数は日本語の Error を投げる', () => {
  assertThrowsJa(() => topErrorExamples('x', [['a', 'b']]), 'records は配列');
  assertThrowsJa(() => topErrorExamples([null], [['a', 'b']]), '辞書');
  assertThrowsJa(() => topErrorExamples([], 'x'), 'pairs は配列');
  assertThrowsJa(() => topErrorExamples([], [['a']]), '長さ 2');
  assertThrowsJa(() => topErrorExamples([], [], -1), 'limit は 0 以上の整数');
  assertThrowsJa(() => topErrorExamples([], [], 1.5), 'limit は 0 以上の整数');
});
