// チャット会話のテキスト書き出し・読み込み（Z214）の試験。gui/chat/conversation_io.js の二つの関数を確かめる。
// 確かめること: (a) 往復で発言が戻る、(b) 空の列、(c) 版が 1 でない時は拒否、(d) role が不正な時は拒否、
// (e) text が文字列でない時は拒否、(f) JSON として読めない時は拒否、(g) image_ref は残り、画像のバイトは書かれない。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const io = require('../../gui/chat/conversation_io.js');

test('往復: export したものを import すると発言が戻る', () => {
  const msgs = [
    { role: 'user', text: 'こんにちは', image_ref: null },
    { role: 'assistant', text: 'はい', image_ref: null },
    { role: 'system', text: '指示', image_ref: null },
  ];
  const back = io.importConversation(io.exportConversation(msgs));
  assert.deepStrictEqual(back, { version: 1, messages: msgs });
});

test('空の列は書き出しと読み込みができ、messages が空になる', () => {
  const text = io.exportConversation([]);
  assert.deepStrictEqual(JSON.parse(text), { version: 1, messages: [] });
  assert.deepStrictEqual(io.importConversation(text), { version: 1, messages: [] });
});

test('版が 1 でない時は拒否する（日本語のメッセージ）', () => {
  const bad = JSON.stringify({ version: 2, messages: [] });
  assert.throws(() => io.importConversation(bad), (e) => e instanceof Error && /版/.test(e.message));
  assert.throws(() => io.importConversation(JSON.stringify({ messages: [] })), Error);
});

test('role が user・assistant・system 以外の時は拒否する', () => {
  const bad = JSON.stringify({ version: 1, messages: [{ role: 'bot', text: 'x', image_ref: null }] });
  assert.throws(() => io.importConversation(bad), (e) => e instanceof Error && /role/.test(e.message));
});

test('text が文字列でない時は拒否する', () => {
  const bad = JSON.stringify({ version: 1, messages: [{ role: 'user', text: 42, image_ref: null }] });
  assert.throws(() => io.importConversation(bad), (e) => e instanceof Error && /text/.test(e.message));
});

test('JSON として読めない時は拒否する（日本語のメッセージ）', () => {
  assert.throws(() => io.importConversation('{not json'), (e) => e instanceof Error && /JSON/.test(e.message));
  assert.throws(() => io.importConversation(123), Error);
});

test('image_ref は残り、画像のバイトは書き出さない', () => {
  const msgs = [{ role: 'user', text: '絵', image_ref: 'img/001.png', bytes: 'AAAA' }];
  const text = io.exportConversation(msgs);
  const parsed = JSON.parse(text);
  assert.strictEqual(parsed.messages[0].image_ref, 'img/001.png');
  assert.ok(!text.includes('AAAA'), 'バイトが含まれてはいけない');
  assert.deepStrictEqual(Object.keys(parsed.messages[0]).sort(), ['image_ref', 'role', 'text']);
  assert.strictEqual(io.importConversation(text).messages[0].image_ref, 'img/001.png');
});
