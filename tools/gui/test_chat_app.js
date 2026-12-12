// gui/chat/app.js の試験（U451・U454・U455）。一時的な静的サーバーで gui/chat を配り、
// /package は試験用の応答（fetch を置き換える代わり）で返す。ブラウザは Playwright の Chromium を使う。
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
 * {"責務":"gui/chat を配る一時サーバーを起動する（/package は api に任せる）","引数":{"api":"(req,res,body)=>なし。/package の POST を受ける関数"},"戻り値":"{server,port}"}
 */
function startChat(api, ops) {
  const server = http.createServer((req, res) => {
    if (req.method === 'POST' && req.url === '/ops/resource_set' && ops) { // 走行中の資源の設定（U712）
      let raw = '';
      req.on('data', (c) => { raw += c; });
      req.on('end', () => ops(req, res, raw ? JSON.parse(raw) : {}));
      return;
    }
    if (req.method === 'POST' && req.url === '/package') {
      let raw = '';
      req.on('data', (c) => { raw += c; });
      req.on('end', () => api(req, res, raw ? JSON.parse(raw) : {}));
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
 * {"責務":"ブラウザで画面を開き、試験の処理を行って閉じる","引数":{"port":"配信のポート","fn":"(page)=>Promise の試験の処理"},"副作用":"ブラウザを起動して閉じる"}
 */
async function withPage(port, fn) {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/`);
    await fn(page);
  } finally {
    await browser.close();
  }
}

const SECRET = 's3cret-token-value';

test('U451: 401 の時にトークンの入力欄が出て、入れた後は Bearer で送る', async () => {
  const seen = []; // 受け取った Authorization の値
  const { server, port } = await startChat((req, res, body) => {
    seen.push(req.headers.authorization || '');
    if (req.headers.authorization !== `Bearer ${SECRET}`) { sendJson(res, 401, { error: '認証が必要です' }); return; }
    if (body.kind === 'capabilities') { sendJson(res, 200, { image_generate: false, image_describe: false, models: [{ id: 'm' }] }); return; }
    sendJson(res, 200, { text: '返答です' });
  });
  try {
    await withPage(port, async (page) => {
      // 最初の capabilities が 401 なので、入力欄が出る
      await page.waitForSelector('#token-box:not([hidden])', { timeout: 10000 });
      assert.strictEqual(await page.getAttribute('#token-input', 'type'), 'password');

      // トークンを入れると欄は消え、以後の要求に Bearer が付く
      await page.fill('#token-input', SECRET);
      await page.click('#token-set');
      await page.waitForSelector('#token-box', { state: 'hidden', timeout: 10000 });
      assert.strictEqual(await page.inputValue('#token-input'), '', '入力欄は送った後に空になる');
      await page.fill('#input', 'こんにちは');
      await page.click('#send');
      await page.waitForSelector('.msg.bot', { timeout: 10000 });
      assert.strictEqual(await page.textContent('.msg.bot'), '返答です');
      assert.ok(seen.includes(`Bearer ${SECRET}`), '要求は Bearer で送られる');

      // トークンは保存されない（localStorage に値も鍵も無い）
      const stored = await page.evaluate(() => JSON.stringify(window.localStorage));
      assert.ok(!stored.includes(SECRET), 'localStorage にトークンが無い');

      // 再読込では保存されていないので、入力欄がまた出る
      await page.reload();
      await page.waitForSelector('#token-box:not([hidden])', { timeout: 10000 });
    });
  } finally {
    server.close();
  }
});

test('U451: 401 でないなら入力欄は出ない', async () => {
  const { server, port } = await startChat((req, res, body) => {
    if (body.kind === 'capabilities') { sendJson(res, 200, { image_generate: false, image_describe: false, models: [] }); return; }
    sendJson(res, 200, { text: '返答です' });
  });
  try {
    await withPage(port, async (page) => {
      await page.waitForTimeout(500);
      assert.strictEqual(await page.isVisible('#token-box'), false);
    });
  } finally {
    server.close();
  }
});

// 1×1 の PNG（画像として読める最小の見本）
const PNG_1X1 = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=', 'base64');

/**
 * {"責務":"画像の送信を一回行い、送られた画素の一辺を返す（capabilities の image_size を指定できる）","引数":{"imageSize":"capabilities に載せる image_size（undefined なら載せない）"},"戻り値":"Promise<送られた画素の一辺>"}
 */
async function sentSide(imageSize) {
  let sent = null;
  const caps = { image_describe: true, image_generate: false, image_channels: 1, image_patch: 4, models: [] };
  if (imageSize !== undefined) caps.image_size = imageSize;
  const { server, port } = await startChat((req, res, body) => {
    if (body.kind === 'capabilities') { sendJson(res, 200, caps); return; }
    if (body.kind === 'image_describe') { sent = body.pixels; sendJson(res, 200, { text: '説明です' }); return; }
    sendJson(res, 200, { text: '返答です' });
  });
  try {
    await withPage(port, async (page) => {
      await page.waitForSelector('#image-pick:not([hidden])', { timeout: 10000 });
      await page.setInputFiles('#image-file', { name: 'a.png', mimeType: 'image/png', buffer: PNG_1X1 });
      await page.waitForSelector('.msg.bot', { timeout: 10000 });
    });
  } finally {
    server.close();
  }
  assert.ok(Array.isArray(sent), '画像の説明の要求が送られる');
  assert.strictEqual(sent[0].length, sent.length, '縦と横が同じ一辺になる');
  return sent.length;
}

test('U454: capabilities の image_size があれば、画像はその大きさで送る', async () => {
  assert.strictEqual(await sentSide(16), 16);
});

test('U454: image_size が無ければ、画像は既定の 32×32 で送る', async () => {
  assert.strictEqual(await sentSide(undefined), 32);
});

test('U454: image_size が patch の倍数でなければ、既定の 32×32 で送る', async () => {
  assert.strictEqual(await sentSide(6), 32);
});

test('U455: 画像の生成の指示文が履歴に残り、再読込の後の再生成で使われる', async () => {
  const gens = []; // 受け取った image_generate の要求の text
  const { server, port } = await startChat((req, res, body) => {
    if (body.kind === 'capabilities') {
      sendJson(res, 200, { image_describe: false, image_generate: true, image_channels: 1, image_patch: 4, models: [] });
      return;
    }
    if (body.kind === 'image_generate') {
      gens.push(body.text);
      sendJson(res, 200, { prompt: 'a bright sun', pgm: 'P2 2 2 255 0 255 255 0' });
      return;
    }
    sendJson(res, 200, { text: '返答です' });
  });
  try {
    await withPage(port, async (page) => {
      await page.waitForSelector('#image-gen:not([hidden])', { timeout: 10000 });
      await page.fill('#input', '太陽の絵');
      await page.click('#image-gen');
      await page.waitForSelector('canvas[aria-label="生成した画像"]', { timeout: 10000 });

      // 履歴（localStorage）に、利用者の指示文が kind:gen つきで残る
      const saved = JSON.parse(await page.evaluate(() => window.localStorage.getItem('oll.chat.history.v1')));
      assert.ok(saved.some((m) => m.role === 'user' && m.text === '太陽の絵' && m.kind === 'gen'), '指示文が履歴に残る');

      // 再読込の後も、再生成のボタンが使え、同じ指示文で生成し直す
      await page.reload();
      await page.waitForSelector('#regen:not([disabled])', { timeout: 10000 });
      await page.click('#regen');
      await page.waitForFunction(() => document.querySelectorAll('canvas[aria-label="生成した画像"]').length >= 1);
      await page.waitForTimeout(300);
    });
  } finally {
    server.close();
  }
  assert.deepStrictEqual(gens, ['太陽の絵', '太陽の絵'], '最初と再読込の後の再生成で、同じ指示文を送る');
});

// 資源の設定（U488）の既定。resource_modes.DEFAULTS と同じ値（core/cmd/mods/train/test_serve_package.py で突き合わせる）
const RESOURCE_DEFAULTS_EXPECTED = { serve_mode: 'limited', busy_nice: 0, busy_threads: 0, idle_nice: 10, idle_threads: 1, yield_when_gpu_busy: false, gpu_busy_min_mb: 256 };

test('U490・U488: capabilities に resource_modes が無い従来の配信では、資源の設定欄を出さない', async () => {
  const { server, port } = await startChat((req, res, body) => {
    if (body.kind === 'capabilities') { sendJson(res, 200, { image_generate: false, image_describe: false, models: [] }); return; }
    sendJson(res, 200, { text: '返答です' });
  });
  try {
    await withPage(port, async (page) => {
      await page.waitForTimeout(500);
      assert.strictEqual(await page.isVisible('#settings'), false);
      assert.strictEqual(await page.locator('#settings').getAttribute('hidden') !== null, true);
    });
  } finally { server.close(); }
});

test('U488: resource_modes がある時は既定の値を出し、不正な値は使わず、送信の本文に含めない', async () => {
  const bodies = []; // /package に届いた本文
  const { server, port } = await startChat((req, res, body) => {
    bodies.push(body);
    if (body.kind === 'capabilities') {
      sendJson(res, 200, { image_generate: false, image_describe: false, models: [],
        resource_modes: { ram_free_bytes: 8 * 1073741824, vram_free_bytes: null, cores: 8, alternatives: [] } });
      return;
    }
    sendJson(res, 200, { text: '返答です' });
  });
  try {
    await withPage(port, async (page) => {
      await page.waitForSelector('#settings:not([hidden])', { timeout: 10000 });
      await page.click('#settings summary');
      assert.match(await page.textContent('#settings-ref'), /空き RAM 8\.0 GiB/);

      // 既定の値が、起動時の設定の JSON に出る（既定は resource_modes.DEFAULTS と同じ）
      assert.deepStrictEqual(JSON.parse(await page.textContent('#settings-json')), RESOURCE_DEFAULTS_EXPECTED);

      // 範囲外・空・小数・0 のスレッド数（idle は 1 から）は使わない
      for (const [id, bad] of [['#rs-busy-nice', '20'], ['#rs-idle-threads', '0'], ['#rs-gpu-mb', '1.5'], ['#rs-busy-threads', '']]) {
        await page.fill(id, bad);
        assert.strictEqual(await page.getAttribute(id, 'aria-invalid'), 'true', `${id}=${bad}`);
      }
      assert.deepStrictEqual(JSON.parse(await page.textContent('#settings-json')), RESOURCE_DEFAULTS_EXPECTED, '誤った値は JSON に入らない');
      assert.match(await page.textContent('#settings-error'), /busy_nice/);

      // 正しい値に直すと、欄の誤りの印が消え、JSON に入る（直す前の既定は残る）
      await page.fill('#rs-busy-nice', '');
      await page.fill('#rs-busy-nice', '5');
      assert.strictEqual(await page.getAttribute('#rs-busy-nice', 'aria-invalid'), null);
      await page.fill('#rs-idle-threads', '2');
      await page.fill('#rs-busy-threads', '0');
      await page.fill('#rs-gpu-mb', '512');
      await page.selectOption('#rs-serve-mode', 'full');
      await page.check('#rs-yield');
      const json = JSON.parse(await page.textContent('#settings-json'));
      assert.deepStrictEqual(json, Object.assign({}, RESOURCE_DEFAULTS_EXPECTED, { busy_nice: 5, idle_threads: 2, serve_mode: 'full', yield_when_gpu_busy: true, gpu_busy_min_mb: 512 }));
      assert.strictEqual(await page.textContent('#settings-error'), '');

      // 送信の本文には資源の設定を入れない（配信の許す項目を増やさない。既定の挙動は変えない）
      await page.fill('#input', 'こんにちは');
      await page.click('#send');
      await page.waitForSelector('.msg.bot', { timeout: 10000 });
    });
  } finally { server.close(); }
  const text = bodies.filter((b) => b.kind === 'text');
  assert.strictEqual(text.length, 1);
  assert.deepStrictEqual(Object.keys(text[0]).sort(), ['kind', 'text']);
});

test('U712: 資源の設定を「反映する」で /ops/resource_set に送る。誤りがある間は送らず、404・400・401 を案内する', async () => {
  const sent = [];
  let mode = 'ok';
  const caps = { image_generate: false, image_describe: false, models: [], resource_modes: { ram_free_bytes: 8 * 1073741824, vram_free_bytes: null, cores: 8, alternatives: [] } };
  const { server, port } = await startChat((req, res, body) => sendJson(res, 200, body.kind === 'capabilities' ? caps : { text: 'x' }), (req, res, body) => {
    sent.push({ body, auth: req.headers.authorization || null });
    if (mode === '404') { res.writeHead(404); res.end(); return; }
    if (mode === '401') { sendJson(res, 401, { error: 'auth' }); return; }
    if (mode === '400') { sendJson(res, 400, { error: 'idle_threads は 1 から 1024 の整数で指定してください' }); return; }
    sendJson(res, 200, { modes: body, applied: {}, warnings: mode === 'warn' ? ['GPU の使用を検知できません'] : [] });
  });
  try {
    await withPage(port, async (page) => {
      await page.waitForSelector('#settings:not([hidden])', { timeout: 10000 });
      await page.click('#settings summary');
      assert.match(await page.textContent('label[for="rs-idle-threads"]'), /CPU を譲る/);
      assert.match(await page.textContent('label[for="rs-gpu-mb"]'), /VRAM/);
      assert.match(await page.textContent('#settings'), /RAM からの退避先/);
      // 誤りの値がある間は送らない
      await page.fill('#rs-idle-threads', '0');
      await page.click('#rs-apply');
      assert.match(await page.textContent('#rs-apply-status'), /反映しません/);
      assert.strictEqual(sent.length, 0);
      // 正しい値は全項目を送る（走行中に変えた値だけでなく検査済みの全体）
      await page.fill('#rs-idle-threads', '2');
      await page.click('#rs-apply');
      await page.waitForFunction(() => /反映しました/.test(document.getElementById('rs-apply-status').textContent));
      assert.strictEqual(sent.length, 1);
      assert.deepStrictEqual(sent[0].body, Object.assign({}, RESOURCE_DEFAULTS_EXPECTED, { idle_threads: 2 }));
      assert.strictEqual(sent[0].auth, null);
      // 再度変えると、また送られる（走行中の切替）
      await page.fill('#rs-busy-threads', '4');
      await page.click('#rs-apply');
      await page.waitForFunction(() => document.getElementById('rs-apply-status').textContent === '反映しました。' && true);
      await page.waitForTimeout(100);
      assert.strictEqual(sent.length, 2);
      assert.strictEqual(sent[1].body.busy_threads, 4);
      mode = 'warn';
      await page.click('#rs-apply');
      await page.waitForFunction(() => /検知できません/.test(document.getElementById('rs-apply-status').textContent));
      mode = '404';
      await page.click('#rs-apply');
      await page.waitForFunction(() => /起動時に資源の設定が無い/.test(document.getElementById('rs-apply-status').textContent));
      mode = '400';
      await page.click('#rs-apply');
      await page.waitForFunction(() => /反映できません: idle_threads/.test(document.getElementById('rs-apply-status').textContent));
      mode = '401';
      await page.click('#rs-apply');
      await page.waitForFunction(() => /認証が必要/.test(document.getElementById('rs-apply-status').textContent));
      assert.strictEqual(await page.isVisible('#token-box'), true);
    });
  } finally { server.close(); }
});

test('U515: GET /resources の idle_monitor を表示し、キーが無い従来の応答では何も足さない', async () => {
  const { server, port } = await startChat((req, res) => sendJson(res, 200, {}));
  try {
    const cases = [
      [{ ram_free_bytes: 8589934592, vram_free_bytes: null, alternatives: [], idle_monitor: { running: false } }, 'アイドル監視: 停止中'],
      [{ ram_free_bytes: 8589934592, vram_free_bytes: null, alternatives: [], idle_monitor: { running: true, last: { run: false, reason: 'user_active' } } }, 'アイドル監視: 動作中 停止（user_active）'],
    ];
    for (const [doc, expected] of cases) {
      const browser = await chromium.launch();
      try {
        const page = await browser.newPage();
        await page.route('**/resources', (route) => route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(doc) }));
        await page.goto(`http://127.0.0.1:${port}/`);
        await page.waitForFunction((t) => document.getElementById('resource-text').textContent.includes(t), expected, { timeout: 10000 });
      } finally { await browser.close(); }
    }
    // idle_monitor が無い応答（従来）では、監視の文言を出さない
    const browser = await chromium.launch();
    try {
      const page = await browser.newPage();
      await page.route('**/resources', (route) => route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ ram_free_bytes: 8589934592, vram_free_bytes: null, alternatives: [] }) }));
      await page.goto(`http://127.0.0.1:${port}/`);
      await page.waitForFunction(() => document.getElementById('resource-text').textContent.includes('空き RAM'), null, { timeout: 10000 });
      assert.ok(!(await page.textContent('#resource-text')).includes('アイドル監視'));
    } finally { await browser.close(); }
  } finally { server.close(); }
});
