// 学習画面の成果物フォルダの探索・削除（U553）と LoRA・チェックポイントの詳細設定（U554）の試験。一時サーバーで /ops/* を試験用に受ける。
// 確かめること: 一覧の表示、確認の取り消しで何も送らない、確認後だけ confirm:true で削除、空・外への名前は送らない、詳細設定は既定で折りたたみ・誤りは aria-invalid で JSON に入れない。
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
 * {"責務":"gui/learn と試験用の /ops/* を配る一時サーバーを起動する","引数":{"state":"{seen:[{name,body}], entries:配列}"},"戻り値":"Promise<{server,port}>"}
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
        if (name === 'artifact_delete') {
          state.seen.push({ name, body });
          state.entries = state.entries.filter((e) => e.name !== body.name);
          return json(200, { result: { deleted: body.name, freed_bytes: 2048 } });
        }
        if (name === 'train') { state.seen.push({ name, body }); return json(200, { result: { perplexity: 1.5 } }); }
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

test('U553: 置き場を指定して一覧を出し、空の置き場は送らない', async () => {
  const state = { seen: [], entries: ENTRIES() };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await page.click('#files-list');
      assert.match(await page.innerText('#files-status'), /置き場のフォルダを指定/);
      assert.strictEqual(await page.getAttribute('#f-root', 'aria-invalid'), 'true');
      assert.deepStrictEqual(state.seen, []);
      await page.fill('#f-root', './models');
      await page.click('#files-list');
      await page.waitForSelector('#files-entries li');
      assert.deepStrictEqual(state.seen, [{ name: 'artifact_list', body: { root: './models' } }]);
      assert.deepStrictEqual(await page.$$eval('#files-entries .path', (n) => n.map((x) => x.textContent)), ['m1', 'm2']);
      assert.match(await page.innerText('#files-entries li'), /種類: package \/ 大きさ: 1\.5 KB/);
      assert.strictEqual(await page.getAttribute('#f-root', 'aria-invalid'), null);
    });
  } finally { server.close(); }
});

test('U553: 確認を取り消すと何も送らず、了承した時だけ confirm:true で削除して一覧を読み直す', async () => {
  const state = { seen: [], entries: ENTRIES() };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await page.fill('#f-root', './models');
      await page.click('#files-list');
      await page.waitForSelector('#files-entries li');
      const messages = [];
      page.once('dialog', (d) => { messages.push(d.message()); d.dismiss(); });
      await page.click('button[aria-label="m1 を削除"]');
      assert.match(messages[0], /「m1」を削除します/);
      assert.match(await page.innerText('#files-status'), /確認が取れていない/);
      assert.deepStrictEqual(state.seen.map((s) => s.name), ['artifact_list']);
      page.once('dialog', (d) => d.accept());
      await page.click('button[aria-label="m1 を削除"]');
      await page.waitForFunction(() => document.querySelectorAll('#files-entries li').length === 1);
      assert.deepStrictEqual(state.seen.slice(1).map((s) => s.name), ['artifact_delete', 'artifact_list']);
      assert.deepStrictEqual(state.seen[1].body, { root: './models', name: 'm1', confirm: true });
      assert.match(await page.innerText('#files-status'), /「m1」を削除しました（2\.0 KB）/);
    });
  } finally { server.close(); }
});

test('U553: 空の名前・フォルダの外へ出る名前・確認なしは要求を作らない', async () => {
  const state = { seen: [], entries: [] };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      const check = (v) => page.evaluate((x) => window.LearnApp.validateFilesDelete(x), v);
      for (const name of ['', '   ', '..', '.', '../x', 'a/b', '/etc', 'a\\b', 'C:x']) {
        const r = await check({ root: './models', name, confirmed: true });
        assert.strictEqual(r.ok, false, name);
        assert.ok(r.errors.name, name);
        assert.deepStrictEqual(r.req, {});
      }
      assert.strictEqual((await check({ root: '', name: 'm1', confirmed: true })).ok, false);
      const noConfirm = await check({ root: './models', name: 'm1', confirmed: false });
      assert.strictEqual(noConfirm.ok, false);
      assert.ok(noConfirm.errors.confirm);
      assert.strictEqual((await check({ root: './models', name: 'm1' })).ok, false);
      const okr = await check({ root: ' ./models ', name: ' m1 ', confirmed: true });
      assert.deepStrictEqual(okr.req, { root: './models', name: 'm1', confirm: true });
      assert.deepStrictEqual(state.seen, []);
    });
  } finally { server.close(); }
});

