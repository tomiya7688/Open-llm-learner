// GPU 退避計画の記録の表示（G13・gui/learn/eviction_panel.js）の試験。読み取りだけで、記録が無ければ「記録なし」になることを確かめる。
// 実行: node --test tools/gui/test_eviction_panel.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const path = require('path');

const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');
const EP = require(path.join(LEARN_DIR, 'eviction_panel.js'));

// {"責務":{"rec":"vram_eviction_record が書く形の記録を一件作る補助"},"引数":{"over":"上書きする項目"},"戻り値":"記録の dict"}
function rec(over) {
  return Object.assign({
    at: '2026-01-02T03:04:05Z',
    requester: 'tester',
    need_mb: 150,
    evict: ['b'],
    freed_mb: 200,
    enough: true,
    note: '退避計画を記録した（実際の退避は未実行）',
  }, over || {});
}

// {"責務":{"fakeDoc":"getElementById と createElement を持つ、DOM の代わりを作る"},"戻り値":"{getElementById, createElement, els}"}
function fakeDoc(ids) {
  const els = {};
  ids.forEach((id) => { els[id] = { id: id, textContent: 'init', children: [], appendChild(c) { this.children.push(c); } }; });
  return {
    els: els,
    getElementById: (id) => (Object.prototype.hasOwnProperty.call(els, id) ? els[id] : null),
    createElement: () => ({ textContent: '' }),
  };
}

test('記録の形が正しい時だけ整えて受け、新しい順（末尾から）に並べる', () => {
  const list = EP.parse([rec({ at: '2026-01-01T00:00:00Z' }), rec({ at: '2026-01-02T00:00:00Z' })]);
  assert.strictEqual(list.length, 2);
  assert.strictEqual(list[0].at, '2026-01-02T00:00:00Z');
  assert.strictEqual(list[1].at, '2026-01-01T00:00:00Z');
});

test('表示は最大 20 件（MAX）に抑える', () => {
  assert.strictEqual(EP.MAX, 20);
  const many = [];
  for (let i = 0; i < 25; i++) { many.push(rec({ need_mb: i })); }
  const list = EP.parse(many);
  assert.strictEqual(list.length, 20);
  assert.strictEqual(list[0].need_mb, 24);
});

test('文字列の JSON も読め、壊れた値・配列でない値は空として扱う', () => {
  assert.strictEqual(EP.parse(JSON.stringify([rec()])).length, 1);
  assert.deepStrictEqual(EP.parse('{not json'), []);
  assert.deepStrictEqual(EP.parse('{"a":1}'), []);
  assert.deepStrictEqual(EP.parse(null), []);
  assert.deepStrictEqual(EP.parse(undefined), []);
});

test('形の合わない一件は捨て、残りは表示する', () => {
  const bad = [
    null,
    'x',
    rec({ need_mb: 'many' }),
    rec({ freed_mb: NaN }),
    rec({ enough: 'yes' }),
    rec({ evict: [1, 2] }),
    rec({ evict: 'b' }),
  ];
  const list = EP.parse(bad.concat([rec({ requester: 'ok' })]));
  assert.strictEqual(list.length, 1);
  assert.strictEqual(list[0].requester, 'ok');
});

test('describe は時刻・要求者・量・退避候補・足りたかを一行にする', () => {
  const text = EP.describe(rec());
  assert.ok(text.includes('2026-01-02T03:04:05Z'));
  assert.ok(text.includes('要求者 tester'));
  assert.ok(text.includes('必要 150 MB'));
  assert.ok(text.includes('解放 200 MB'));
  assert.ok(text.includes('退避候補 b'));
  assert.ok(text.includes('足りた'));
  assert.strictEqual(EP.describe(null), '');
});

test('足りなかった記録と退避候補なしを、その旨で出す', () => {
  const text = EP.describe(rec({ enough: false, evict: [], freed_mb: 0, note: '退避しきれない' }));
  assert.ok(text.includes('退避候補 なし'));
  assert.ok(text.includes('足りなかった'));
  assert.ok(text.includes('退避しきれない'));
});

test('記録が無ければ「記録なし」、あれば件数を出す', () => {
  assert.strictEqual(EP.summary([]), '記録なし');
  assert.strictEqual(EP.summary(undefined), '記録なし');
  assert.strictEqual(EP.summary(EP.parse([rec(), rec()])), '退避計画の記録 2 件（新しい順）');
});

test('render は案内と一覧を描き、記録が無ければ「記録なし」を出す', () => {
  const doc = fakeDoc(['eviction-summary', 'eviction-list']);
  EP.render(doc, EP.parse(null), { summary: 'eviction-summary', list: 'eviction-list' });
  assert.strictEqual(doc.els['eviction-summary'].textContent, '記録なし');
  assert.strictEqual(doc.els['eviction-list'].children.length, 0);
});

test('render は記録を一件ずつ li にし、読むだけで入力を書き換えない', () => {
  const doc = fakeDoc(['eviction-summary', 'eviction-list']);
  const input = [rec({ requester: 'a' }), rec({ requester: 'b' })];
  const snapshot = JSON.stringify(input);
  EP.render(doc, EP.parse(input), { summary: 'eviction-summary', list: 'eviction-list' });
  assert.strictEqual(doc.els['eviction-list'].children.length, 2);
  assert.ok(doc.els['eviction-summary'].textContent.includes('2 件'));
  assert.strictEqual(JSON.stringify(input), snapshot);
});

test('要素や document が無くても例外を投げない', () => {
  assert.doesNotThrow(() => EP.render(null, [], { summary: 'x', list: 'y' }));
  assert.doesNotThrow(() => EP.render(fakeDoc([]), [], { summary: 'x', list: 'y' }));
});
