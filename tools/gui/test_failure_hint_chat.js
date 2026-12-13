// チャット画面の失敗の対処文の試験（U950）。/package の記憶・容量の失敗で、符号の対処文を欄に出すことを確かめる。
// test_chat_flow.js と同じ方式で、一時的な静的サーバーで gui/chat を配り、/package は試験用の偽の応答で返す。
// ブラウザは Playwright の Chromium を使う。実行は node --test test_failure_hint_chat.js。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');
const CAPS = { image_describe: false, image_generate: false, image_channels: 1, image_patch: 4, models: [] };
const MEMORY_HINT = '学習の規模を下げるため、上の「用途」でより小さいものを選ぶか、詳細設定で退避先を指定して、もう一度開始してください。';

/**
 * {"責務":"gui/chat を配る一時サーバーを起動する（/package は api に任せる）","引数":{"api":"(req,res,body)=>なし。/package の POST を受ける関数"},"戻り値":"Promise<{server,port}>"}
 */
function startChat(api) {
  const server = http.createServer((req, res) => {
    if (req.method === 'POST' && req.url === '/package') {
      let raw = '';
      req.on('data', (c) => { raw += c; });
      req.on('end', () => {
        const body = raw ? JSON.parse(raw) : {};
        if (body.kind === 'capabilities') { sendJson(res, 200, CAPS); return; }
        api(req, res, body);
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
 * {"責務":"JSON の応答を返す","引数":{"res":"応答","status":"HTTP の状態","doc":"JSON の辞書"}}
 */
function sendJson(res, status, doc) {
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' });
  res.end(JSON.stringify(doc));
}

/**
 * {"責務":"サーバーとブラウザを用意して試験の処理を行い、必ず閉じる","引数":{"api":"/package の偽の応答","fn":"(page,port)=>Promise"},"副作用":"サーバーとブラウザの起動・停止"}
 */
async function run(api, fn) {
  const { server, port } = await startChat(api);
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/`);
    await fn(page, port);
  } finally {
    await browser.close();
    server.closeAllConnections();
    server.close();
  }
}

const T = { timeout: 10000 };

test('U950: 記憶不足の失敗で、学習の規模を下げる案内を欄に出し、次の送信で消す', async () => {
  let calls = 0;
  await run((req, res) => {
    calls += 1;
    if (calls === 1) { sendJson(res, 500, { error: 'MemoryError: ', code: 'OUT_OF_MEMORY', hint: MEMORY_HINT }); return; }
    sendJson(res, 200, { text: '返答' });
  }, async (page) => {
    assert.strictEqual(await page.locator('#chat-hint').isVisible(), false, '送信前は対処文を出さない');
    await page.fill('#input', 'こんにちは');
    await page.click('#send');
    await page.waitForFunction(() => /規模を下げる/.test(document.getElementById('chat-hint').textContent), null, T);
    assert.strictEqual(await page.innerText('#chat-hint'), MEMORY_HINT);

    await page.fill('#input', 'もう一度');
    await page.click('#send');
    await page.waitForSelector('.msg.bot', T);
    assert.strictEqual(await page.locator('#chat-hint').isVisible(), false, '次の送信で対処文が消える');
  });
});

test('U950: 対処文の無い失敗は、対処文の欄を出さない（状態欄の文だけ）', async () => {
  await run((req, res) => sendJson(res, 400, { error: '文脈が長すぎます' }), async (page) => {
    await page.fill('#input', '長い文');
    await page.click('#send');
    await page.waitForFunction(() => /文脈が長すぎます/.test(document.getElementById('status').textContent), null, T);
    assert.strictEqual(await page.locator('#chat-hint').isVisible(), false);
  });
});
