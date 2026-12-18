// gui/chat の会話の削除（W33）の到達の試験。既存の「消す」ボタン（U1406）が一覧から押せ、保存から消え、再読込後も消えたままであることを確かめる。
// 画面の操作は、一時的な静的サーバーとブラウザ（Playwright の Chromium）で試す。新しい削除の処理は足さない。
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

/**
 * {"責務":"gui/chat を配る一時サーバーを起動する（/package は空の機能の応答だけ返す）","処理":["/package には空のモデル一覧を返す","gui/chat の静的ファイルを返す","存在しないファイルは 404"],"戻り値":"{server,port}（Promise）","副作用":"ローカルの 127.0.0.1 で待ち受ける"}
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
 * {"責務":"保存されている会話（localStorage の履歴）を読む","引数":{"page":"画面"},"戻り値":"履歴の配列（Promise）","副作用":"なし（読むだけ）"}
 */
function savedHistory(page) {
  return page.evaluate((key) => JSON.parse(window.localStorage.getItem(key) || '[]'), HISTORY_KEY);
}

test('W33: 一覧の「消す」で会話の一件を外すと、画面と保存から消え、再読込後も消えたままになる', async () => {
  const seed = [
    { role: 'user', text: 'いち' },
    { role: 'bot', text: 'に' },
    { role: 'user', text: 'さん' },
  ];
  const { server, port } = await startChat();
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/`);
    await page.evaluate(([key, h]) => window.localStorage.setItem(key, JSON.stringify(h)), [HISTORY_KEY, seed]);
    await page.reload();
    await page.waitForSelector('.msg-del', { timeout: 10000 });

    // 一覧の先頭の「消す」を押せること（押せない時は click が失敗する）
    await page.locator('.msg-del').nth(0).click();
    assert.deepStrictEqual(await page.locator('.msg').allTextContents(), ['に', 'さん'], '画面から一件消える');
    assert.deepStrictEqual(await savedHistory(page), seed.slice(1), '保存からも同じ一件が消える');
    assert.ok(await page.evaluate((key) => window.localStorage.getItem(key) !== null, HISTORY_KEY), '保存のキーは変わらない');

    // 再読込後も消えたまま
    await page.reload();
    await page.waitForSelector('.msg-del', { timeout: 10000 });
    assert.deepStrictEqual(await page.locator('.msg').allTextContents(), ['に', 'さん'], '再読込後も消えたまま');

    // 残りを一件ずつ消すと、保存は空になる
    await page.locator('.msg-del').nth(0).click();
    await page.locator('.msg-del').nth(0).click();
    assert.strictEqual(await page.locator('.msg').count(), 0, '全件消すと一覧は空');
    assert.deepStrictEqual(await savedHistory(page), [], '保存も空になる');
  } finally {
    await browser.close();
    server.closeAllConnections();
    server.close();
  }
});
