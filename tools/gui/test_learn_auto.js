// 学習画面の自動調整（U570）の試験。一時的な静的サーバーで gui/learn を配り、/ops/auto_tune は試験用の応答で受ける。
// 確かめること: 「自動」を選ぶまで欄を出さないこと、送る要求（時間枠は秒・lr は送らない）、結果の日本語の表示と lr 欄への反映、
// 不正な時間枠は送らないこと、取れない時の注記の表示、失敗の表示、資源の値を保存しないこと。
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
 * {"責務":"gui/learn と試験用の /ops/auto_tune を配る一時サーバーを起動する","引数":{"state":"{seen:配列, run:(body,json)=>なし}"},"戻り値":"Promise<{server,port}>"}
 */
function start(state) {
  const server = http.createServer((req, res) => {
    const json = (status, doc) => { res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' }); res.end(JSON.stringify(doc)); };
    if (req.method === 'POST' && req.url.startsWith('/ops/')) {
      let raw = '';
      req.on('data', (c) => { raw += c; });
      req.on('end', () => {
        const name = req.url.slice(5);
        const body = raw ? JSON.parse(raw) : {};
        if (name === 'auto_tune') { state.seen.push(body); return state.run(body, json); }
        json(200, {});
      });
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
 * {"責務":"画面を開いて試験の処理を行い、閉じる","引数":{"port":"ポート","fn":"(page)=>Promise"}}
 */
async function withPage(port, fn) {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/learn/`);
    await fn(page);
  } finally { await browser.close(); }
}

const OK = { result: { best_lr: 0.01, candidates: [0.001, 0.003, 0.01], used_seconds: 12.34, budget_seconds: 300, notes: [], fallback: false } };

test('U570: 「自動」を選ぶまで時間枠の欄は出さず、選ぶと出す', async () => {
  const { server, port } = await start({ seen: [], run: (b, json) => json(200, OK) });
  try {
    await withPage(port, async (page) => {
      assert.strictEqual(await page.isVisible('#auto-box'), false);
      await page.selectOption('#t-lr-mode', 'auto');
      assert.strictEqual(await page.isVisible('#auto-box'), true);
      await page.selectOption('#t-lr-mode', 'manual');
      assert.strictEqual(await page.isVisible('#auto-box'), false);
    });
  } finally { server.close(); }
});

test('U570: 時間枠は秒にして送り、lr は送らない。結果を日本語で表示して lr 欄へ入れる', async () => {
  const state = { seen: [], run: (b, json) => json(200, OK) };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await page.fill('#t-dataset', './d.txt');
      await page.fill('#t-out', './m/');
      await page.selectOption('#t-lr-mode', 'auto');
      await page.fill('#t-auto-min', '5');
      await page.click('#auto-start');
      await page.waitForFunction(() => /最良の学習率/.test(document.getElementById('auto-status').textContent));
      assert.strictEqual(state.seen.length, 1);
      const sent = state.seen[0];
      assert.strictEqual(sent.budget_seconds, 300);
      assert.strictEqual(sent.dataset, './d.txt');
      assert.strictEqual(sent.out_dir, './m/auto-tune');
      assert.ok(!('lr' in sent) && !('resume' in sent), JSON.stringify(sent));
      const text = await page.innerText('#auto-status');
      assert.match(text, /最良の学習率は 0\.01 です（候補 3 個、使った時間 12\.3 秒 \/ 時間枠 300 秒）/);
      assert.strictEqual(await page.inputValue('#t-lr'), '0.01');
      const stored = await page.evaluate(() => JSON.stringify(Object.assign({}, localStorage)));
      assert.ok(!/0\.01|budget|auto/i.test(stored), stored);
    });
  } finally { server.close(); }
});

test('U570: 不正な時間枠・入力は送らず日本語で拒否する', async () => {
  const state = { seen: [], run: (b, json) => json(200, OK) };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await page.fill('#t-dataset', './d.txt');
      await page.fill('#t-out', './m');
      await page.selectOption('#t-lr-mode', 'auto');
      for (const bad of ['0', '-3', 'abc', '', '2000']) {
        await page.fill('#t-auto-min', bad);
        await page.click('#auto-start');
        assert.match(await page.innerText('#auto-status'), /時間枠は 10 秒/);
        assert.strictEqual(await page.getAttribute('#t-auto-min', 'aria-invalid'), 'true');
      }
      await page.fill('#t-auto-min', '5');
      await page.fill('#t-dataset', '');
      await page.click('#auto-start');
      assert.match(await page.innerText('#auto-status'), /dataset/);
      assert.deepStrictEqual(state.seen, []);
    });
  } finally { server.close(); }
});

test('U570: 機器の情報が取れず既定へ戻した旨の注記を表示する', async () => {
  const doc = { result: { best_lr: 0.003, candidates: [0.001, 0.003, 0.01], used_seconds: 1, budget_seconds: 600, fallback: true, notes: ['機器の情報を取得できなかったため、小さい規模の既定の候補に戻しました'] } };
  const { server, port } = await start({ seen: [], run: (b, json) => json(200, doc) });
  try {
    await withPage(port, async (page) => {
      await page.fill('#t-dataset', './d.txt');
      await page.fill('#t-out', './m');
      await page.selectOption('#t-lr-mode', 'auto');
      await page.click('#auto-start');
      await page.waitForFunction(() => /注記/.test(document.getElementById('auto-status').textContent));
      assert.match(await page.innerText('#auto-status'), /小さい規模の既定の候補に戻しました/);
    });
  } finally { server.close(); }
});

test('U570: 失敗は黙らず、日本語の理由を表示し、lr 欄は変えない', async () => {
  const { server, port } = await start({ seen: [], run: (b, json) => json(400, { error: '時間枠が短すぎて、学習率の探索を 1 候補も行えません。時間枠を長くしてください' }) });
  try {
    await withPage(port, async (page) => {
      await page.fill('#t-dataset', './d.txt');
      await page.fill('#t-out', './m');
      await page.selectOption('#t-lr-mode', 'auto');
      await page.click('#auto-start');
      await page.waitForFunction(() => /時間枠が短すぎて/.test(document.getElementById('auto-status').textContent));
      assert.strictEqual(await page.inputValue('#t-lr'), '0.003');
      assert.match(await page.getAttribute('#auto-status', 'class'), /error/);
    });
  } finally { server.close(); }
});
