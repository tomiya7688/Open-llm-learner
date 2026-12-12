// gui/chat/app.js のトークン数の表示の試験（U555）。実トークナイザーの時は「概算」を付けず、
// そうでない時は「概算」と付ける。実際の計測は core/cmd/mods/train/chat_tokens.py が行う。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');

/**
 * {"責務":"gui/chat を配り、/package の text に指定の応答を返す一時サーバーを起動する","引数":{"reply":"text の応答の辞書"},"戻り値":"{server,port}"}
 */
function start(reply) {
  const server = http.createServer((req, res) => {
    if (req.method === 'POST' && req.url === '/package') {
      let raw = '';
      req.on('data', (c) => { raw += c; });
      req.on('end', () => {
        const body = raw ? JSON.parse(raw) : {};
        const doc = body.kind === 'capabilities' ? { models: [{ id: 'm' }] } : reply;
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify(doc));
      });
      return;
    }
    const name = req.url === '/' ? 'index.html' : path.basename(req.url.split('?')[0]);
    const file = path.join(CHAT_DIR, name);
    if (req.url.startsWith('/resources') || !fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
    res.end(fs.readFileSync(file));
  });
  return new Promise((resolve) => server.listen(0, '127.0.0.1', () => resolve({ server, port: server.address().port })));
}

/**
 * {"責務":"返答を 1 回送り、状態欄の文字を返す","引数":{"reply":"応答の辞書"},"戻り値":"状態欄の文字列","副作用":"ブラウザを起動して閉じる"}
 */
async function statusAfter(reply) {
  const { server, port } = await start(reply);
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/`);
    await page.fill('#input', 'こんにちは');
    await page.click('#send');
    await page.waitForSelector('.msg.bot', { timeout: 10000 });
    return await page.textContent('#status');
  } finally {
    await browser.close();
    server.close();
  }
}

test('U555: トークナイザーで数えた時は概算と付けない', async () => {
  const s = await statusAfter({ text: 'a', tokens: 7, token_source: 'tokenizer', tokens_per_second: 2 });
  assert.match(s, /トークン数: 7/);
  assert.doesNotMatch(s, /概算/);
});

test('U555: fallback の時は概算と表示する', async () => {
  const s = await statusAfter({ text: 'a', tokens: 9, token_source: 'fallback' });
  assert.match(s, /トークン数: 9（概算/);
});

test('U555: token_source が無い従来の応答も概算と表示する', async () => {
  const s = await statusAfter({ text: 'a', tokens: 3 });
  assert.match(s, /トークン数: 3（概算/);
});

test('U555: tokens が無い時はトークン数を出さない', async () => {
  const s = await statusAfter({ text: 'a' });
  assert.doesNotMatch(s, /トークン数/);
});
