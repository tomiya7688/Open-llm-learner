// gui/chat の「停止」と「再生成」の組み合わせの試験（W44）。
// 既存の U909（test_chat_flow.js）は、停止と再生成をそれぞれ単独で確かめる。
// ここでは、停止の後の再生成と、再生成の途中での停止を、実際のボタン操作で確かめる。
// 一時的な静的サーバーで gui/chat を配り、/package は試験用の偽の応答で返す（test_chat_flow.js と同じ方式）。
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
const T = { timeout: 10000 };

/**
 * {"責務":"gui/chat を配る一時サーバーを起動する（/package は api に任せる）","処理":["capabilities には固定の機能一覧を返す","それ以外の /package は api へ渡す","静的ファイルは gui/chat から配る"],"引数":{"api":"(req,res,body)=>なし。capabilities 以外の /package の POST を受ける関数"},"戻り値":"Promise<{server,port}>"}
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
 * {"責務":"JSON の応答を返す","処理":["Content-Type を JSON にして本文を書き出す"],"引数":{"res":"応答","status":"HTTP の状態","doc":"JSON の辞書"},"戻り値":"なし","副作用":"応答を閉じる"}
 */
function sendJson(res, status, doc) {
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' });
  res.end(JSON.stringify(doc));
}

/**
 * {"責務":"サーバーとブラウザを用意して試験の処理を行い、必ず閉じる","処理":["一時サーバーを起動する","ブラウザでチャット画面を開く","fn を実行し、最後に必ずブラウザとサーバーを閉じる"],"引数":{"api":"/package の偽の応答","fn":"(page)=>Promise の試験の処理"},"戻り値":"Promise","副作用":"サーバーとブラウザの起動・停止"}
 */
async function run(api, fn) {
  const { server, port } = await startChat(api);
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/`);
    await fn(page);
  } finally {
    await browser.close();
    server.closeAllConnections();
    server.close();
  }
}

test('W44: 生成を止めた後の再生成は、止めた発言をそのまま送り直す', async () => {
  const seen = []; // 受け取った発言の本文
  await run((req, res, body) => {
    seen.push(body.text);
    if (seen.length === 1) { return; } // 一回目は応答しない（生成中のまま止める）
    sendJson(res, 200, { text: '止めた後の返答' });
  }, async (page) => {
    await page.fill('#input', '質問A');
    await page.click('#send');
    await page.waitForSelector('#stop:not([hidden])', T);
    await page.click('#stop');
    await page.waitForSelector('#stop', { state: 'hidden', ...T });
    assert.strictEqual(await page.isDisabled('#regen'), false, '止めた後、直前の利用者の発言があるので再生成できる');

    await page.click('#regen');
    await page.waitForFunction(() => document.querySelector('.msg.bot') && document.querySelector('.msg.bot').textContent === '止めた後の返答', null, T);
    assert.deepStrictEqual(seen, ['質問A', '質問A'], '止めた発言が同じ本文で送り直される');
    assert.strictEqual(await page.locator('.msg.user').count(), 1, '利用者の発言は増えない');
    assert.strictEqual(await page.locator('.msg.bot').count(), 1, '返答は一つだけ出る');
  });
});

test('W44: 再生成の途中で止めると、返答は出ず、再生成はもう一度できる', async () => {
  const seen = [];
  await run((req, res, body) => {
    seen.push(body.text);
    if (seen.length === 2) { return; } // 再生成の一回目は応答しない
    sendJson(res, 200, { text: `返答${seen.length}` });
  }, async (page) => {
    await page.fill('#input', '質問B');
    await page.click('#send');
    await page.waitForFunction(() => document.querySelector('.msg.bot') && document.querySelector('.msg.bot').textContent === '返答1', null, T);

    await page.waitForSelector('#regen:not([disabled])', T);
    await page.click('#regen');
    await page.waitForSelector('#stop:not([hidden])', T);
    assert.strictEqual(await page.isDisabled('#regen'), true, '生成中は再生成できない');
    await page.click('#stop');
    await page.waitForSelector('#stop', { state: 'hidden', ...T });
    assert.match(await page.textContent('#status'), /停止しました/);
    assert.strictEqual(await page.locator('.msg.bot').count(), 0, '再生成で外した古い返答は戻らず、止めた生成の返答も出ない');
    assert.strictEqual(await page.locator('.msg.user').count(), 1, '利用者の発言は残る');
    assert.strictEqual(await page.isDisabled('#regen'), false, '止めた後にもう一度再生成できる');

    await page.click('#regen');
    await page.waitForFunction(() => document.querySelector('.msg.bot') && document.querySelector('.msg.bot').textContent === '返答3', null, T);
    assert.deepStrictEqual(seen, ['質問B', '質問B', '質問B'], '同じ発言が三回送られる');
    assert.strictEqual(await page.locator('.msg.bot').count(), 1, '返答は一つだけ出る');
  });
});
