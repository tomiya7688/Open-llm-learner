// gui/agent/app.js の「結果を保存」の試験（W30）。一時的な静的サーバーで gui/agent を配り、/ops/agent_run は固定の結果を返す。
// 確かめること: 結果が無い時はボタンが押せない・結果が出た後は押せる・押すと .txt がダウンロードされ、中身に結果とステップが入る。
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

// {"責務":"gui/agent を配り、/ops/agent_run は固定の結果を返す一時サーバーを起動し、画面を開いておく","副作用":"サーバーとブラウザを起動する"}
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
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ result: { status: 'final', answer: 'done', steps: [
          { kind: 'action', action: { tool: 'ngram_generate' }, observation: 'abc' },
          { kind: 'final', action: 'FINAL done', observation: '' }] } }));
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
  page = await browser.newPage({ acceptDownloads: true });
  await page.goto(`http://127.0.0.1:${server.address().port}/`);
});

// {"責務":"ブラウザを閉じ、サーバーを止める","副作用":"ブラウザとサーバーを終わらせる"}
after(async () => {
  if (browser) await browser.close();
  if (server) server.close();
});

test('W30: 結果を保存ボタンで、結果とステップを書いたテキストがダウンロードされる', async () => {
  // 結果が無い時は押せない
  assert.strictEqual(await page.isDisabled('#a-save'), true, '結果の前に保存ボタンが押せてしまう');

  // 実行して結果を出す
  await page.fill('#a-goal', 'テスト');
  await page.fill('#a-model', 'models/ng');
  await page.click('#a-run');
  await page.waitForFunction(() => !document.getElementById('a-save').disabled);

  // 押すとダウンロードが起きる
  const [download] = await Promise.all([
    page.waitForEvent('download'),
    page.click('#a-save'),
  ]);
  assert.match(download.suggestedFilename(), /^agent-result-\d{8}-\d{6}\.txt$/);
  const text = fs.readFileSync(await download.path(), 'utf8');
  assert.ok(text.includes('完了（2 ステップ）'), '結果の説明が入っていない: ' + text);
  assert.ok(text.includes('[1] action'), 'ステップの番号と種類が入っていない');
  assert.ok(text.includes('観察: abc'), '観察が入っていない');
  assert.ok(text.includes('行動: FINAL done'), '最後の行動が入っていない');
});
