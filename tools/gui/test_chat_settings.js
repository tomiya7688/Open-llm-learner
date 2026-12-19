// チャット画面の会話ごとの指示（system_prompt）と生成設定（temperature・max_new_tokens）（W48）の試験。
// 確かめること:
//  (a) chat_save.js の規則: 範囲外・型違いは捨て、空の指示は送らず、0 の温度は有効、欄の文字列も数として読む、壊れた保存値は既定の空、
//  (b) app.js の要求: 値を入れると次の要求（altBody）に入り、空の時は従来の要求の形と変わらない、
//  (c) 画面（Playwright の Chromium）: 入力した値は再読込後も残り、送信の要求の本文に入る。保存キーは oll.chat.settings.v1 で、
//      発言の保存キー oll.chat.history.v1 は変えない。通信は一時的な静的サーバーと、/package への応答の差し替えだけ。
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
const HTML = fs.readFileSync(path.join(CHAT_DIR, 'index.html'), 'utf8');
const save = require(path.join(CHAT_DIR, 'chat_save.js'));
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const SETTINGS_KEY = 'oll.chat.settings.v1';
const HISTORY_KEY = 'oll.chat.history.v1';

// ---- (a) chat_save.js の規則 ----

test('normalizeSettings: 範囲内の値は残し、指示の前後の空白は除く', () => {
  const s = save.normalizeSettings({ system_prompt: '  簡潔に  ', temperature: 0.7, max_new_tokens: 64 });
  assert.deepStrictEqual(s, { system_prompt: '簡潔に', temperature: 0.7, max_new_tokens: 64 });
});

test('normalizeSettings: 温度は 0 から 2、最大トークンは 1 から 512 の整数だけ残す', () => {
  assert.strictEqual(save.normalizeSettings({ temperature: 0 }).temperature, 0, '0 は有効');
  assert.strictEqual(save.normalizeSettings({ temperature: 2 }).temperature, 2);
  assert.strictEqual(save.normalizeSettings({ temperature: 2.1 }).temperature, null);
  assert.strictEqual(save.normalizeSettings({ temperature: -0.1 }).temperature, null);
  assert.strictEqual(save.normalizeSettings({ max_new_tokens: 512 }).max_new_tokens, 512);
  assert.strictEqual(save.normalizeSettings({ max_new_tokens: 513 }).max_new_tokens, null);
  assert.strictEqual(save.normalizeSettings({ max_new_tokens: 0 }).max_new_tokens, null);
  assert.strictEqual(save.normalizeSettings({ max_new_tokens: 2.5 }).max_new_tokens, null);
});

test('normalizeSettings: 欄の文字列も数として読み、読めない値は捨てる', () => {
  const s = save.normalizeSettings({ temperature: '0.5', max_new_tokens: '100' });
  assert.strictEqual(s.temperature, 0.5);
  assert.strictEqual(s.max_new_tokens, 100);
  const bad = save.normalizeSettings({ temperature: 'abc', max_new_tokens: '', system_prompt: 3 });
  assert.deepStrictEqual(bad, { system_prompt: '', temperature: null, max_new_tokens: null });
  assert.deepStrictEqual(save.normalizeSettings(null), { system_prompt: '', temperature: null, max_new_tokens: null });
});

test('normalizeSettings: 指示は 2000 文字までに切る', () => {
  assert.strictEqual(save.normalizeSettings({ system_prompt: 'あ'.repeat(2500) }).system_prompt.length, 2000);
});

test('settingsToRequest: 空の項目は要求に足さない（空の辞書になる）', () => {
  assert.deepStrictEqual(save.settingsToRequest({ system_prompt: '  ', temperature: '', max_new_tokens: '' }), {});
});

test('settingsToRequest: 入っている項目だけを要求に足す（温度 0 も足す）', () => {
  assert.deepStrictEqual(
    save.settingsToRequest({ system_prompt: '丁寧に', temperature: 0, max_new_tokens: 128 }),
    { system_prompt: '丁寧に', temperature: 0, max_new_tokens: 128 },
  );
});

test('settingsFromJson: 壊れた保存値や空の保存値は既定の空にする', () => {
  const empty = { system_prompt: '', temperature: null, max_new_tokens: null };
  assert.deepStrictEqual(save.settingsFromJson('{壊れた'), empty);
  assert.deepStrictEqual(save.settingsFromJson(null), empty);
  assert.deepStrictEqual(save.settingsFromJson(''), empty);
});

