// gui/chat の画面操作の試験（U909）。履歴・停止・再生成・画像を、実際のボタン操作で確かめる。
// 一時的な静的サーバーで gui/chat を配り、/package は試験用の偽の応答で返す（test_chat_app.js と同じ方式）。
// ブラウザは Playwright の Chromium を使う。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');
const PNG_1X1 = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=', 'base64');
const CAPS = { image_describe: true, image_generate: true, image_channels: 1, image_patch: 4, models: [] };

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

test('U909: 送信すると応答が出て、履歴が残り、再読込の後も復元される', async () => {
  await run((req, res, body) => sendJson(res, 200, { text: `返答:${body.text}` }), async (page) => {
    await page.fill('#input', 'こんにちは');
    await page.click('#send');
    await page.waitForSelector('.msg.bot', T);
    assert.strictEqual(await page.textContent('.msg.user'), 'こんにちは');
    assert.strictEqual(await page.textContent('.msg.bot'), '返答:こんにちは');
    assert.strictEqual(await page.inputValue('#input'), '', '送信後は入力欄が空になる');

    await page.reload();
    await page.waitForSelector('.msg.bot', T);
    assert.strictEqual(await page.locator('.msg').count(), 2, '履歴が復元される');
    assert.strictEqual(await page.textContent('.msg.bot'), '返答:こんにちは');

    // 「履歴を消す」は確認を出す（U1406）。この試験では了承する
    page.once('dialog', (d) => d.accept());
    await page.click('#clear');
    assert.strictEqual(await page.locator('.msg').count(), 0, '「履歴を消す」で画面から消える');
    await page.reload();
    assert.strictEqual(await page.locator('.msg').count(), 0, '消した履歴は再読込でも戻らない');
  });
});

test('U909: 停止ボタンで生成が止まり、返答は出ず、再び送れる', async () => {
  let calls = 0;
  await run((req, res, body) => {
    calls += 1;
    if (calls === 1) { return; } // 一回目は応答しない（生成中のまま）
    sendJson(res, 200, { text: '二回目の返答' });
  }, async (page) => {
    assert.strictEqual(await page.isHidden('#stop'), true, '送信前は停止ボタンが出ない');
    await page.fill('#input', '長い生成');
    await page.click('#send');
    await page.waitForSelector('#stop:not([hidden])', T);
    assert.strictEqual(await page.isDisabled('#send'), true, '生成中は送信できない');
    await page.click('#stop');
    await page.waitForSelector('#stop', { state: 'hidden', ...T });
    assert.match(await page.textContent('#status'), /停止しました/);
    assert.strictEqual(await page.locator('.msg.bot').count(), 0, '止めた生成の返答は出ない');
    assert.strictEqual(await page.isDisabled('#send'), false, '止めた後は送信できる');

    await page.fill('#input', '続き');
    await page.click('#send');
    await page.waitForSelector('.msg.bot', T);
    assert.strictEqual(await page.textContent('.msg.bot'), '二回目の返答');
  });
});

test('U909: 再生成で最後の返答が出し直され、同じ発言が送り直される', async () => {
  const seen = [];
  await run((req, res, body) => {
    seen.push(body.text);
    sendJson(res, 200, { text: `返答${seen.length}` });
  }, async (page) => {
    assert.strictEqual(await page.isDisabled('#regen'), true, '発言が無い間は再生成できない');
    await page.fill('#input', '質問です');
    await page.click('#send');
    await page.waitForFunction(() => document.querySelector('.msg.bot') && document.querySelector('.msg.bot').textContent === '返答1', null, T);
    await page.waitForSelector('#regen:not([disabled])', T);
    await page.click('#regen');
    await page.waitForFunction(() => document.querySelector('.msg.bot') && document.querySelector('.msg.bot').textContent === '返答2', null, T);
    assert.deepStrictEqual(seen, ['質問です', '質問です'], '同じ発言が送り直される');
    assert.strictEqual(await page.locator('.msg.user').count(), 1, '利用者の発言は増えない');
    assert.strictEqual(await page.locator('.msg.bot').count(), 1, '返答は置き換わる（増えない）');
  });
});

test('U909: 画像を送ると、送った旨の発言・送った画像（img）・画像の説明が出る（U910）', async () => {
  let sent = null;
  await run((req, res, body) => {
    if (body.kind === 'image_describe') { sent = body.pixels; sendJson(res, 200, { text: '白い点です' }); return; }
    sendJson(res, 200, { text: '想定外' });
  }, async (page) => {
    await page.waitForSelector('#image-pick:not([hidden])', T);
    const [chooser] = await Promise.all([page.waitForEvent('filechooser'), page.click('#image-pick')]);
    await chooser.setFiles({ name: 'pic.png', mimeType: 'image/png', buffer: PNG_1X1 });
    await page.waitForSelector('.msg.bot', T);
    assert.ok(Array.isArray(sent) && sent.length === 32, '32×32 の画素が送られる');
    assert.match(await page.textContent('.msg.user'), /画像を送りました: pic\.png/);
    assert.strictEqual(await page.textContent('.msg.bot'), '画像の説明: 白い点です');
    assert.ok(await page.locator('#log img').count() >= 1, '送った画像が img として表示される');
    assert.strictEqual(await page.locator('.msg.user img').count(), 1, '画像は利用者の発言の中に出る');
    assert.match(await page.getAttribute('.msg.user img', 'src'), /^blob:/, 'src は送った画像のファイルを指す');
    const shown = await page.evaluate(() => { const i = document.querySelector('.msg.user img'); return { ok: i.complete && i.naturalWidth === 1 && i.naturalHeight === 1, fits: i.getBoundingClientRect().width <= document.getElementById('log').clientWidth }; });
    assert.strictEqual(shown.ok, true, '送った 1×1 の画像として読み込まれる');
    assert.strictEqual(shown.fits, true, '画像は会話の画面の幅に収まる');
  });
});

test('U909: 画像を生成すると、指示文と画像（canvas）が表示される', async () => {
  await run((req, res, body) => {
    if (body.kind === 'image_generate') { sendJson(res, 200, { prompt: '白黒の市松', pgm: 'P2 2 2 255 0 255 255 0' }); return; }
    sendJson(res, 200, { text: '想定外' });
  }, async (page) => {
    await page.waitForSelector('#image-gen:not([hidden])', T);
    await page.fill('#input', '市松模様');
    await page.click('#image-gen');
    await page.waitForSelector('.msg.bot canvas', T);
    assert.match(await page.textContent('.msg.bot'), /画像の指示文: 白黒の市松/);
    assert.strictEqual(await page.getAttribute('.msg.bot canvas', 'aria-label'), '生成した画像');
    const px = await page.evaluate(() => Array.from(document.querySelector('.msg.bot canvas').getContext('2d').getImageData(0, 0, 2, 2).data));
    assert.deepStrictEqual(px.filter((_, i) => i % 4 === 0), [0, 255, 255, 0], '画素が描かれる');
  });
});
