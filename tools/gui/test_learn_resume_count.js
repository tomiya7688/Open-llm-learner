// 学習画面の再開前の途中経過の件数（W40）の試験。一時サーバーで /ops/artifact_list を試験用に受ける。
// 確かめること: 一覧の途中経過の件数が再開の前に出る（1 件以上は「途中経過 N 件あります」）、0 件は「途中経過はありません」で再開の選択を押せなくする、置き場が不正な時は件数の文を消して選べる状態に戻す。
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
 * {"責務":"gui/learn と試験用の /ops/artifact_list を配る一時サーバーを起動する","引数":{"state":"{seen:[{name,body}], entries:配列}"},"戻り値":"Promise<{server,port}>"}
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

const WITH_CKPT = () => [
  { name: 'm1', kind: 'package', size_bytes: 1536, has_checkpoint: false },
  { name: 'm2', kind: 'checkpoint', size_bytes: 10, has_checkpoint: true },
  { name: 'm3', kind: 'checkpoint', size_bytes: 20, has_checkpoint: true },
];

const NO_CKPT = () => [
  { name: 'm1', kind: 'package', size_bytes: 1536, has_checkpoint: false },
];

test('W40: 途中経過の件数を再開の前に出し、件数が 0 の時は再開を選べないようにする', async () => {
  const state = { seen: [], entries: WITH_CKPT() };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      // 一覧を取る前は件数の文が無く、再開は選べる
      assert.strictEqual((await page.innerText('#resume-count')).trim(), '');
      assert.strictEqual(await page.isDisabled('#t-resume'), false);

      // 途中経過が 2 件ある一覧
      await page.fill('#f-root', './models');
      await page.click('#files-list');
      await page.waitForSelector('#files-entries li');
      assert.strictEqual((await page.innerText('#resume-count')).trim(), '途中経過 2 件あります');
      assert.strictEqual(await page.isDisabled('#t-resume'), false);

      // 途中経過が無い一覧に替えると 0 件の文になり、再開は押せず外れる
      await page.evaluate(() => { document.getElementById('t-resume').checked = true; }); // 表示の外にある欄なので直接選ぶ
      state.entries = NO_CKPT();
      await page.click('#files-list');
      await page.waitForFunction(() => document.querySelectorAll('#files-entries li').length === 1);
      assert.strictEqual((await page.innerText('#resume-count')).trim(), '途中経過はありません');
      assert.strictEqual(await page.isDisabled('#t-resume'), true);
      assert.strictEqual(await page.isChecked('#t-resume'), false);
      assert.strictEqual(await page.$$eval('#files-entries button', (b) => b.filter((x) => x.textContent === 'この途中経過から再開').length), 0);
    });
  } finally { server.close(); }
});

test('W40: 置き場が不正な時は件数の文を消し、再開を選べる状態に戻す', async () => {
  const state = { seen: [], entries: NO_CKPT() };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await page.fill('#f-root', './models');
      await page.click('#files-list');
      await page.waitForSelector('#files-entries li');
      assert.strictEqual(await page.isDisabled('#t-resume'), true);

      // 置き場を空にして一覧を押すと、送らず、件数の文を消して再開を選べるようにする
      await page.fill('#f-root', '');
      await page.click('#files-list');
      await page.waitForFunction(() => document.getElementById('f-root').getAttribute('aria-invalid') === 'true');
      assert.strictEqual((await page.innerText('#resume-count')).trim(), '');
      assert.strictEqual(await page.isDisabled('#t-resume'), false);
      assert.strictEqual(state.seen.length, 1);
    });
  } finally { server.close(); }
});
