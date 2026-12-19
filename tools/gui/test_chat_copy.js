// チャット画面の発言ごとの「コピー」（W45）の試験。gui/chat/copy_text.js の純粋な関数と、
// 表示（markdown.js）が escape すること、app.js と index.html の配線を確かめる。通信・実ブラウザは使わない。
// 確かめること: (a) 本文はそのまま（改行だけ LF に揃う）、(b) null と undefined は空、
// (c) クリップボードに書けたら true、拒否・例外・無い環境は false（例外を外へ出さない）、
// (d) 書く文字列は本文そのもので、<script> は HTML にならない、(e) 配線: index.html が先に読み、app.js が使う。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const copy = require('../../gui/chat/copy_text.js');
const { render } = require('../../gui/chat/markdown.js');

const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');

test('copyTextFor は本文をそのまま返し、改行だけ LF に揃える', () => {
  assert.strictEqual(copy.copyTextFor('# 題\r\n- a\rb'), '# 題\n- a\nb');
  assert.strictEqual(copy.copyTextFor('```js\nx\n```'), '```js\nx\n```');
});

test('copyTextFor は null と undefined を空の文字列にする', () => {
  assert.strictEqual(copy.copyTextFor(null), '');
  assert.strictEqual(copy.copyTextFor(undefined), '');
  assert.strictEqual(copy.copyTextFor(0), '0');
});

test('writeClipboard は書けたら true を返し、本文をそのまま渡す', async () => {
  const written = [];
  const clip = { writeText(t) { written.push(t); return Promise.resolve(); } };
  const ok = await copy.writeClipboard('<script>alert(1)</script>', clip);
  assert.strictEqual(ok, true);
  assert.deepStrictEqual(written, ['<script>alert(1)</script>']);
});

test('writeClipboard は拒否・同期の例外・無い環境のどれでも false を返す', async () => {
  const rejected = { writeText() { return Promise.reject(new Error('denied')); } };
  const thrown = { writeText() { throw new Error('boom'); } };
  assert.strictEqual(await copy.writeClipboard('x', rejected), false);
  assert.strictEqual(await copy.writeClipboard('x', thrown), false);
  assert.strictEqual(await copy.writeClipboard('x', undefined), false);
  assert.strictEqual(await copy.writeClipboard('x', {}), false);
});

test('コピーする本文は生のまま、表示は escape される（スクリプトが実行されない）', () => {
  const body = '<script>alert(1)</script>\n- **b**';
  assert.strictEqual(copy.copyTextFor(body), body);
  const shown = render(body);
  assert.ok(!shown.includes('<script'));
  assert.ok(shown.includes('&lt;script&gt;'));
});

test('画面の配線: index.html は copy_text.js を app.js より先に読む', () => {
  const html = fs.readFileSync(path.join(CHAT_DIR, 'index.html'), 'utf8');
  const c = html.indexOf('/static/copy_text.js');
  const a = html.indexOf('/static/app.js');
  assert.ok(c > 0 && a > c);
});

test('画面の配線: app.js は「コピー」ボタンを付け、OllCopyText で本文を渡す（HTML を入れない）', () => {
  const app = fs.readFileSync(path.join(CHAT_DIR, 'app.js'), 'utf8');
  assert.ok(app.includes('msg-copy'));
  assert.ok(app.includes('window.OllCopyText.copyTextFor(text)'));
  assert.ok(app.includes('window.OllCopyText.writeClipboard(body, navigator.clipboard)'));
  // コピーの経路では innerHTML を使わない（ボタンの文字だけを書き換える）
  const copyBlock = app.slice(app.indexOf('var copy = document.createElement'), app.indexOf('row.appendChild(copy)'));
  assert.ok(!copyBlock.includes('innerHTML'));
});
