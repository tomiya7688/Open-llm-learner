'use strict';
// 計算の関数を探して実行する欄の純粋な部品の試験（gui/learn/utility_call_view.js）。
// 確かめること: (a) 名前の一部で絞り込み、大文字小文字を区別しない、(b) 空の検索は先頭から上限まで返す、
// (c) 引数の JSON の誤り・辞書でない値・知らない引数・足りない必須の引数は要求を作らず errors に入る、
// (d) 正しい引数は utility_call の要求（module・function・kwargs）の形になる、(e) 関数未選択は拒否される。
const test = require('node:test');
const assert = require('node:assert');
const view = require('../../gui/learn/utility_call_view.js');

const entries = [
  { module: 'calc_a', function: 'add', params: [{ name: 'a', required: true }, { name: 'b', required: false }], doc: '加算をする' },
  { module: 'calc_b', function: 'Twice', params: [{ name: 'x', required: true }], doc: '' },
  { module: 'calc_c', function: 'noop', params: [], doc: '' },
];

test('(a) filter matches words across module, function and doc, case-insensitively', () => {
  assert.deepStrictEqual(view.filterEntries(entries, 'twice', 50).map(e => e.function), ['Twice']);
  assert.deepStrictEqual(view.filterEntries(entries, '加算', 50).map(e => e.function), ['add']);
  assert.deepStrictEqual(view.filterEntries(entries, 'calc_a add', 50).map(e => e.function), ['add']);
  assert.deepStrictEqual(view.filterEntries(entries, 'calc_a nope', 50), []);
});

test('(b) empty query returns entries in order up to the limit', () => {
  assert.strictEqual(view.filterEntries(entries, '', 50).length, 3);
  assert.strictEqual(view.filterEntries(entries, '', 2).length, 2);
  assert.deepStrictEqual(view.filterEntries(null, 'x', 5), []);
});

test('(c) invalid arguments are refused with errors and no request', () => {
  const add = entries[0];
  let r = view.buildCallRequest(add, '{"a": ');
  assert.strictEqual(r.ok, false); assert.ok(r.errors.kwargs); assert.strictEqual(r.req, null);
  r = view.buildCallRequest(add, '[1, 2]');
  assert.strictEqual(r.ok, false);
  r = view.buildCallRequest(add, '{"a": 1, "zzz": 2}');
  assert.strictEqual(r.ok, false); assert.ok(r.errors.kwargs.includes('zzz'));
  r = view.buildCallRequest(entries[1], '{}');
  assert.strictEqual(r.ok, false); assert.ok(r.errors.kwargs.includes('x'));
});

test('(d) valid arguments make a utility_call request', () => {
  const r = view.buildCallRequest(entries[0], '{"a": 1}');
  assert.strictEqual(r.ok, true);
  assert.deepStrictEqual(r.req, { module: 'calc_a', function: 'add', kwargs: { a: 1 } });
  const empty = view.buildCallRequest(entries[2], '');
  assert.deepStrictEqual(empty.req, { module: 'calc_c', function: 'noop', kwargs: {} });
});

test('(e) no function selected is refused', () => {
  const r = view.buildCallRequest(null, '{}');
  assert.strictEqual(r.ok, false);
  assert.ok(r.errors.function);
});

test('describeEntry shows the required mark', () => {
  assert.strictEqual(view.describeEntry(entries[0]), 'calc_a.add（a（必須）、b）');
  assert.strictEqual(view.describeEntry(entries[2]), 'calc_c.noop（引数なし）');
});