test('settingsFromJson: 保存した形を読み戻せる', () => {
  const text = JSON.stringify({ system_prompt: '短く', temperature: 1.2, max_new_tokens: 200 });
  assert.deepStrictEqual(save.settingsFromJson(text), { system_prompt: '短く', temperature: 1.2, max_new_tokens: 200 });
});

test('保存キーは発言の保存キーと別で、発言の保存キーは変えていない', () => {
  assert.strictEqual(save.SETTINGS_KEY, SETTINGS_KEY);
  assert.notStrictEqual(save.SETTINGS_KEY, HISTORY_KEY);
  assert.ok(APP_SRC.includes(`"${HISTORY_KEY}"`));
});

// ---- (b) app.js の要求 ----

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
 * {"責務":"app.js を vm で読み、純粋な関数を取り出す","戻り値":"module.exports の中身","副作用":"なし"}
 */
function loadExports() {
  // 画面の部品（chat_save.js の関数）と空の localStorage だけは本物を渡し、残りは偽の要素にする
  const fakeStorage = { getItem: () => null, setItem() {}, removeItem() {} };
  const win = new Proxy(stub(), {
    get(t, k) {
      if (k === 'OLLChatSave') { return save; }
      if (k === 'localStorage') { return fakeStorage; }
      return t[k];
    },
  });
  const sandbox = { module: { exports: {} }, window: win, document: stub(), fetch: stub() };
  vm.createContext(sandbox);
  vm.runInContext(APP_SRC, sandbox, { filename: 'app.js' });
  return sandbox.module.exports;
}

const EXP = loadExports();
// vm の中で作られた値は別の realm なので、比べる前に通常の値へ直す
const plain = (v) => JSON.parse(JSON.stringify(v));

test('app.js: 指示と生成設定を入れると、次の要求（altBody）に入る', () => {
  EXP.applyConvRequest({ system_prompt: '簡潔に', temperature: 0.4, max_new_tokens: 96 });
  try {
    assert.deepStrictEqual(plain(EXP.altBody('こんにちは', 1)),
      { kind: 'text', text: 'こんにちは', system_prompt: '簡潔に', temperature: 0.4, max_new_tokens: 96 });
    assert.deepStrictEqual(plain(EXP.altBody('a', 2)),
      { kind: 'text', text: 'a', alternatives: 2, system_prompt: '簡潔に', temperature: 0.4, max_new_tokens: 96 });
  } finally {
    EXP.applyConvRequest({});
  }
});

test('app.js: 値が空の時は従来の要求の形と同じ（余計な項目を足さない）', () => {
  EXP.applyConvRequest({ system_prompt: '  ', temperature: '', max_new_tokens: '' });
  assert.deepStrictEqual(plain(EXP.altBody('こんにちは', 1)), { kind: 'text', text: 'こんにちは' });
});

test('app.js: 範囲外の温度は要求に入らない', () => {
  EXP.applyConvRequest({ temperature: 5, max_new_tokens: 9999 });
  try {
    assert.deepStrictEqual(plain(EXP.altBody('a', 1)), { kind: 'text', text: 'a' });
  } finally {
    EXP.applyConvRequest({});
  }
});

test('index.html: 三つの欄と注意の欄があり、発言の欄（chat-save）の前に置く', () => {
  for (const id of ['conv-settings', 'conv-system', 'conv-temp', 'conv-max', 'conv-settings-status']) {
    assert.ok(HTML.includes(`id="${id}"`), `欄 ${id} がある`);
  }
  assert.ok(HTML.indexOf('id="conv-settings"') < HTML.indexOf('id="chat-save"'));
  assert.ok(HTML.indexOf('/static/chat_save.js') < HTML.indexOf('/static/app.js'), 'chat_save.js は app.js より先に読む');
});

// ---- (c) 画面（Playwright の Chromium） ----

/**
 * {"責務":"gui/chat を配る一時サーバーを起動する（/package は JSON の応答を返す）","戻り値":"{server,port}（Promise）","副作用":"ローカルの待ち受けポートを一つ開く"}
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

/**
 * {"責務":"画面を開き、試験の処理を行う。送信の要求は捕まえて空の返答で返す","引数":{"fn":"(page, sent)=>Promise の試験の処理。sent は捕まえた要求の本文の配列","seed":"開く前に localStorage へ入れる {key, value} の列（省略可）"},"副作用":"ブラウザを起動して閉じる"}
 */
