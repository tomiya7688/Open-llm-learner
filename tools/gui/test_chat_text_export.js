// チャット画面の「会話を書き出す」（W28）の試験。gui/chat/chat_save.js の conversationToText（発言の列をテキストにする）を確かめる。
// 確かめること: (a) 利用者とモデルの見出しが付く、(b) 画像の利用者の発言は「[画像]」になる、(c) 空の列は空の文字列、
// (d) 列でない時は拒否される、(e) 元の発言を書き換えない、(f) index.html と app.js に書き出しの配線がある、(g) 既存の保存（JSON）は残る。通信は使わない。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const save = require('../../gui/chat/chat_save.js');

const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');

test('conversationToText: 利用者とモデルの見出し付きで並ぶ', () => {
  const text = save.conversationToText([
    { role: 'user', content: 'こんにちは' },
    { role: 'bot', content: 'はい' },
  ]);
  assert.strictEqual(text, '利用者:\nこんにちは\n\nモデル:\nはい\n');
});

test('conversationToText: 画像の利用者の発言は [画像] にする', () => {
  const text = save.conversationToText([{ role: 'user', content: 'data:image/png;base64,AAA', kind: 'image' }]);
  assert.strictEqual(text, '利用者:\n[画像]\n');
  assert.ok(!text.includes('base64'));
});

test('conversationToText: 空の列は空の文字列になる', () => {
  assert.strictEqual(save.conversationToText([]), '');
});

test('conversationToText: 列でない時は拒否する', () => {
  assert.throws(() => save.conversationToText(null), /列/);
  assert.throws(() => save.conversationToText({ role: 'user' }), /列/);
});

test('conversationToText: 元の発言を書き換えない', () => {
  const msgs = [{ role: 'user', content: 'a', kind: 'image' }];
  save.conversationToText(msgs);
  assert.deepStrictEqual(msgs, [{ role: 'user', content: 'a', kind: 'image' }]);
});

test('画面の配線: 書き出しボタンと Blob・download があり、既存の保存は残る', () => {
  const html = fs.readFileSync(path.join(CHAT_DIR, 'index.html'), 'utf8');
  const app = fs.readFileSync(path.join(CHAT_DIR, 'app.js'), 'utf8');
  assert.ok(html.includes('id="chat-text-export"'));
  assert.ok(html.includes('id="chat-save"'));
  assert.ok(app.includes('OLLChatSave.conversationToText'));
  assert.ok(app.includes('a.download = "conversation.txt"'));
  assert.ok(app.includes('OLLChatSave.conversationToJson'));
  assert.ok(app.includes('oll.chat.history.v1'));
});
