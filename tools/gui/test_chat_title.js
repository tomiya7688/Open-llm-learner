// チャット画面の会話の名前の変更（W34）の試験。
// 確かめること: (a) 空の名前（空白だけ含む）は拒否され、保存されない、(b) 前後の空白を除いた名前が oll.chat.title.v1 に保存され、
// 再読込後も名前欄に出る、(c) 名前の変更で会話履歴（oll.chat.history.v1）の中身は変わらない、(d) 上限を超える名前は拒否される。
// 画面の操作は一時的な静的サーバーとブラウザ（Playwright の Chromium）で試す。通信は同じ origin の /package だけ。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const HISTORY_KEY = 'oll.chat.history.v1';
const TITLE_KEY = 'oll.chat.title.v1';
const HISTORY = [{ role: 'user', text: 'こんにちは' }, { role: 'bot', text: 'こんにちは。' }];

/**
 * {"責務":"gui/chat を配る一時サーバーを起動する（/package は空の応答だけ返す）","戻り値":"{server,port}（Promise）","副作用":"ローカルの待ち受けを開く"}
 */
function startChat() {
  const server = http.createServer((req, res) => {
    if (req.method === 'POST' && req.url === '/package') {
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify({ models: [] }));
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
 * {"責務":"画面を開き、履歴を入れた状態で試験の処理を行う（終了時にブラウザとサーバーを閉じる）","引数":{"fn":"画面を受け取る試験の処理"},"副作用":"ブラウザとサーバーを起動し、終了時に閉じる"}
 */
async function withChat(fn) {
  const { server, port } = await startChat();
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/`);
    await page.evaluate(([k, v]) => window.localStorage.setItem(k, v), [HISTORY_KEY, JSON.stringify(HISTORY)]);
    await page.reload();
    await page.waitForSelector('#chat-title-box', { timeout: 10000 });
    await fn(page, port);
  } finally {
    await browser.close();
    server.closeAllConnections();
    server.close();
  }
}

/**
 * {"責務":"名前の変更欄に文字を入れて送信し、状態欄の文を返す","引数":{"page":"画面","text":"入れる名前"},"戻り値":"状態欄の文（Promise）"}
 */
async function submitTitle(page, text) {
  await page.fill('#chat-title-input', text);
  await page.click('#chat-title-save');
  return page.textContent('#chat-title-status');
}

test('空の名前は拒否され、保存されない', async () => {
  await withChat(async (page) => {
    const msg = await submitTitle(page, '   ');
    assert.ok(msg.includes('名前を入れてください'), '空の名前を拒否する文が出ない');
    const stored = await page.evaluate((k) => window.localStorage.getItem(k), TITLE_KEY);
    assert.strictEqual(stored, null, '空の名前が保存された');
  });
});

test('前後の空白を除いた名前が保存され、再読込後も出る', async () => {
  await withChat(async (page, port) => {
    const msg = await submitTitle(page, '  旅行の計画  ');
    assert.ok(msg.includes('名前を変えました'), '保存できた文が出ない');
    const stored = await page.evaluate((k) => window.localStorage.getItem(k), TITLE_KEY);
    assert.strictEqual(stored, '旅行の計画');

    await page.reload();
    await page.waitForSelector('#chat-title-box', { timeout: 10000 });
    assert.strictEqual(await page.inputValue('#chat-title-input'), '旅行の計画');
  });
});

test('名前の変更で会話履歴は変わらない', async () => {
  await withChat(async (page) => {
    await submitTitle(page, '別の名前');
    const hist = await page.evaluate((k) => JSON.parse(window.localStorage.getItem(k)), HISTORY_KEY);
    assert.deepStrictEqual(hist, HISTORY, '履歴が変わった');
  });
});

test('上限（60 文字）を超える名前は拒否される', async () => {
  await withChat(async (page) => {
    const msg = await submitTitle(page, 'あ'.repeat(61));
    assert.ok(msg.includes('60 文字までです'), '上限を超えた文が出ない');
    const stored = await page.evaluate((k) => window.localStorage.getItem(k), TITLE_KEY);
    assert.strictEqual(stored, null, '上限を超えた名前が保存された');
  });
});