async function withPage(fn, seed = []) {
  const { server, port } = await startChat();
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    const sent = [];
    await page.route('**/package', async (route) => {
      const req = route.request();
      if (req.method() === 'POST') {
        const body = JSON.parse(req.postData() || '{}');
        if (body.kind === 'text') {
          sent.push(body);
          await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ text: '返答' }) });
          return;
        }
      }
      await route.continue();
    });
    await page.goto(`http://127.0.0.1:${port}/`);
    for (const { key, value } of seed) {
      await page.evaluate(([k, v]) => window.localStorage.setItem(k, v), [key, value]);
    }
    await page.reload();
    await page.waitForSelector('#status', { timeout: 10000 });
    // 指示の欄は折りたたみの中にあるので、利用者が開いた状態にする
    await page.evaluate(() => { document.getElementById('conv-settings').open = true; });
    await fn(page, sent);
  } finally {
    await browser.close();
    server.closeAllConnections();
    server.close();
  }
}

test('画面: 入力した指示・温度・最大トークンは再読込後も残り、保存キーは oll.chat.settings.v1', async () => {
  await withPage(async (page) => {
    await page.fill('#conv-system', '簡潔に答える');
    await page.fill('#conv-temp', '0.3');
    await page.fill('#conv-max', '80');
    const stored = await page.evaluate((k) => JSON.parse(window.localStorage.getItem(k)), SETTINGS_KEY);
    assert.deepStrictEqual(stored, { system_prompt: '簡潔に答える', temperature: 0.3, max_new_tokens: 80 });
    await page.reload();
    await page.waitForSelector('#status', { timeout: 10000 });
    assert.strictEqual(await page.inputValue('#conv-system'), '簡潔に答える');
    assert.strictEqual(await page.inputValue('#conv-temp'), '0.3');
    assert.strictEqual(await page.inputValue('#conv-max'), '80');
  });
});

test('画面: 入れた値は次の送信の要求の本文に入る（空の欄は入らない）', async () => {
  await withPage(async (page, sent) => {
    await page.fill('#conv-system', '箇条書きで');
    await page.fill('#conv-temp', '0');
    await page.fill('#input', 'こんにちは');
    await page.press('#input', 'Enter');
    await page.waitForFunction(() => document.querySelectorAll('.msg.bot').length >= 1);
    assert.strictEqual(sent.length, 1, '送信は一回');
    assert.deepStrictEqual(sent[0], { kind: 'text', text: 'こんにちは', system_prompt: '箇条書きで', temperature: 0 });
  });
});

test('画面: 範囲外の温度は送らず、欄の下に注意を出す', async () => {
  await withPage(async (page, sent) => {
    await page.fill('#conv-temp', '9');
    assert.match(await page.textContent('#conv-settings-status'), /温度/);
    await page.fill('#input', 'a');
    await page.press('#input', 'Enter');
    await page.waitForFunction(() => document.querySelectorAll('.msg.bot').length >= 1);
    assert.ok(!('temperature' in sent[0]), '範囲外の温度は要求に入らない');
  });
});

test('画面: 発言の保存キー（oll.chat.history.v1）は指示の入力で変わらない', async () => {
  const seed = [{ key: HISTORY_KEY, value: JSON.stringify([{ role: 'user', text: '残す' }]) }];
  await withPage(async (page) => {
    await page.fill('#conv-system', 'x');
    const list = await page.evaluate((k) => JSON.parse(window.localStorage.getItem(k)), HISTORY_KEY);
    assert.deepStrictEqual(list, [{ role: 'user', text: '残す' }]);
  }, seed);
});

test('画面: 壊れた指示の保存値では空の欄で開き、例外にしない', async () => {
  await withPage(async (page) => {
    assert.strictEqual(await page.inputValue('#conv-system'), '');
    assert.strictEqual(await page.inputValue('#conv-temp'), '');
    assert.strictEqual(await page.locator('#status').count(), 1);
  }, [{ key: SETTINGS_KEY, value: '{壊れた' }]);
});
