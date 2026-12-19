// gui/chat の段階表示（stream）と「停止」の組み合わせの試験（Z102）。
// 段階応答の本文が届いている途中で「停止」を押しても止まること、止めた後も届いた本文が消えないことを、実際のボタン操作で確かめる。
// 一時的な静的サーバーで gui/chat を配り、/package は試験用の偽の NDJSON の応答を返す（test_chat_w44_stop_regen.js と同じ方式）。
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
 * {"責務":"gui/chat を配る一時サーバーを起動する（/package は api に任せる）","処理":["capabilities には固定の機能一覧を返す","それ以外の /package の POST は api へ渡す","静的ファイルは gui/chat から配る"],"引数":{"api":"(req,res,body)=>なし。capabilities 以外の /package の POST を受ける関数"},"戻り値":"Promise<{server,port}>"}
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
 * {"責務":"NDJSON の応答の行を書き出す（end が真なら閉じ、偽なら開いたままにする）","処理":["Content-Type を application/x-ndjson にして行を一つずつ書く","end が真なら応答を閉じる"],"引数":{"res":"応答","items":"書く辞書の配列","end":"閉じるなら true"},"戻り値":"なし","副作用":"応答を書く"}
 */
function sendNdjson(res, items, end) {
  res.writeHead(200, { 'Content-Type': 'application/x-ndjson; charset=utf-8' });
  items.forEach((it) => res.write(JSON.stringify(it) + '\n'));
  if (end) { res.end(); }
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

/**
 * {"責務":"会話の「途中まで表示（段階応答）」を ON にして、次の要求に stream: true を付けさせる","処理":["チェック欄を ON にする","change を発火させ、設定を保存させる"],"引数":{"page":"チャット画面"},"戻り値":"Promise","副作用":"画面の設定欄を変える（localStorage に保存される）"}
 */
async function enableStream(page) {
  await page.evaluate(() => {
    const c = document.getElementById('conv-stream');
    c.checked = true;
    c.dispatchEvent(new Event('change'));
  });
}

test('Z102: 段階表示の途中で停止すると、届いた本文は消えず、再読込の後も残る', async () => {
  const seen = []; // 受け取った要求の stream の値
  await run((req, res, body) => {
    seen.push(body.stream);
    // 二片だけ届けて、応答は閉じない（生成の途中のまま止める）
    sendNdjson(res, [{ text: 'こんに' }, { text: 'ちは' }], false);
  }, async (page) => {
    await enableStream(page);
    await page.fill('#input', '質問A');
    await page.click('#send');
    await page.waitForFunction(() => {
      const b = document.querySelector('.msg.bot');
      return b && b.textContent === 'こんにちは';
    }, null, T);
    await page.waitForSelector('#stop:not([hidden])', T);
    await page.click('#stop');
    await page.waitForSelector('#stop', { state: 'hidden', ...T });

    assert.match(await page.textContent('#status'), /停止しました/, '停止の表示が出る');
    assert.deepStrictEqual(seen, [true], '段階応答の要求として送られた');
    assert.strictEqual(await page.locator('.msg.bot').count(), 1, '届いた本文の一件が残る');
    assert.strictEqual(await page.locator('.msg.bot').textContent(), 'こんにちは', '届いた本文は消えない');

    await page.reload();
    await page.waitForFunction(() => {
      const b = document.querySelector('.msg.bot');
      return b && b.textContent === 'こんにちは';
    }, null, T);
    assert.strictEqual(await page.locator('.msg.bot').count(), 1, '再読込の後も本文の一件が残る（履歴に保存されている）');
  });
});

test('Z102: 段階表示が最後まで届くと、本文は一件だけで全文になり、完了の表示が出る', async () => {
  await run((req, res, body) => {
    sendNdjson(res, [{ text: '一' }, { text: '二' }, { text: '三' }, { done: true, pieces: 3 }], true);
  }, async (page) => {
    await enableStream(page);
    await page.fill('#input', '質問B');
    await page.click('#send');
    await page.waitForFunction(() => {
      const b = document.querySelector('.msg.bot');
      return b && b.textContent === '一二三';
    }, null, T);
    await page.waitForSelector('#stop', { state: 'hidden', ...T });

    assert.match(await page.textContent('#status'), /段階応答が完了しました/, '完了の表示が出る');
    assert.strictEqual(await page.locator('.msg.bot').count(), 1, '同じ返答が二重に出ない');
    assert.strictEqual(await page.locator('.msg.user').count(), 1, '利用者の発言は一件');
    assert.strictEqual(await page.isDisabled('#regen'), false, '完了の後は再生成できる');
  });
});
