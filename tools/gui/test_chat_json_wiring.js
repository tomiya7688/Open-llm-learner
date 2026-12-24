// チャット画面の JSON 書き出し・読み込み（Z214）と画像の生成の文言（Z218）の配線を確かめる試験。通信・ブラウザは使わない。
// 確かめること: (a) index.html に書き出し・読み込みのボタンと読み込みのファイル欄がある、(b) conversation_io.js が app.js より前に読まれる、
// (c) app.js が ConversationIO の二つの関数と書き出しの配線を使う、(d) 画像の生成は入力欄が空なら固定の文言を出して送らない、
// (e) 既存の会話の書き出し（テキスト）のボタンは残る。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');

const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');
const html = fs.readFileSync(path.join(CHAT_DIR, 'index.html'), 'utf8');
const app = fs.readFileSync(path.join(CHAT_DIR, 'app.js'), 'utf8');

test('index.html: JSON の書き出し・読み込みのボタンと読み込みのファイル欄がある', () => {
  assert.ok(html.includes('id="chat-json-export"'));
  assert.ok(html.includes('id="chat-json-import"'));
  assert.match(html, /<input id="chat-json-file" type="file" accept="\.json/);
  assert.ok(html.includes('id="chat-text-export"'), '既存のテキスト書き出しは残す');
});

test('index.html: conversation_io.js は app.js より前に読まれる', () => {
  const io = html.indexOf('/static/conversation_io.js');
  const main = html.indexOf('/static/app.js');
  assert.ok(io > 0 && main > 0 && io < main);
});

test('app.js: ConversationIO の二つの関数を使い、読み込みの配線がある', () => {
  assert.ok(app.includes('window.ConversationIO.exportConversation'));
  assert.ok(app.includes('window.ConversationIO.importConversation'));
  assert.ok(app.includes('document.getElementById("chat-json-export").addEventListener'));
  assert.ok(app.includes('document.getElementById("chat-json-import").addEventListener'));
  assert.ok(app.includes('jsonFileInput.addEventListener("change"'));
});

test('app.js: 画像の生成は空の入力欄で固定の文言を出し、送らない', () => {
  assert.ok(app.includes('status.textContent = "画像の指示文を入力してください"'));
  const gen = app.slice(app.indexOf('genBtn.addEventListener("click"'));
  const block = gen.slice(0, gen.indexOf('});'));
  assert.ok(block.indexOf('画像の指示文を入力してください') < block.indexOf('exchange('));
});
