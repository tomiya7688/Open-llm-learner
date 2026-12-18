// 学習画面の「元モデルの取得」欄の試験（U942 の補完）。一時的な静的サーバーで gui/learn を配り、/ops/model_fetch は試験用の応答で受ける。
// 確かめること: token の入力欄が password であること、送信の後に入力欄が空になること、token を保存（localStorage・sessionStorage・Cookie・URL）しないこと、token が空の時は送らないこと。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');
const TOKEN = 'hf_TOKEN_INPUT_U942_0123';

/**
 * {"責務":"gui/learn を /learn/ 以下で配る一時サーバーを起動する（/ops/<名前> は api に任せる）","引数":{"api":"(req,res,name,body)=>なし"},"戻り値":"Promise<{server,port}>"}
 */
function startLearn(api) {
  const server = http.createServer((req, res) => {
    if (req.method === 'POST' && req.url.startsWith('/ops/')) {
      let raw = '';
      req.on('data', (c) => { raw += c; });
      req.on('end', () => {
        const name = req.url.slice(5);
        if (name === 'profile_defaults' || name === 'preset_list') return sendJson(res, 200, {}); // 画面の読込み時の確認は対象外
        api(req, res, name, raw ? JSON.parse(raw) : {});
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
 * {"責務":"JSON の応答を返す","引数":{"res":"応答","status":"HTTP の状態","doc":"JSON の辞書"}}
 */
function sendJson(res, status, doc) {
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' });
  res.end(JSON.stringify(doc));
}

/**
 * {"責務":"ブラウザで学習画面を開き、処理を行って閉じる","引数":{"port":"ポート","fn":"(page)=>Promise"},"副作用":"ブラウザを起動して閉じる"}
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

/**
 * {"責務":"model_fetch の要求を一件受け、その本文と、応答の後の入力欄の値を試験に返す準備をする","引数":{"page":"学習画面","repo":"モデル名","token":"入力する token（空なら入力しない）"},"戻り値":"{ body, value } — 送信の後の要求の本文と入力欄の値"}
 */
async function submitFetch(page, seen, repo, token) {
  await page.fill('#f-repo', repo);
  if (token !== '') await page.fill('#f-token', token);
  await page.click('#fetch-start');
  // 応答（成功か失敗）が表示されるまで待つ。実行中の文言だけでは終わらない
  await page.waitForFunction(() => { const t = document.getElementById('fetch-status').textContent; return t !== '' && t !== '実行中です…'; });
  const body = seen.length ? seen[seen.length - 1] : null;
  return { body, value: await page.inputValue('#f-token') };
}

test('U942: token の入力欄は password で、保存されない属性を持つ', async () => {
  const { server, port } = await startLearn((req, res) => sendJson(res, 200, {}));
  try {
    await withPage(port, async (page) => {
      assert.strictEqual(await page.getAttribute('#f-token', 'type'), 'password');
      assert.strictEqual(await page.getAttribute('#f-token', 'autocomplete'), 'off');
    });
  } finally { server.close(); }
});

test('U942: 送信の後に token の入力欄は空になる', async () => {
  const seen = [];
  const { server, port } = await startLearn((req, res, name, body) => {
    if (name === 'model_fetch') seen.push(body);
    sendJson(res, 200, { out: 'x', files: 2 });
  });
  try {
    await withPage(port, async (page) => {
      const r = await submitFetch(page, seen, 'org/m', TOKEN);
      assert.strictEqual(r.value, '');
      assert.strictEqual(r.body.token, TOKEN); // 送信の時には値が使われている
    });
  } finally { server.close(); }
});

test('U942: token を localStorage・sessionStorage・Cookie・URL に書かない', async () => {
  const seen = [];
  const { server, port } = await startLearn((req, res, name, body) => {
    if (name === 'model_fetch') seen.push(body);
    sendJson(res, 200, { out: 'x', files: 2 });
  });
  try {
    await withPage(port, async (page) => {
      await submitFetch(page, seen, 'org/m', TOKEN);
      const stored = await page.evaluate(() => {
        const dump = (s) => { const out = []; for (let i = 0; i < s.length; i++) { out.push(s.key(i), s.getItem(s.key(i))); } return out.join('\n'); };
        return [dump(window.localStorage), dump(window.sessionStorage), document.cookie, location.href].join('\n');
      });
      assert.ok(!stored.includes(TOKEN), '保存先・URL に token が含まれないこと');
    });
  } finally { server.close(); }
});

test('U942: token が空の時は送信の引数に token のキーを入れない', async () => {
  const seen = [];
  const { server, port } = await startLearn((req, res, name, body) => {
    if (name === 'model_fetch') seen.push(body);
    sendJson(res, 200, { out: 'x', files: 2 });
  });
  try {
    await withPage(port, async (page) => {
      const r = await submitFetch(page, seen, 'org/m', '');
      assert.ok(r.body, '要求が送られていること');
      assert.strictEqual(r.body.repo, 'org/m');
      assert.ok(!Object.prototype.hasOwnProperty.call(r.body, 'token'), 'token のキーが無いこと');
    });
  } finally { server.close(); }
});

test('U942: token を画面の文字・コンソールに出さない', async () => {
  const seen = [];
  const { server, port } = await startLearn((req, res, name, body) => {
    if (name === 'model_fetch') seen.push(body);
    sendJson(res, 200, { out: 'x', files: 2 });
  });
  try {
    const browser = await chromium.launch();
    try {
      const page = await browser.newPage();
      // コンソールに出た文字（警告・エラーを含む）を集める
      const logs = [];
      page.on('console', (msg) => logs.push(msg.text()));
      page.on('pageerror', (err) => logs.push(String(err)));
      await page.goto(`http://127.0.0.1:${port}/learn/`);
      await submitFetch(page, seen, 'org/m', TOKEN);
      // 画面の文字（入力欄の値を除く表示の文字）に token が無いこと
      const shown = await page.evaluate(() => document.documentElement.textContent + '\n' + document.documentElement.innerHTML);
      assert.ok(!shown.includes(TOKEN), '画面の文字・HTML に token が含まれないこと');
      assert.ok(!logs.join('\n').includes(TOKEN), 'コンソールに token が含まれないこと');
    } finally {
      await browser.close();
    }
  } finally { server.close(); }
});
