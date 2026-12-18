// チャット画面の生成画像の保存（W29）の試験。gui/chat/app.js の配線を確かめる。通信は使わない。
// 確かめること: (a) 生成画像の表示（showGenerated）が pgmCanvas の canvas を使い、保存ボタンを付ける、
// (b) 保存ボタンは「保存」の文言と image-save のクラスを持つ、(c) 保存は toDataURL("image/png") の data URL を使う、
// (d) a 要素の download が generated.png で、click して保存する、(e) 既存の会話保存（chat-save）の配線は残っている。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');

const APP = path.join(__dirname, '..', '..', 'gui', 'chat', 'app.js');

// 関数の宣言から次の宣言までの本体の文字列を返す（試験用の切り出し）
function bodyOf(src, name) {
  const start = src.indexOf('function ' + name + '(');
  assert.ok(start >= 0, name + ' が app.js にある');
  const next = src.indexOf('\n  function ', start + 1);
  return src.slice(start, next < 0 ? src.length : next);
}

test('生成画像の表示は canvas に保存ボタンを付ける', () => {
  const app = fs.readFileSync(APP, 'utf8');
  const show = bodyOf(app, 'showGenerated');
  assert.ok(show.includes('pgmCanvas(doc.pgm)'));
  assert.ok(show.includes('addSaveButton(el, c)'));
});

test('保存ボタンは「保存」の文言と image-save のクラスを持つ', () => {
  const app = fs.readFileSync(APP, 'utf8');
  const btn = bodyOf(app, 'addSaveButton');
  assert.ok(btn.includes('document.createElement("button")'));
  assert.ok(btn.includes('"image-save"'));
  assert.ok(btn.includes('"保存"'));
  assert.ok(btn.includes('saveGeneratedPng(c)'));
});

test('保存は PNG の data URL を a 要素の download で保存する', () => {
  const app = fs.readFileSync(APP, 'utf8');
  const save = bodyOf(app, 'saveGeneratedPng');
  assert.ok(save.includes('c.toDataURL("image/png")'));
  assert.ok(save.includes('a.download = "generated.png"'));
  assert.ok(save.includes('a.href = url'));
  assert.ok(save.includes('a.click()'));
});

test('既存の会話保存（chat-save）の配線は残っている', () => {
  const app = fs.readFileSync(APP, 'utf8');
  assert.ok(app.includes('document.getElementById("chat-save").addEventListener("click", saveConversation)'));
  assert.ok(app.includes('a.download = "conversation.json"'));
});
