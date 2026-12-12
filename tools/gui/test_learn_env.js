// 学習画面の環境導入（U561）の試験。一時サーバーが /ops/env_setup を偽で受ける（実際の導入は動かさない）。
// 確かめること: 計画は confirm なしで mode:plan を送る、確認なしの実行は何も送らない、確認ありで confirm:true と NDJSON の進捗を表示する。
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
 * {"責務":"gui/learn と偽の /ops/env_setup を配る一時サーバーを起動する","引数":{"seen":"受けた本文の配列"},"戻り値":"Promise<{server,port}>"}
 */
function start(seen) {
  const server = http.createServer((req, res) => {
    if (req.method === 'POST' && req.url === '/ops/env_setup') {
      let raw = '';
      req.on('data', (c) => { raw += c; });
      req.on('end', () => {
        const body = JSON.parse(raw || '{}');
        seen.push(body);
        if (body.stream) {
          res.writeHead(200, { 'Content-Type': 'application/x-ndjson; charset=utf-8' });
          res.write(JSON.stringify({ event: { name: 'env_setup', data: { line: '入れています', n: 1 } } }) + '\n');
          res.write(JSON.stringify({ event: { name: 'env_setup', data: { line: '終わりました', n: 2 } } }) + '\n');
          res.end(JSON.stringify({ done: true, result: { mode: 'run', exit_code: 0, ok: true, line_count: 2 } }) + '\n');
          return;
        }
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ result: { mode: 'plan', exit_code: 0, lines: ['種類: cpu', '実行: pip install torch'], truncated: false } }));
      });
      return;
    }
    if (req.method === 'POST') { res.writeHead(200, { 'Content-Type': 'application/json' }); res.end('{}'); return; }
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
 * {"責務":"画面を開き、試験の処理を行って閉じる","引数":{"port":"ポート","fn":"(page)=>Promise"}}
 */
async function withPage(port, fn) {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/learn/`);
    await fn(page);
  } finally { await browser.close(); }
}

test('U561: 計画は確認なしで mode:plan だけを送り、出力を表示する', async () => {
  const seen = [];
  const { server, port } = await start(seen);
  try {
    await withPage(port, async (page) => {
      await page.click('#envsetup-plan');
      await page.waitForFunction(() => document.getElementById('envsetup-out').textContent.includes('pip install torch'));
      assert.deepStrictEqual(seen, [{ mode: 'plan' }]);
      assert.match(await page.innerText('#envsetup-status'), /何も入れていません/);
    });
  } finally { server.close(); }
});

test('U561: 確認なしの実行は何も送らない', async () => {
  const seen = [];
  const { server, port } = await start(seen);
  try {
    await withPage(port, async (page) => {
      await page.click('#envsetup-run');
      assert.match(await page.innerText('#envsetup-status'), /確認なしでは実行しません/);
      assert.deepStrictEqual(seen, []);
    });
  } finally { server.close(); }
});

test('U561: 確認ありの実行は confirm:true と stream で送り、進捗を順に表示する', async () => {
  const seen = [];
  const { server, port } = await start(seen);
  try {
    await withPage(port, async (page) => {
      await page.check('#envsetup-force');
      await page.check('#envsetup-confirm');
      await page.click('#envsetup-run');
      await page.waitForFunction(() => document.getElementById('envsetup-status').textContent.includes('終わりました'));
      assert.deepStrictEqual(seen, [{ stream: true, mode: 'run', force: true, confirm: true }]);
      assert.strictEqual((await page.innerText('#envsetup-out')).trim(), '入れています\n終わりました');
    });
  } finally { server.close(); }
});

test('U561: validateEnvSetup は run の確認が真（true）でなければ要求を作らない', async () => {
  const seen = [];
  const { server, port } = await start(seen);
  try {
    await withPage(port, async (page) => {
      const r = await page.evaluate(() => [
        window.LearnApp.validateEnvSetup({ mode: 'run', confirmed: 'true' }).ok,
        window.LearnApp.validateEnvSetup({ mode: 'run', confirmed: true }).req,
        window.LearnApp.validateEnvSetup({ mode: 'sh -c' }).ok,
      ]);
      assert.deepStrictEqual(r, [false, { mode: 'run', confirm: true }, false]);
    });
  } finally { server.close(); }
});
