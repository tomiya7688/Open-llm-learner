// gui/learn/app.js の試験（U397）。一時的な静的サーバーで gui/learn を配り、/ops/* は試験用の応答で受ける。
// 確かめること: 学習の開始・評価・成果物の一覧の要素があること、不正な値を送らないこと、トークンを保存しないこと。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');

/**
 * {"責務":"gui/learn を /learn/ 以下で配る一時サーバーを起動する（/ops/<名前> は api に任せる）","引数":{"api":"(req,res,name,body)=>なし"},"戻り値":"Promise<{server,port}>"}
 */
function startLearn(api) {
  const server = http.createServer((req, res) => {
    if (req.method === 'POST' && req.url.startsWith('/ops/')) {
      let raw = '';
      req.on('data', (c) => { raw += c; });
      req.on('end', () => api(req, res, req.url.slice(5), raw ? JSON.parse(raw) : {}));
      return;
    }
    let name = null;
    if (req.url === '/learn' || req.url === '/learn/') name = 'index.html';
    else if (req.url.startsWith('/learn/static/')) name = path.basename(req.url.split('?')[0]);
    const file = name && path.join(LEARN_DIR, name);
    if (!file || !fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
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
 * {"責務":"ブラウザで学習画面を開き、試験の処理を行って閉じる","引数":{"port":"ポート","fn":"(page)=>Promise"},"副作用":"ブラウザを起動して閉じる"}
 */
async function withPage(port, fn) {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/learn/`);
    await fn(page);
  } finally {
    await browser.close();
  }
}

test('U397: 学習の開始・評価・成果物の一覧の要素がある', async () => {
  const { server, port } = await startLearn((req, res) => sendJson(res, 200, {}));
  try {
    await withPage(port, async (page) => {
      for (const id of ['train-start', 'eval-start', 'artifacts', 't-dataset', 't-out', 'e-model']) {
        assert.strictEqual(await page.locator('#' + id).count(), 1, id);
      }
      assert.strictEqual(await page.locator('#train-start').innerText(), '学習を開始');
    });
  } finally { server.close(); }
});

test('U397: 不正な値は送らない（steps が 0・lr が 1・d_model が n_head で割れない）', async () => {
  const seen = [];
  const { server, port } = await startLearn((req, res, name, body) => { seen.push(name); sendJson(res, 200, {}); });
  try {
    await withPage(port, async (page) => {
      await page.fill('#t-dataset', 'd.txt');
      await page.fill('#t-out', 'out');
      for (const [id, bad] of [['t-steps', '0'], ['t-lr', '1'], ['t-seed', '-1'], ['t-valid', '0.5'], ['t-batch', 'abc'], ['t-context', '2048']]) {
        const old = await page.inputValue('#' + id);
        await page.fill('#' + id, bad);
        await page.click('#train-start');
        assert.strictEqual(await page.getAttribute('#' + id, 'aria-invalid'), 'true', id);
        await page.fill('#' + id, old);
      }
      await page.fill('#t-dmodel', '30');
      await page.click('#train-start');
      assert.strictEqual(await page.getAttribute('#t-dmodel', 'aria-invalid'), 'true');
      await page.fill('#t-dmodel', '64');
      await page.fill('#e-dataset', 'v.txt'); // 評価は model_dir が空
      await page.click('#eval-start');
      assert.strictEqual(await page.getAttribute('#e-model', 'aria-invalid'), 'true');
      assert.deepStrictEqual(seen, []);
    });
  } finally { server.close(); }
});

test('U397: 正しい学習は train を送り、成果物の一覧に入り、評価に使える。トークンは保存しない', async () => {
  const seen = [];
  const { server, port } = await startLearn((req, res, name, body) => {
    seen.push({ name, body, auth: req.headers.authorization || null });
    if (!req.headers.authorization) return sendJson(res, 401, { error: 'unauthorized' });
    if (name === 'train') return sendJson(res, 200, { result: { perplexity: 3.5 }, events: [] });
    return sendJson(res, 200, { result: { loss: 1.2, perplexity: 3.32, tokens: 100 }, events: [] });
  });
  try {
    await withPage(port, async (page) => {
      await page.fill('#t-dataset', 'data.txt');
      await page.fill('#t-out', 'models/m1');
      await page.click('#train-start');
      await page.waitForSelector('#token-box:not([hidden])');
      await page.fill('#token-input', 'learn-secret-token-1234');
      await page.click('#token-set');
      await page.click('#train-start');
      await page.waitForFunction(() => document.getElementById('artifacts').children.length === 1);
      const ok = seen[seen.length - 1];
      assert.strictEqual(ok.name, 'train');
      assert.strictEqual(ok.auth, 'Bearer learn-secret-token-1234');
      assert.strictEqual(ok.body.steps, 200);
      assert.strictEqual(ok.body.lr, 0.003);
      assert.strictEqual(ok.body.out_dir, 'models/m1');
      await page.click('#artifacts button:has-text("評価に使う")');
      assert.strictEqual(await page.inputValue('#e-model'), 'models/m1');
      await page.fill('#e-dataset', 'v.txt');
      await page.click('#eval-start');
      await page.waitForFunction(() => /perplexity/.test(document.getElementById('eval-status').textContent));
      assert.strictEqual(seen[seen.length - 1].name, 'evaluate');
      const stored = await page.evaluate(() => JSON.stringify(Object.assign({}, localStorage)) + JSON.stringify(Object.assign({}, sessionStorage)));
      assert.ok(!stored.includes('learn-secret-token-1234'));
    });
  } finally { server.close(); }
});

test('U478: 学習の進捗を NDJSON で一行ずつ受け、進捗の欄に表示する。stream: true を送る', async () => {
  const seen = [];
  const { server, port } = await startLearn((req, res, name, body) => {
    seen.push({ name, body });
    res.writeHead(200, { 'Content-Type': 'application/x-ndjson; charset=utf-8' });
    res.write(JSON.stringify({ event: { name: 'step', data: { step: 1 } } }) + '\n');
    setTimeout(() => {
      res.write(JSON.stringify({ event: { name: 'step', data: { step: 2 } } }) + '\n');
      res.end(JSON.stringify({ done: true, result: { perplexity: 2.5 } }) + '\n');
    }, 50);
  });
  try {
    await withPage(port, async (page) => {
      await page.fill('#t-dataset', 'data.txt');
      await page.fill('#t-out', 'models/m2');
      await page.click('#train-start');
      await page.waitForFunction(() => /perplexity 2.5/.test(document.getElementById('train-status').textContent));
      const lines = await page.$$eval('#train-progress li', (els) => els.map((e) => e.textContent));
      assert.deepStrictEqual(lines, ['step {"step":1}', 'step {"step":2}']);
      assert.strictEqual(seen[0].name, 'train');
      assert.strictEqual(seen[0].body.stream, true);
    });
  } finally { server.close(); }
});

test('U478: 進捗の途中の error の行は状態に出し、成果物の一覧には入れない', async () => {
  const { server, port } = await startLearn((req, res) => {
    res.writeHead(200, { 'Content-Type': 'application/x-ndjson; charset=utf-8' });
    res.write(JSON.stringify({ event: { name: 'step', data: { step: 1 } } }) + '\n');
    res.end(JSON.stringify({ error: 'RuntimeError: 失敗' }) + '\n');
  });
  try {
    await withPage(port, async (page) => {
      await page.fill('#t-dataset', 'data.txt');
      await page.fill('#t-out', 'models/m3');
      await page.click('#train-start');
      await page.waitForFunction(() => /RuntimeError/.test(document.getElementById('train-status').textContent));
      assert.strictEqual(await page.locator('#train-progress li').count(), 1);
      assert.strictEqual(await page.locator('#artifacts li').count(), 0);
    });
  } finally { server.close(); }
});
