// チャット画面の会話の保存（U3906）の試験。gui/chat/chat_save.js の conversationToJson（発言の列を JSON の文字列にする）を確かめる。
// 確かめること: (a) role と content だけが残る、(b) 字下げつきの JSON で読み戻せる、(c) 空の列は "[]"、
// (d) 列でない時は拒否される、(e) 元の発言を書き換えない、(f) app.js が保存の配線（chat-save と Blob）を持つ。通信は使わない。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const save = require('../../gui/chat/chat_save.js');

const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');

test('conversationToJson: role と content だけを残す', () => {
  const text = save.conversationToJson([
    { role: 'user', content: 'こんにちは', kind: 'text', extra: 1 },
    { role: 'bot', content: 'はい', id: 9 },
  ]);
  assert.deepStrictEqual(JSON.parse(text), [
    { role: 'user', content: 'こんにちは' },
    { role: 'bot', content: 'はい' },
  ]);
});

test('conversationToJson: 字下げ 2 個の JSON の文字列になる', () => {
  const text = save.conversationToJson([{ role: 'user', content: 'a' }]);
  assert.strictEqual(text, JSON.stringify([{ role: 'user', content: 'a' }], null, 2));
});

test('conversationToJson: 空の列は空の配列の JSON になる', () => {
  assert.strictEqual(save.conversationToJson([]), '[]');
});

test('conversationToJson: 列でない時は拒否する', () => {
  assert.throws(() => save.conversationToJson(null), /列/);
  assert.throws(() => save.conversationToJson({ role: 'user' }), /列/);
});

test('conversationToJson: 元の発言を書き換えない', () => {
  const msgs = [{ role: 'user', content: 'a', kind: 'text' }];
  save.conversationToJson(msgs);
  assert.deepStrictEqual(msgs, [{ role: 'user', content: 'a', kind: 'text' }]);
});

test('画面の配線: index.html に保存ボタンと chat_save.js があり、app.js は Blob で保存する', () => {
  const html = fs.readFileSync(path.join(CHAT_DIR, 'index.html'), 'utf8');
  const app = fs.readFileSync(path.join(CHAT_DIR, 'app.js'), 'utf8');
  assert.ok(html.includes('id="chat-save"'));
  assert.ok(html.includes('/static/chat_save.js'));
  assert.ok(app.includes('new Blob('));
  assert.ok(app.includes('OLLChatSave.conversationToJson'));
});
