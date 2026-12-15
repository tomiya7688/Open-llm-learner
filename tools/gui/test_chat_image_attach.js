// gui/chat/image_attach.js（U3723）の試験。サーバーの check_image と同じ規則を確かめる。
// 確かめること: (a) 許す形式（png・jpeg・webp・gif）の正常系は ok になる、(b) サイズ 0 は拒否される、
// (c) 上限（5000000 バイト）ちょうどは許し、超えると拒否される、(d) 許さない形式は拒否される、
// (e) 空の名前は拒否される、(f) 拒否の時は理由の文が入る。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const attach = require('../../gui/chat/image_attach.js');

test('許す形式の正常系は ok になる', () => {
  for (const mime of ['image/png', 'image/jpeg', 'image/webp', 'image/gif']) {
    const r = attach.checkImageAttach('a.img', 100, mime);
    assert.strictEqual(r.ok, true);
    assert.strictEqual(r.kind, mime);
  }
});

test('サイズ 0 は拒否される', () => {
  const r = attach.checkImageAttach('a.png', 0, 'image/png');
  assert.strictEqual(r.ok, false);
  assert.ok(r.reason.length > 0);
});

test('上限ちょうどは許し、超えると拒否される', () => {
  assert.strictEqual(attach.checkImageAttach('a.png', 5000000, 'image/png').ok, true);
  const over = attach.checkImageAttach('a.png', 5000001, 'image/png');
  assert.strictEqual(over.ok, false);
  assert.ok(over.reason.includes('5000000'));
});

test('許さない形式は拒否される', () => {
  const r = attach.checkImageAttach('a.bmp', 100, 'image/bmp');
  assert.strictEqual(r.ok, false);
  assert.ok(r.reason.includes('image/bmp'));
  assert.strictEqual(attach.checkImageAttach('a.txt', 100, 'text/plain').ok, false);
  assert.strictEqual(attach.checkImageAttach('a.svg', 100, 'image/svg+xml').ok, false);
});

test('空の名前は拒否される', () => {
  assert.strictEqual(attach.checkImageAttach('', 100, 'image/png').ok, false);
  assert.strictEqual(attach.checkImageAttach('   ', 100, 'image/png').ok, false);
});

test('許す形式と上限の定数が規則どおり', () => {
  assert.deepStrictEqual(attach.ALLOWED_MIME, ['image/png', 'image/jpeg', 'image/webp', 'image/gif']);
  assert.strictEqual(attach.MAX_BYTES, 5000000);
});
