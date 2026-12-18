// gui/chat の画像の添付の送信停止（W14）の試験。上限を超える画像は、送信前に検査で止まり、理由が画面に出ることを確かめる。
// 確かめること: (a) 上限超えの画像は image_describe の要求が送られない、(b) 理由（上限の文）が操作欄と状態欄に出る、
// (c) 会話に画像の送信の発言が出ない。Playwright の Chromium で実際の画面を動かす。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');
const OVER_BYTES = 5000001; // 上限（5000000 バイト）を一つ超える

/**
 * {"責務":"gui/chat を配り、/package の要求を受ける一時サーバーを起動する","引数":{"api":"(body)=>応答の辞書。/package の要求の本文を受ける関数"},"戻り値":"Promise<{server,port}>"}
 */
function startChat(api) {
  const server = http.createServer((req, res) => {
    if (req.method === 'POST' && req.url === '/package') {
      let raw = '';
      req.on('data', (c) => { raw += c; });
      req.on('end', () => {
        const doc = api(raw ? JSON.parse(raw) : {});
        res.writeHead(200, { 'Content-Type': 'application/json' });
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

test('W14: 上限を超える画像は送信されず、理由が操作欄と状態欄に出る', async () => {
  const describeRequests = []; // image_describe の要求（送られたら失敗）
  const { server, port } = await startChat((body) => {
    if (body.kind === 'capabilities') {
      return { image_describe: true, image_generate: false, image_channels: 1, image_patch: 4, models: [] };
    }
    if (body.kind === 'image_describe') { describeRequests.push(body); return { text: '説明です' }; }
    return { text: '返答です' };
  });
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/`);
    await page.waitForSelector('#image-pick:not([hidden])', { timeout: 10000 });
    // 上限を超える大きさの画像を選ぶ（中身は検査で止まるので使われない）
    await page.setInputFiles('#image-file', { name: 'big.png', mimeType: 'image/png', buffer: Buffer.alloc(OVER_BYTES) });
    await page.waitForFunction(() => document.getElementById('status').textContent.includes('画像を送れません'), null, { timeout: 10000 });
    const status = await page.textContent('#status');
    const note = await page.textContent('#image-note');
    const bubbles = await page.locator('.msg.user').count();
    // 送られていないことを、少し待ってから確かめる
    await page.waitForTimeout(500);
    assert.ok(status.includes('5000000'), '状態欄に上限の理由が出る: ' + status);
    assert.ok(note.includes('画像を送れません') && note.includes('5000000'), '操作欄に上限の理由が出る: ' + note);
    assert.strictEqual(bubbles, 0, '会話に画像の送信の発言が出ない');
  } finally {
    await browser.close();
    server.close();
  }
  assert.strictEqual(describeRequests.length, 0, '上限超えの画像は image_describe として送られない');
});