test('U554: LoRA・チェックポイントの設定は既定で折りたたまれ、既定の値は要求に入れない', async () => {
  const state = { seen: [], entries: [] };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      assert.strictEqual(await page.$eval('#lora-adv', (d) => d.open), false);
      await page.fill('#t-dataset', './d.txt');
      await page.fill('#t-out', './o');
      await page.click('#train-start');
      await page.waitForFunction(() => /学習が終わりました/.test(document.getElementById('train-status').textContent));
      const body = state.seen.find((s) => s.name === 'train').body;
      for (const k of ['lora_rank', 'lora_target', 'checkpoint_every', 'checkpoint_keep_last']) assert.ok(!(k in body), k);
    });
  } finally { server.close(); }
});

test('U554: 設定した値は送り、誤りは aria-invalid で示して JSON に入れず、折りたたみを開く', async () => {
  const state = { seen: [], entries: [] };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await page.fill('#t-dataset', './d.txt');
      await page.fill('#t-out', './o');
      // 折りたたんだまま値を入れ、誤りの時に自動で開くことを確かめる
      await page.evaluate(() => { document.getElementById('t-lora-rank').value = '99999'; document.getElementById('t-ckpt-every').value = '-1'; document.getElementById('t-ckpt-keep').value = '0'; });
      assert.strictEqual(await page.$eval('#lora-adv', (d) => d.open), false);
      await page.click('#train-start');
      assert.strictEqual(await page.$eval('#lora-adv', (d) => d.open), true);
      for (const id of ['t-lora-rank', 't-ckpt-every', 't-ckpt-keep']) assert.strictEqual(await page.getAttribute('#' + id, 'aria-invalid'), 'true', id);
      assert.match(await page.innerText('#train-status'), /lora_rank は d_model（64）以下/);
      assert.deepStrictEqual(state.seen, []);
      await page.fill('#t-lora-rank', '4');
      await page.selectOption('#t-lora-target', 'all');
      await page.fill('#t-ckpt-every', '50');
      await page.fill('#t-ckpt-keep', '2');
      await page.click('#train-start');
      await page.waitForFunction(() => /学習が終わりました/.test(document.getElementById('train-status').textContent));
      const body = state.seen.find((s) => s.name === 'train').body;
      assert.deepStrictEqual([body.lora_rank, body.lora_target, body.checkpoint_every, body.checkpoint_keep_last], [4, 'all', 50, 2]);
      assert.strictEqual(await page.getAttribute('#t-lora-rank', 'aria-invalid'), null);
    });
  } finally { server.close(); }
});

test('U554: lora_target が all は transformer 以外で拒否する・小数や文字は拒否する', async () => {
  const state = { seen: [], entries: [] };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      const base = { dataset: 'd', out_dir: 'o', arch: 'lstm', steps: '10', batch_size: '4', lr: '0.01', seed: '0', valid_fraction: '0.1', d_model: '64', n_layer: '2', n_head: '4', context: '64', device: 'cpu', precision: 'fp32' };
      const v = (extra) => page.evaluate((x) => window.LearnApp.validateTrain(x), Object.assign({}, base, extra));
      assert.ok((await v({ lora_target: 'all' })).errors.lora_target);
      assert.strictEqual((await v({ lora_target: 'head', lora_rank: '4' })).ok, true);
      assert.ok((await v({ lora_rank: '1.5' })).errors.lora_rank);
      assert.ok((await v({ lora_rank: 'abc' })).errors.lora_rank);
      assert.ok((await v({ checkpoint_keep_last: '' })).errors.checkpoint_keep_last);
      assert.ok((await v({ lora_target: 'x' })).errors.lora_target);
      assert.strictEqual((await v({})).ok, true);
    });
  } finally { server.close(); }
});
