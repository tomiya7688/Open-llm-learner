// チャット画面の会話の保存（W24）の試験。再読込しても直前の会話が出ることを、ブラウザ（Playwright の Chromium）で確かめる。
// 確かめること: (a) 保存された会話は再読込後も同じ順で出る、(b) 保存の形は role・text・kind だけ（画像の画素は入らない）、
// (c) 上限は 50 件（読むときも保存するときも古い方から捨てる）、(d) 一つの発言は 8000 文字までに切って保存する、
// (e) 壊れた値では空の会話で開き、例外にならない。通信は一時的な静的サーバーだけ（/package は空の応答）。
// 保存先は既存の "oll.chat.history.v1"（U2905 の検索・U1406 の試験と同じキー）。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const KEY = 'oll.chat.history.v1';

/**
 * {"責務":"gui/chat を配る一時サーバーを起動する（/package は空の機能の応答だけ返す）","戻り値":"{server,port}（Promise）","副作用":"ローカルの待ち受けポートを一つ開く"}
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
 * {"責務":"localStorage に値を入れて再読込し、画面の試験の処理を行う（保存の読み戻しを確かめる）","引数":{"raw":"保存する文字列（JSON 等）","fn":"(page)=>Promise の試験の処理"},"副作用":"ブラウザを起動して閉じる"}
 */
async function withStoredValue(raw, fn) {
  const { server, port } = await startChat();
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/`);
    await page.evaluate(([k, v]) => window.localStorage.setItem(k, v), [KEY, raw]);
    await page.reload();
    await page.waitForSelector('#status', { timeout: 10000 });
    await fn(page);
  } finally {
    await browser.close();
    server.closeAllConnections();
    server.close();
  }
}

/**
 * {"責務":"保存されている会話の値を読む","引数":{"page":"画面"},"戻り値":"保存された配列（Promise）"}
 */
function storedList(page) {
  return page.evaluate((k) => JSON.parse(window.localStorage.getItem(k)), KEY);
}

/**
 * {"責務":"消すボタンを一つ押して、保存し直させる（保存の処理を通す）","引数":{"page":"画面","index":"押す発言の位置"},"副作用":"保存の値と画面を変える"}
 */
async function triggerSave(page, index) {
  await page.locator('.msg-del').nth(index).click();
}

test('W24: 保存した会話は再読込後も同じ順で出る', async () => {
  const seed = [
    { role: 'user', text: 'いち' },
    { role: 'bot', text: 'に' },
    { role: 'user', text: 'さん', kind: 'gen' },
  ];
  await withStoredValue(JSON.stringify(seed), async (page) => {
    assert.strictEqual(await page.locator('.msg').count(), 3, '再読込後に三件とも出る');
    assert.match(await page.textContent('.msg.user >> nth=0'), /いち/);
    assert.match(await page.textContent('.msg.bot >> nth=0'), /に/);
    assert.match(await page.textContent('.msg.user >> nth=1'), /さん/);
  });
});

test('W24: 保存の形は role・text・kind だけで、画像の画素などは入らない', async () => {
  const seed = [
    { role: 'user', text: 'いち' },
    { role: 'bot', text: 'に' },
    { role: 'user', text: 'さん' },
  ];
  await withStoredValue(JSON.stringify(seed), async (page) => {
    await triggerSave(page, 1);
    const list = await storedList(page);
    assert.deepStrictEqual(list, [{ role: 'user', text: 'いち' }, { role: 'user', text: 'さん' }]);
    for (const item of list) {
      for (const key of Object.keys(item)) {
        assert.ok(['role', 'text', 'kind'].includes(key), `項目 ${key} は保存しない`);
      }
    }
  });
});

test('W24: 会話は 50 件まで。再読込では新しい 50 件だけ出て、保存でも 50 件以内に保たれる', async () => {
  const seed = [];
  for (let i = 0; i < 60; i++) { seed.push({ role: i % 2 ? 'bot' : 'user', text: `発言${i}` }); }
  await withStoredValue(JSON.stringify(seed), async (page) => {
    assert.strictEqual(await page.locator('.msg').count(), 50, '表示は 50 件');
    assert.match(await page.textContent('.msg >> nth=0'), /発言10/, '古い 10 件は出ない');
    await triggerSave(page, 0);
    const list = await storedList(page);
    assert.strictEqual(list.length, 49, '一件消した後は 49 件');
    assert.strictEqual(list[0].text, '発言11', '残りは新しい方の並び');
    assert.ok(list.length <= 50);
  });
});

test('W24: 一つの発言は 8000 文字までに切って保存する', async () => {
  const long = 'あ'.repeat(9000);
  const seed = [{ role: 'user', text: long }, { role: 'bot', text: '短い' }];
  await withStoredValue(JSON.stringify(seed), async (page) => {
    await triggerSave(page, 1);
    const list = await storedList(page);
    assert.strictEqual(list.length, 1);
    assert.strictEqual(list[0].text.length, 8000, '長い発言は 8000 文字に切られる');
  });
});

test('W24: 壊れた保存値では空の会話で開き、例外にしない', async () => {
  await withStoredValue('{壊れた', async (page) => {
    assert.strictEqual(await page.locator('.msg').count(), 0, '空の会話で開く');
    assert.strictEqual(await page.locator('#status').count(), 1, '画面は動いている');
  });
});
