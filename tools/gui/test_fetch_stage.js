// 元モデルの取得の段階の表示（W37）の試験。gui/learn/fetch_stage.js と、学習画面の取得欄（app.js）を確かめる。
// 確かめること: (a) 段階の文（開始・完了・失敗）が純粋関数で正しく出る、(b) 画面で開始の文が出てから、完了の文に変わる、
// (c) 失敗の時は失敗の文が出る、(d) 入力した token の値は、画面のどの段階の文にも出ない。
// ループバックの一時サーバーだけを使い、外部の通信はしない。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const { fetchStageText } = require('../../gui/learn/fetch_stage.js');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');
const REPO = 'org/name';
const TOKEN = 'hf_TESTTOKEN_0000000000';

test('fetchStageText: 開始・完了・失敗の文を作る', () => {
  assert.match(fetchStageText('start'), /^取得を開始しました/);
  assert.strictEqual(fetchStageText('done', { files: 3 }), '取得が完了しました（ファイル 3 個）');
  assert.strictEqual(fetchStageText('done', { files: 2.9 }), '取得が完了しました（ファイル 2 個）');
  assert.strictEqual(fetchStageText('done', {}), '取得が完了しました');
  assert.strictEqual(fetchStageText('failed', { reason: ' 接続できません ' }), '取得に失敗しました: 接続できません');
  assert.strictEqual(fetchStageText('failed', { reason: '' }), '取得に失敗しました');
  assert.match(fetchStageText('unknown-stage'), /不明/);
  assert.match(fetchStageText(), /不明/);
});

/**
 * {"責務":"gui/learn を配り、/ops/model_fetch への応答を responder に任せる一時サーバーを起動する","引数":{"seen":"受けた model_fetch の本文の配列","responder":"(res)=>なし。応答の送り方を決める（後で呼んでもよい）"},"戻り値":"Promise<{server,port}>"}
 */
function start(seen, responder) {
  const server = http.createServer((req, res) => {
    if (req.method === 'POST' && req.url === '/ops/model_fetch') {
      let raw = '';
      req.on('data', (c) => { raw += c; });
      req.on('end', () => { seen.push(JSON.parse(raw)); responder(res); });
      return;
    }
    if (req.method === 'POST' && req.url.startsWith('/ops/')) {
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end('{}');
      return;
    }
    const name = req.url === '/learn' || req.url === '/learn/' ? 'index.html'
      : req.url.startsWith('/learn/static/') ? path.basename(req.url.split('?')[0]) : null;
    const file = name && path.join(LEARN_DIR, name);
    if (!file || !fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
    res.end(fs.readFileSync(file));
  });
  return new Promise((resolve) => server.listen(0, '127.0.0.1', () => resolve({ server, port: server.address().port })));
}

/**
 * {"責務":"学習画面で取得欄に repo と token を入れて送信し、取得欄の文を読めるようにする","引数":{"port":"ポート","fn":"(page)=>Promise"},"副作用":"ブラウザを起動して閉じる"}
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

test('W37: 送信の間は開始の文が出て、完了で完了の文に変わる。token の値は出ない', async () => {
  const seen = [];
  let release = null;
  const { server, port } = await start(seen, (res) => {
    release = () => {
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify({ out: 'fetched/org__name', files: 2 }));
    };
  });
  try {
    await withPage(port, async (page) => {
      await page.fill('#f-repo', REPO);
      await page.fill('#f-token', TOKEN);
      await page.click('#fetch-start');
      await page.waitForFunction(() => document.getElementById('fetch-status').textContent.indexOf('取得を開始しました') === 0);
      const during = await page.textContent('#fetch-status');
      assert.ok(!during.includes(TOKEN), '開始の段階の文に token の値を出さない');
      release();
      await page.waitForFunction(() => document.getElementById('fetch-status').textContent === '取得が完了しました（ファイル 2 個）');
      assert.ok(!(await page.content()).includes(TOKEN), 'ページのどこにも token の値を出さない');
    });
    assert.strictEqual(seen.length, 1, '取得の要求は一回だけ送られる');
    assert.strictEqual(seen[0].token, TOKEN, '要求には token を入れて送る（保存はしない）');
  } finally {
    server.close();
  }
});

test('W37: 失敗の時は失敗の文が出て、token の値は出ない', async () => {
  const seen = [];
  const { server, port } = await start(seen, (res) => {
    res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
    res.end(JSON.stringify({ error: '取得できません: 認証に失敗しました' }));
  });
  try {
    await withPage(port, async (page) => {
      await page.fill('#f-repo', REPO);
      await page.fill('#f-token', TOKEN);
      await page.click('#fetch-start');
      await page.waitForFunction(() => document.getElementById('fetch-status').textContent.indexOf('取得できません') >= 0);
      const text = await page.textContent('#fetch-status');
      assert.strictEqual(text, '取得できません: 認証に失敗しました');
      assert.ok(!(await page.content()).includes(TOKEN), '失敗の段階でも token の値を出さない');
    });
  } finally {
    server.close();
  }
});
