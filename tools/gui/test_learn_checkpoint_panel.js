// 学習画面のチェックポイントの欄（Z116）の試験。一時サーバーで gui/learn を配り、/ops/checkpoint_status を試験用の応答で受ける。
// 確かめること: 保存先を入れると checkpoint_status が上限つきで呼ばれ、件数・合計容量・上限の文が出る、
// 上限の欄が不正なら何も送らず理由を出す、保存先が空なら送らない、古い応答で新しい表示を上書きしない、文の作り方。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');

// {"責務":"gui/learn と試験用の /ops/checkpoint_status を配る一時サーバーを起動する","引数":{"reply":"(body)=>{status,doc}。checkpoint_status への応答を決める","state":"{seen:[{name,body}]}"},"戻り値":"Promise<{server, port}>"}
function start(reply, state) {
  const server = http.createServer((req, res) => {
    const json = (status, doc) => { res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' }); res.end(JSON.stringify(doc)); };
    if (req.method === 'POST' && req.url.startsWith('/ops/')) {
      let raw = '';
      req.on('data', (c) => { raw += c; });
      req.on('end', () => {
        const name = req.url.slice(5);
        const body = raw ? JSON.parse(raw) : {};
        if (name === 'checkpoint_status') {
          state.seen.push({ name, body });
          const out = reply(body);
          return json(out.status, out.doc);
        }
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

// {"責務":"画面を開き、試験の処理を行って閉じる","引数":{"port":"ポート","fn":"(page)=>Promise"}}
async function withPage(port, fn) {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/learn/`);
    await fn(page);
  } finally { await browser.close(); }
}

// {"責務":"上限の欄がある詳細設定（lora-adv）を開く。欄は折りたたみの中にあるため、入力の前に開く","引数":{"page":"画面"},"副作用":"details の open を真にする"}
async function openAdvanced(page) {
  await page.evaluate(() => { document.getElementById('lora-adv').open = true; });
}

// {"責務":"checkpoint_status の応答（result）を作る","引数":{"r":"result の一部"},"戻り値":"{status, doc}"}
function ok(r) {
  return { status: 200, doc: { result: Object.assign({ out_dir: './models/a', count: 0, total_bytes: 0, max_count: 0, max_bytes: 0, delete: [], over: false }, r) } };
}

test('Z116: 「チェックポイントを数える」を押すと、上限なし（0）で checkpoint_status が呼ばれ、件数と合計容量の文が出る', async () => {
  const state = { seen: [] };
  const { server, port } = await start(() => ok({ count: 2, total_bytes: 3145728 }), state);
  try {
    await withPage(port, async (page) => {
      await page.fill('#t-out', './models/a');
      assert.strictEqual(state.seen.length, 0, '入力だけでは送らない');
      await page.click('#ckpt-refresh');
      await page.waitForFunction(() => /件・合計/.test(document.getElementById('ckpt-status').textContent));
      assert.deepStrictEqual(state.seen.map((s) => s.name), ['checkpoint_status']);
      assert.deepStrictEqual(state.seen[0].body, { out_dir: './models/a', max_count: 0, max_bytes: 0 });
      const text = await page.innerText('#ckpt-status');
      assert.match(text, /チェックポイント: 2 件・合計 3 MB。上限: 件数 なし \/ 容量 なし。上限の内です。/);
    });
  } finally { server.close(); }
});

test('Z116: 上限を入れると max_count・max_bytes で送られ、超えた時は消す候補の数を出す（まだ消さないと明記）', async () => {
  const state = { seen: [] };
  const { server, port } = await start(() => ok({ count: 4, total_bytes: 2097152, max_count: 2, max_bytes: 4096, delete: ['checkpoint-step00000001.pt', 'checkpoint-step00000002.pt'], over: true }), state);
  try {
    await withPage(port, async (page) => {
      await openAdvanced(page);
      await page.fill('#t-out', './models/a');
      await page.fill('#t-ckpt-count', '2');
      await page.fill('#t-ckpt-bytes', '4096');
      await page.click('#ckpt-refresh');
      await page.waitForFunction(() => /消す候補/.test(document.getElementById('ckpt-status').textContent));
      assert.deepStrictEqual(state.seen.map((s) => s.body), [{ out_dir: './models/a', max_count: 2, max_bytes: 4096 }]);
      const text = await page.innerText('#ckpt-status');
      assert.match(text, /件数 2 件 \/ 容量 4096 バイト/);
      assert.match(text, /古い 2 件は消す候補です（まだ消していません）/);
    });
  } finally { server.close(); }
});

test('Z116: 上限の欄が不正（0・文字・負）や保存先が空なら、何も送らず理由（または案内）を出す', async () => {
  const state = { seen: [] };
  const { server, port } = await start(() => ok({}), state);
  try {
    await withPage(port, async (page) => {
      await openAdvanced(page);
      await page.fill('#t-out', './models/a');
      for (const bad of ['0', 'abc', '-3']) {
        await page.fill('#t-ckpt-count', bad);
        await page.click('#ckpt-refresh');
        await page.waitForFunction(() => /max_count は 1 以上/.test(document.getElementById('ckpt-status').textContent));
        assert.strictEqual(await page.getAttribute('#ckpt-status', 'class'), 'status error', bad);
      }
      assert.strictEqual(state.seen.length, 0, '不正な上限では何も送らない');
      await page.fill('#t-ckpt-count', '');
      await page.fill('#t-out', '   ');
      await page.click('#ckpt-refresh');
      await page.waitForFunction(() => /保存先を入れてから/.test(document.getElementById('ckpt-status').textContent));
      assert.strictEqual(state.seen.length, 0, '保存先が空では送らない');
    });
  } finally { server.close(); }
});

test('Z116: 応答が失敗（400）の時は理由を欄に出し、学習の保存先の欄は書き換えない', async () => {
  const state = { seen: [] };
  const { server, port } = await start(() => ({ status: 400, doc: { error: '保存先の誤り' } }), state);
  try {
    await withPage(port, async (page) => {
      await page.fill('#t-out', './models/a');
      await page.click('#ckpt-refresh');
      await page.waitForFunction(() => /取れません/.test(document.getElementById('ckpt-status').textContent));
      assert.strictEqual(await page.getAttribute('#ckpt-status', 'class'), 'status error');
      assert.strictEqual(await page.inputValue('#t-out'), './models/a');
    });
  } finally { server.close(); }
});

test('Z116: 文の作り方と入力の確かめの純粋な関数（上限なし・超過・MB の丸め）', async () => {
  const state = { seen: [] };
  const { server, port } = await start(() => ok({}), state);
  try {
    await withPage(port, async (page) => {
      const v = (x) => page.evaluate((y) => window.LearnApp.validateCkptStatus(y), x);
      const bad = await v({ out_dir: './a', max_count: '0', max_bytes: '' });
      assert.strictEqual(bad.ok, false);
      assert.ok(bad.errors.max_count);
      assert.deepStrictEqual(bad.req, {});
      const good = await v({ out_dir: ' ./a ', max_count: '', max_bytes: '5' });
      assert.deepStrictEqual(good.req, { out_dir: './a', max_count: 0, max_bytes: 5 });
      const t = (r) => page.evaluate((y) => window.LearnApp.ckptStatusText(y), r);
      assert.strictEqual(await t({ count: 0, total_bytes: 0, max_count: 0, max_bytes: 0, delete: [] }),
        'チェックポイント: 0 件・合計 0 MB。上限: 件数 なし / 容量 なし。上限の内です。');
      assert.strictEqual(await t({ count: 1, total_bytes: 1572864, max_count: 1, max_bytes: 0, delete: ['checkpoint.pt'] }),
        'チェックポイント: 1 件・合計 1.5 MB。上限: 件数 1 件 / 容量 なし。上限を超えています。古い 1 件は消す候補です（まだ消していません）。');
    });
  } finally { server.close(); }
});
