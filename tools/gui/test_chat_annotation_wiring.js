// チャットの画像の上の注釈（U2908）の試験。canvas の無い環境（node）で、命令の作成の結果と、画面の配線を確かめる。
// 確かめること: (a) placed false の注釈は命令に入らず unplaced に id が入る、(b) 全部 placed false なら命令は空、
// (c) placed false の id は labels に無くても拒否されない、(d) placed true の id が labels に無いと拒否される、
// (e) placed が真偽値でない時は拒否される、(f) drawAnnotations は 2D context の関数だけで描く、
// (g) index.html は annotation_draw.js を app.js より前に読む、(h) app.js は配置できなかった id を textContent で出す。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const draw = require('../../gui/chat/annotation_draw.js');

const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');
const LABELS = {
  a: { w: 100, h: 40, text: '注意' },
  b: { w: 80, h: 30, text: '要確認' },
};

test('placed false の注釈は命令に入らず、unplaced に id が入る', () => {
  const r = draw.annotationCommands(800, 600, [
    { id: 'a', x: 1, y: 2, placed: false },
    { id: 'b', x: 3, y: 4, placed: true },
  ], LABELS);
  assert.deepStrictEqual(r.unplaced, ['a']);
  // 命令は placed true の b の枠と文字だけ
  assert.deepStrictEqual(r.commands[0], { op: 'rect', x: 3, y: 4, w: 80, h: 30 });
  assert.ok(r.commands.every((c) => c.x !== 1), 'placed false の注釈の座標は描かれない');
});

test('全部 placed false なら命令は空で、unplaced は並びどおりの id になる', () => {
  const r = draw.annotationCommands(800, 600, [
    { id: 'b', x: 0, y: 0, placed: false },
    { id: 'a', x: 5, y: 5, placed: false },
  ], LABELS);
  assert.deepStrictEqual(r.commands, []);
  assert.deepStrictEqual(r.unplaced, ['b', 'a']);
});

test('placed false の id は labels に無くても拒否されない（描かないので枠の大きさが要らない）', () => {
  const r = draw.annotationCommands(800, 600, [
    { id: 'zzz', x: 1, y: 1, placed: false },
  ], {});
  assert.deepStrictEqual(r.unplaced, ['zzz']);
  assert.deepStrictEqual(r.commands, []);
});

test('placed true の id が labels に無いと拒否される', () => {
  assert.throws(
    () => draw.annotationCommands(800, 600, [{ id: 'zzz', x: 1, y: 1, placed: true }], LABELS),
    /zzz/
  );
});

test('placed が真偽値でない時は拒否される（文字列の "false" は偽にしない）', () => {
  assert.throws(
    () => draw.annotationCommands(800, 600, [{ id: 'a', x: 1, y: 1, placed: 'false' }], LABELS),
    /placed/
  );
});

test('drawAnnotations は 2D context の関数だけで描き、知らない op は拒否する', () => {
  const calls = [];
  const ctx = {
    strokeRect: (...a) => calls.push(['strokeRect', ...a]),
    fillText: (...a) => calls.push(['fillText', ...a]),
  };
  const r = draw.annotationCommands(800, 600, [{ id: 'a', x: 10, y: 20, placed: true }], LABELS);
  draw.drawAnnotations(ctx, r.commands);
  assert.strictEqual(calls[0][0], 'strokeRect');
  assert.strictEqual(calls[1][0], 'fillText');
  assert.strictEqual(calls[1][1], '注意');
  assert.throws(() => draw.drawAnnotations(ctx, [{ op: 'circle' }]), /circle/);
});

test('index.html は annotation_draw.js を app.js より前に読む', () => {
  const html = fs.readFileSync(path.join(CHAT_DIR, 'index.html'), 'utf8');
  const a = html.indexOf('/static/annotation_draw.js');
  const b = html.indexOf('/static/app.js');
  assert.ok(a >= 0, 'annotation_draw.js の script がある');
  assert.ok(b > a, 'app.js より前に読む');
});

test('app.js は配置できなかった id を textContent で状態の文に出す', () => {
  const src = fs.readFileSync(path.join(CHAT_DIR, 'app.js'), 'utf8');
  assert.ok(src.includes('"配置できず: " + res.unplaced.join(", ")'), '「配置できず: id」の文');
  assert.ok(src.includes('status.textContent = "配置できず'), 'textContent で入れる');
  assert.ok(!/innerHTML\s*=\s*[^;]*配置できず/.test(src), 'innerHTML で入れない');
});
