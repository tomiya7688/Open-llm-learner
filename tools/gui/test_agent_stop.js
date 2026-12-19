// gui/agent/app.js の「止める」ボタンの試験（W36）。一時的な静的サーバーで gui/agent を配り、/ops/agent_run は応答しないまま待たせる。
// 確かめること: 実行中だけ止めるボタンが出て押せる・押すと中断の op が送られ「中断」の結果が出る（W41 の仕様）
'use strict';
const { test, before, after } = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const AGENT_DIR = path.join(__dirname, '..', '..', 'gui', 'agent');

let server = null;
let browser = null;
let page = null;
let pendingRuns = []; // 応答を返さずに待たせている agent_run の応答オブジェクト
let runCount = 0; // 受け取った agent_run の数

// {"責務":"gui/agent を配り、/ops/agent_run は応答を返さず待つ一時サーバーを起動し、画面を開いておく","副作用":"サーバーとブラウザを起動する"}
before(async () => {
  server = http.createServer((req, res) => {
    if (req.method === 'POST' && req.url.startsWith('/ops/')) {
      req.resume();
      req.on('end', () => {
        if (req.url === '/ops/agent_tools') {
          res.writeHead(200, { 'Content-Type': 'application/json' });
          res.end(JSON.stringify({ result: { tools: ['ngram_generate'] } }));
          return;
        }
        // agent_interrupt は受け付けて、待たせている agent_run を「中断」の結果で返す（W41 の仕様）
        if (req.url === '/ops/agent_interrupt') {
          res.writeHead(200, { 'Content-Type': 'application/json' });
          res.end(JSON.stringify({ result: { accepted: true } }));
          pendingRuns.splice(0).forEach((r) => {
            r.writeHead(200, { 'Content-Type': 'application/json' });
            r.end(JSON.stringify({ result: { status: 'interrupted', steps: [{ tool: 'ngram_generate', note: '中断' }] } }));
          });
          return;
        }
        // agent_run は応答しないまま待たせる（道具の実行中を模す）
        runCount += 1;
        pendingRuns.push(res);
      });
      return;
    }
    const name = req.url === '/' ? 'index.html' : path.basename(req.url.split('?')[0]);
    const file = path.join(AGENT_DIR, name);
    if (!fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
    res.end(fs.readFileSync(file));
  });
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  browser = await chromium.launch();
  page = await browser.newPage();
  await page.goto(`http://127.0.0.1:${server.address().port}/`);
});

// {"責務":"ブラウザを閉じ、待たせている応答を捨ててサーバーを止める","副作用":"ブラウザとサーバーを終わらせる"}
after(async () => {
  pendingRuns.forEach((res) => { try { res.destroy(); } catch (e) { /* 既に閉じていれば何もしない */ } });
  if (browser) await browser.close();
  if (server) { server.closeAllConnections(); server.close(); }
});

test('W36: 実行中に「止める」を押すと要求が中断され、停止済みが出て、結果は出ない', async () => {
  // 実行の前は止めるボタンが出ていない
  assert.strictEqual(await page.isHidden('#a-stop'), true, '実行の前に止めるボタンが出ている');

  await page.fill('#a-goal', 'テスト');
  await page.fill('#a-model', 'models/ng');
  await page.click('#a-run');

  // 実行中は止めるボタンが出て、押せる
  await page.waitForFunction(() => !document.getElementById('a-stop').hidden);
  await page.waitForFunction(() => !document.getElementById('a-stop').disabled);
  assert.strictEqual(await page.isDisabled('#a-run'), true, '実行中に実行ボタンが押せてしまう');

  // 要求がサーバーに届くまで待ってから止める
  await page.waitForFunction(() => document.getElementById('a-status').textContent.includes('実行しています'));
  for (let i = 0; i < 50 && runCount < 1; i += 1) { await new Promise((r) => setTimeout(r, 50)); }
  assert.strictEqual(runCount, 1, 'agent_run の要求が届いていない');

  await page.click('#a-stop');

  // 中断を送った後、サーバーが「中断」の結果を返す（即時の打ち切りではない）
  await page.waitForFunction(() => /中断/.test(document.getElementById('a-result').textContent));
  assert.match(await page.textContent('#a-result'), /中断/);
  assert.strictEqual(await page.isVisible('#a-stop'), false, '中断の後も止めるボタンが出ている');

  // 止めた後は、再び実行できる（実行ボタンが戻る）
  assert.strictEqual(await page.isDisabled('#a-run'), false, '停止の後に実行ボタンが戻っていない');
});
