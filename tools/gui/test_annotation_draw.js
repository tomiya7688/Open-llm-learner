// gui/chat/annotation_draw.js（U2904）の試験。U2803 の配置結果から描画の命令を作り、canvas の描画を確かめる。
// 確かめること: (a) 正常系で placed の注釈だけ rect と text の命令になる、(b) placed false は描かず unplaced に入る、
// (c) 幅が正でない時は拒否される、(d) placements が列でない時は拒否される、(e) 配置結果の形が違う時は拒否される、
// (f) labels に欠けがある時は拒否される、(g) drawAnnotations が命令を canvas の関数で描く。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const draw = require('../../gui/chat/annotation_draw.js');

const LABELS = {
  a: { w: 100, h: 40, text: '注意' },
  b: { w: 80, h: 30, text: '要確認' },
};

test('正常系: placed の注釈だけ rect と text の命令になる', () => {
  const r = draw.annotationCommands(800, 600, [
    { id: 'a', x: 10, y: 20, placed: true },
  ], LABELS);
  assert.deepStrictEqual(r.unplaced, []);
  assert.strictEqual(r.commands.length, 2);
  assert.deepStrictEqual(r.commands[0], { op: 'rect', x: 10, y: 20, w: 100, h: 40 });
  assert.strictEqual(r.commands[1].op, 'text');
  assert.strictEqual(r.commands[1].text, '注意');
});

test('文字は枠の内側（左に余白、縦の中央）に置かれる', () => {
  const r = draw.annotationCommands(800, 600, [{ id: 'a', x: 10, y: 20, placed: true }], LABELS);
  const t = r.commands[1];
  assert.ok(t.x > 10 && t.x < 10 + 100, '文字の x は枠の内側');
  assert.strictEqual(t.y, 20 + 40 / 2);
});

test('placed false の注釈は描かず、unplaced に id が入る', () => {
  const r = draw.annotationCommands(800, 600, [
    { id: 'a', x: 1, y: 2, placed: false },
    { id: 'b', x: 3, y: 4, placed: true },
  ], LABELS);
  assert.deepStrictEqual(r.unplaced, ['a']);
  assert.strictEqual(r.commands.length, 2);
  assert.ok(r.commands.every((c) => c.op === 'rect' ? c.x === 3 : c.x !== 1));
});

test('不正な幅・高さは Error になる（0・負・NaN・文字列）', () => {
  assert.throws(() => draw.annotationCommands(0, 600, [], LABELS), Error);
  assert.throws(() => draw.annotationCommands(800, -1, [], LABELS), Error);
  assert.throws(() => draw.annotationCommands(NaN, 600, [], LABELS), Error);
  assert.throws(() => draw.annotationCommands('800', 600, [], LABELS), Error);
});

test('placements が列でない時は Error になる', () => {
  assert.throws(() => draw.annotationCommands(800, 600, null, LABELS), Error);
  assert.throws(() => draw.annotationCommands(800, 600, { id: 'a' }, LABELS), Error);
});

test('配置結果の形が違う時は Error になる（id の欠け・placed が真偽でない）', () => {
  assert.throws(() => draw.annotationCommands(800, 600, [{ x: 1, y: 2, placed: true }], LABELS), Error);
  assert.throws(() => draw.annotationCommands(800, 600, [{ id: 'a', x: 1, y: 2, placed: 'yes' }], LABELS), Error);
});

test('placed の注釈の文字と枠の大きさが labels に無い時は Error になる', () => {
  assert.throws(() => draw.annotationCommands(800, 600, [{ id: 'z', x: 1, y: 2, placed: true }], LABELS), Error);
});

test('drawAnnotations は rect を strokeRect、text を fillText で描く', () => {
  const calls = [];
  const ctx = {
    strokeRect: (...a) => calls.push(['strokeRect', ...a]),
    fillText: (...a) => calls.push(['fillText', ...a]),
  };
  const r = draw.annotationCommands(800, 600, [{ id: 'a', x: 10, y: 20, placed: true }], LABELS);
  draw.drawAnnotations(ctx, r.commands);
  assert.strictEqual(calls[0][0], 'strokeRect');
  assert.deepStrictEqual(calls[0].slice(1), [10, 20, 100, 40]);
  assert.strictEqual(calls[1][0], 'fillText');
  assert.strictEqual(calls[1][1], '注意');
  assert.strictEqual(ctx.lineWidth, 1);
});
