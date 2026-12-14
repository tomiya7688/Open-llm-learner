// gui/chat/app.js の会話の一件削除と全件削除の確認の試験（U1406）。
// 純粋な関数 withoutAt は、画面の初期化を流さずに vm で取り出して試す。
// 画面の操作（消すボタン・確認の文）は、一時的な静的サーバーとブラウザ（Playwright の Chromium）で試す。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { chromium } = require('playwright');

const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');
const APP_SRC = fs.readFileSync(path.join(CHAT_DIR, 'app.js'), 'utf8');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };

/**
 * {"責務":"何をしても例外にならない偽の DOM の要素を返す（初期化の処理を流すため）","戻り値":"Proxy（関数としても呼べる）"}
 */
function stub() {
  const fn = () => {};
  const p = new Proxy(fn, {
    get(t, k) {
      if (k === Symbol.toPrimitive) { return () => ''; }
      return p;
    },
    set() { return true; },
    apply() { return p; },
  });
  return p;
}

/**
 * {"責務":"app.js を vm で読み、純粋な関数 withoutAt を取り出す","戻り値":"withoutAt 関数","副作用":"なし（ブラウザや通信は使わない）"}
 */
function loadWithoutAt() {
  const sandbox = { module: { exports: {} }, window: stub(), document: stub(), fetch: stub() };
  vm.createContext(sandbox);
  vm.runInContext(APP_SRC, sandbox, { filename: 'app.js' });
  return sandbox.module.exports.withoutAt;
}

const withoutAt = loadWithoutAt();

test('U1406: 中ほどの発言を一件外し、前後の順序を保つ', () => {
  const list = [{ role: 'user', text: 'a' }, { role: 'bot', text: 'b' }, { role: 'user', text: 'c' }];
  assert.deepStrictEqual(withoutAt(list, 1), [{ role: 'user', text: 'a' }, { role: 'user', text: 'c' }]);
});

test('U1406: 先頭と末尾の発言も外せる', () => {
  const list = ['x', 'y', 'z'];
  assert.deepStrictEqual(withoutAt(list, 0), ['y', 'z']);
  assert.deepStrictEqual(withoutAt(list, 2), ['x', 'y']);
});

test('U1406: 一件しか無い時に外すと空の配列になる', () => {
  assert.deepStrictEqual(withoutAt([{ role: 'user', text: 'a' }], 0), []);
});

test('U1406: 範囲外・整数でない位置は、内容を変えずに返す', () => {
  const list = ['x', 'y'];
  for (const idx of [-1, 2, 99, 0.5, NaN, Infinity, '1', null, undefined]) {
    assert.deepStrictEqual(withoutAt(list, idx), ['x', 'y'], `位置 ${String(idx)}`);
  }
  assert.deepStrictEqual(withoutAt([], 0), []);
});

test('U1406: 元の配列は変わらず、戻り値は別の配列になる', () => {
  const list = [{ role: 'user', text: 'a' }, { role: 'bot', text: 'b' }];
  const before = JSON.stringify(list);
  const out = withoutAt(list, 0);
  assert.strictEqual(JSON.stringify(list), before, '元の配列の中身が変わらない');
  assert.strictEqual(list.length, 2, '元の配列の長さが変わらない');
  assert.notStrictEqual(out, list, '戻り値は新しい配列');
  const same = withoutAt(list, 9);
  assert.notStrictEqual(same, list, '範囲外でも戻り値は複製');
});

// ---- 画面の試験 ----

/**
 * {"責務":"gui/chat を配る一時サーバーを起動する（/package は空の機能の応答だけ返す）","戻り値":"{server,port}"}
 */
function startChat() {
  const server = http.createServer((req, res) => {
    if (req.method === 'POST' && req.url === '/package') {
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify({ models: [] }));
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

const HISTORY = [
  { role: 'user', text: 'いち' },
  { role: 'bot', text: 'に' },
  { role: 'user', text: 'さん' },
];

/**
 * {"責務":"履歴を入れた画面をブラウザで開き、試験の処理を行う","引数":{"fn":"(page)=>Promise の試験の処理"},"副作用":"ブラウザを起動して閉じる"}
 */
async function withSeededPage(fn) {
  const { server, port } = await startChat();
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/`);
    await page.evaluate((h) => window.localStorage.setItem('oll.chat.history.v1', JSON.stringify(h)), HISTORY);
    await page.reload();
    await page.waitForSelector('.msg-del', { timeout: 10000 });
    await fn(page);
  } finally {
    await browser.close();
    server.closeAllConnections();
    server.close();
  }
}

/**
 * {"責務":"保存されている履歴を読む","引数":{"page":"画面"},"戻り値":"履歴の配列（Promise）"}
 */
function savedHistory(page) {
  return page.evaluate(() => JSON.parse(window.localStorage.getItem('oll.chat.history.v1')));
}

test('U1406: 消すボタンで、その発言だけが画面と保存から消え、表示の形は変わらない', async () => {
  await withSeededPage(async (page) => {
    assert.strictEqual(await page.locator('.msg-del').count(), 3, '発言ごとに消すボタンが付く');
    assert.strictEqual(await page.textContent('.msg.user >> nth=0'), 'いち', '発言の本文は消すボタンを含まない');
    await page.locator('.msg-del').nth(1).click();
    assert.strictEqual(await page.locator('.msg').count(), 2, '一件だけ消える');
    assert.deepStrictEqual(await page.locator('.msg').allTextContents(), ['いち', 'さん']);
    assert.deepStrictEqual(await savedHistory(page), [{ role: 'user', text: 'いち' }, { role: 'user', text: 'さん' }], '保存し直される');
    assert.match(await page.textContent('#status'), /発言を消しました/);
  });
});

test('U1406: 「履歴を消す」は確認を出し、了承しなければ残る', async () => {
  await withSeededPage(async (page) => {
    let message = '';
    page.once('dialog', (d) => { message = d.message(); d.dismiss(); });
    await page.click('#clear');
    assert.match(message, /会話 3 件を消します/, '件数を含む確認の文');
    assert.strictEqual(await page.locator('.msg').count(), 3, '了承しなければ消えない');
    assert.deepStrictEqual(await savedHistory(page), HISTORY, '保存も変わらない');
  });
});

test('U1406: 「履歴を消す」を了承すると、空にして保存し直す', async () => {
  await withSeededPage(async (page) => {
    page.once('dialog', (d) => d.accept());
    await page.click('#clear');
    assert.strictEqual(await page.locator('.msg').count(), 0);
    assert.deepStrictEqual(await savedHistory(page), []);
  });
});
