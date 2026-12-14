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
 * {"責務":"app.js を vm で読み、純粋な関数を取り出す","戻り値":"module.exports の中身（withoutAt・定型文の関数）","副作用":"なし（ブラウザや通信は使わない）"}
 */
function loadExports() {
  const sandbox = { module: { exports: {} }, window: stub(), document: stub(), fetch: stub() };
  vm.createContext(sandbox);
  vm.runInContext(APP_SRC, sandbox, { filename: 'app.js' });
  return sandbox.module.exports;
}

const EXP = loadExports();
const { withoutAt } = EXP;

// vm の中で作られた配列は別の realm なので、比べる前に通常の配列へ直す（deepStrictEqual の型の比べ方のため）
const plain = (v) => JSON.parse(JSON.stringify(v));
const parseSnippets = (raw) => plain(EXP.parseSnippets(raw));
const addSnippet = (list, name, text) => plain(EXP.addSnippet(list, name, text));
const removeSnippet = (list, name) => plain(EXP.removeSnippet(list, name));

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

// ---- 定型文（U1801）。純粋な関数 parseSnippets・addSnippet・removeSnippet を vm で取り出して試す ----

test('U1801: 壊れた保存値は空の一覧になる', () => {
  for (const raw of [null, undefined, '', '{', 'not json', '{"name":"a","text":"b"}', '"text"', '42', 'null']) {
    assert.deepStrictEqual(parseSnippets(raw), [], `保存値 ${String(raw)}`);
  }
});

test('U1801: 要素のうち名前と本文が空でない文字列のものだけ残す', () => {
  const raw = JSON.stringify([
    { name: 'あ', text: 'いい' },
    { name: 1, text: 'x' },
    { name: 'い', text: null },
    { name: '  ', text: 'x' },
    { name: 'う', text: '' },
    null,
    'str',
    { name: 'え', text: 'お', extra: true },
  ]);
  assert.deepStrictEqual(parseSnippets(raw), [{ name: 'あ', text: 'いい' }, { name: 'え', text: 'お' }]);
});

test('U1801: 一覧は 50 件までに切って読む', () => {
  const raw = JSON.stringify(Array.from({ length: 60 }, (_, i) => ({ name: `n${i}`, text: 't' })));
  const out = parseSnippets(raw);
  assert.strictEqual(out.length, 50);
  assert.strictEqual(out[49].name, 'n49');
});

test('U1801: 追加すると末尾に足し、元の一覧は変えない', () => {
  const list = [{ name: 'a', text: 'x' }];
  const r = addSnippet(list, '  b  ', '本文');
  assert.strictEqual(r.error, null);
  assert.deepStrictEqual(r.list, [{ name: 'a', text: 'x' }, { name: 'b', text: '本文' }]);
  assert.strictEqual(list.length, 1, '元の配列は変わらない');
});

test('U1801: 名前か本文が空なら拒否し、理由を返す', () => {
  for (const [name, text] of [['', 'x'], ['   ', 'x'], [null, 'x'], ['a', ''], ['a', '  \n'], ['a', undefined]]) {
    const r = addSnippet([], name, text);
    assert.strictEqual(typeof r.error, 'string', `名前 ${String(name)} 本文 ${String(text)}`);
    assert.deepStrictEqual(r.list, []);
  }
});

test('U1801: 本文は 4000 文字まで。4001 文字は拒否し、4000 文字は通る', () => {
  assert.strictEqual(addSnippet([], 'ok', 'あ'.repeat(4000)).error, null);
  const over = addSnippet([], 'ng', 'あ'.repeat(4001));
  assert.match(over.error, /4000 文字/);
  assert.deepStrictEqual(over.list, []);
});

test('U1801: 一覧が 50 件のとき、新しい名前は拒否し、同じ名前の置き換えは通る', () => {
  const full = Array.from({ length: 50 }, (_, i) => ({ name: `n${i}`, text: 't' }));
  const reject = addSnippet(full, 'new', 'x');
  assert.match(reject.error, /50 件/);
  assert.strictEqual(reject.list.length, 50);
  const replace = addSnippet(full, 'n3', '更新');
  assert.strictEqual(replace.error, null, '件数の上限に当たっても置き換えは通る');
  assert.strictEqual(replace.list.length, 50);
  assert.deepStrictEqual(replace.list[3], { name: 'n3', text: '更新' });
});

test('U1801: 同じ名前の保存は本文を置き換え、件数は増えず順序も保つ', () => {
  const list = [{ name: 'a', text: '一' }, { name: 'b', text: '二' }];
  const r = addSnippet(list, 'a', '新しい');
  assert.strictEqual(r.error, null);
  assert.deepStrictEqual(r.list, [{ name: 'a', text: '新しい' }, { name: 'b', text: '二' }]);
});

test('U1801: removeSnippet は名前の一件を外し、無い名前では内容を変えない', () => {
  const list = [{ name: 'a', text: '一' }, { name: 'b', text: '二' }, { name: 'c', text: '三' }];
  assert.deepStrictEqual(removeSnippet(list, 'b'), [{ name: 'a', text: '一' }, { name: 'c', text: '三' }]);
  assert.deepStrictEqual(removeSnippet(list, '無い'), list);
  assert.strictEqual(list.length, 3, '元の配列は変わらない');
  assert.deepStrictEqual(removeSnippet([], 'a'), []);
});
