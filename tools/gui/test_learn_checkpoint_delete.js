// 学習画面の途中経過（checkpoint.pt）だけの削除（W35）の試験。一時サーバーで /ops/* を試験用に受ける。
// 確かめること: 途中経過を持つ行だけに削除のボタンが出る、確認の取り消しでは何も送らない、了承した時だけ
// artifact_delete_file を path:"checkpoint.pt" と confirm:true で送り、フォルダは残る、空・外への名前は送らない。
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
 * {"責務":"gui/learn と試験用の /ops/* を配る一時サーバーを起動する。途中経過の削除で has_checkpoint を消す","引数":{"state":"{seen:[{name,body}], entries:配列}"},"戻り値":"Promise<{server,port}>"}
 */
function start(state) {
  const server = http.createServer((req, res) => {
    const json = (status, doc) => { res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' }); res.end(JSON.stringify(doc)); };
    if (req.method === 'POST' && req.url.startsWith('/ops/')) {
      let raw = '';
      req.on('data', (c) => { raw += c; });
      req.on('end', () => {
        const name = req.url.slice(5);
        const body = raw ? JSON.parse(raw) : {};
        if (name === 'artifact_list') { state.seen.push({ name, body }); return json(200, { result: { root: body.root, entries: state.entries, truncated: false } }); }
        if (name === 'artifact_delete_file') {
          state.seen.push({ name, body });
          state.entries = state.entries.map((e) => (e.name === body.name ? Object.assign({}, e, { has_checkpoint: false }) : e));
          return json(200, { result: { name: body.name, path: body.path, freed_bytes: 1024 } });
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

const ENTRIES = () => [
  { name: 'm1', kind: 'package', size_bytes: 1536, has_checkpoint: false },
  { name: 'm2', kind: 'checkpoint', size_bytes: 10, has_checkpoint: true },
];

test('W35: 途中経過を持つ行だけに「途中経過を削除」が出る', async () => {
  const state = { seen: [], entries: ENTRIES() };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await page.fill('#f-root', './models');
      await page.click('#files-list');
      await page.waitForSelector('#files-entries li');
      assert.strictEqual((await page.$$('button[aria-label="m2 の途中経過を削除する"]')).length, 1);
      assert.strictEqual((await page.$$('button[aria-label="m1 の途中経過を削除する"]')).length, 0);
    });
  } finally { server.close(); }
});

test('W35: 確認を取り消すと何も送らず、了承した時だけ path:checkpoint.pt と confirm:true で削除し、フォルダは残る', async () => {
  const state = { seen: [], entries: ENTRIES() };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await page.fill('#f-root', './models');
      await page.click('#files-list');
      await page.waitForSelector('#files-entries li');
      const messages = [];
      page.once('dialog', (d) => { messages.push(d.message()); d.dismiss(); });
      await page.click('button[aria-label="m2 の途中経過を削除する"]');
      assert.match(messages[0], /「m2」の途中経過（checkpoint\.pt）だけを削除します/);
      assert.deepStrictEqual(state.seen.map((s) => s.name), ['artifact_list']);
      page.once('dialog', (d) => d.accept());
      await page.click('button[aria-label="m2 の途中経過を削除する"]');
      await page.waitForFunction(() => document.querySelectorAll('#files-entries li').length === 2
        && document.querySelectorAll('button[aria-label="m2 の途中経過を削除する"]').length === 0);
      assert.deepStrictEqual(state.seen.slice(1).map((s) => s.name), ['artifact_delete_file', 'artifact_list']);
      assert.deepStrictEqual(state.seen[1].body, { root: './models', name: 'm2', path: 'checkpoint.pt', confirm: true });
      assert.match(await page.innerText('#files-status'), /「m2」の途中経過を削除しました（1\.0 KB）/);
      assert.deepStrictEqual(await page.$$eval('#files-entries .path', (n) => n.map((x) => x.textContent)), ['m1', 'm2']);
    });
  } finally { server.close(); }
});

test('W35: 空の名前・フォルダの外へ出る名前・確認なしは要求を作らない', async () => {
  const state = { seen: [], entries: [] };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      const check = (v) => page.evaluate((x) => window.LearnApp.validateCheckpointDelete(x), v);
      for (const name of ['', '   ', '..', '.', '../x', 'a/b', '/etc', 'a\\b', 'C:x']) {
        const r = await check({ root: './models', name, confirmed: true });
        assert.strictEqual(r.ok, false, name);
        assert.ok(r.errors.name, name);
        assert.deepStrictEqual(r.req, {});
      }
      const noConfirm = await check({ root: './models', name: 'm2', confirmed: false });
      assert.strictEqual(noConfirm.ok, false);
      assert.deepStrictEqual(noConfirm.req, {});
      const ok = await check({ root: './models', name: 'm2', confirmed: true });
      assert.deepStrictEqual(ok.req, { root: './models', name: 'm2', confirm: true, path: 'checkpoint.pt' });
      assert.deepStrictEqual(state.seen, []);
    });
  } finally { server.close(); }
});
