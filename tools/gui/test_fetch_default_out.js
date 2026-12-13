// 学習画面の「元モデルの取得」欄で、保存先（out）を空にした時の既定の試験（U962）。
// 確かめること: 送る model_fetch の要求に out の鍵が無いこと（既定の fetched/組織__名前 は Python 側の model_fetch_op が決める）、
// 画面に out の入力欄が無いこと、要求は repo だけを持つこと（token が空の時）。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');
const REPO = 'org/name';

/**
 * {"責務":"gui/learn を配り、/ops/model_fetch の要求を受けて記録する一時サーバーを起動する","引数":{"seen":"受けた model_fetch の本文の配列"},"戻り値":"Promise<{server,port}>"}
 */
function start(seen) {
  const server = http.createServer((req, res) => {
    const json = (status, doc) => { res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' }); res.end(JSON.stringify(doc)); };
    if (req.method === 'POST' && req.url.startsWith('/ops/')) {
      let raw = '';
      req.on('data', (c) => { raw += c; });
      req.on('end', () => {
        const name = req.url.slice(5);
        const body = raw ? JSON.parse(raw) : {};
        if (name === 'model_fetch') {
          seen.push(body);
          return json(200, { out: 'fetched/org__name', files: 1 }); // Python 側の既定の保存先を模した応答
        }
        return json(200, {}); // 画面の読込みの確認（profile_defaults など）は対象外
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
 * {"責務":"学習画面を開き、取得欄に repo を入れて送信し、閉じる","引数":{"port":"ポート","fn":"(page)=>Promise"},"副作用":"ブラウザを起動して閉じる"}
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

test('U962: 保存先（out）の入力欄は画面に無く、空のままでも送る要求に out の鍵が入らない', async () => {
  const seen = [];
  const { server, port } = await start(seen);
  try {
    await withPage(port, async (page) => {
      // out の欄が無ければ、取得の要求に out を入れる経路が無い
      assert.strictEqual(await page.$('#f-out'), null);
      await page.fill('#f-repo', REPO);
      await page.click('#fetch-start');
      await page.waitForFunction(() => document.getElementById('fetch-status').textContent !== '');
    });
    assert.strictEqual(seen.length, 1, '取得の要求は一回だけ送られる');
    assert.strictEqual(Object.prototype.hasOwnProperty.call(seen[0], 'out'), false, 'out の鍵を送らない（既定は Python 側）');
    assert.deepStrictEqual(seen[0], { repo: REPO });
  } finally {
    server.close();
  }
});

test('U962: out を送らない要求は、token が空の時に repo だけを持つ（既定の保存先は要求に含めない）', async () => {
  const seen = [];
  const { server, port } = await start(seen);
  try {
    await withPage(port, async (page) => {
      await page.fill('#f-repo', REPO);
      await page.fill('#f-token', '');
      await page.click('#fetch-start');
      await page.waitForFunction(() => document.getElementById('fetch-status').textContent !== '');
    });
    assert.deepStrictEqual(Object.keys(seen[0]).sort(), ['repo']);
  } finally {
    server.close();
  }
});
