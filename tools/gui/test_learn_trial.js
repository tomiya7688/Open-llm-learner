// 学習画面の試し打ち（U562）の試験。一時的な静的サーバーで gui/learn を配り、/ops/package_run は試験用の応答で受ける。
// 確かめること: 成果物が無い時の案内、選択欄が保存済みの一覧から作られること、送る要求、長さ・文脈の日本語の拒否、失敗の表示、評価機の規則。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const { ruleLearnTrial } = require('./evaluate');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');

/**
 * {"責務":"gui/learn と試験用の /ops/* を配る一時サーバーを起動する","引数":{"state":"{seen:配列, run:(body,json)=>なし}"},"戻り値":"Promise<{server,port}>"}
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
        if (name === 'package_run') { state.seen.push(body); return state.run(body, json); }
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
 * {"責務":"成果物の一覧を localStorage に入れてから画面を開き、試験の処理を行って閉じる","引数":{"port":"ポート","list":"保存先の配列","fn":"(page)=>Promise"}}
 */
async function withPage(port, list, fn) {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.addInitScript((l) => { if (!sessionStorage.getItem('seeded')) { localStorage.setItem('oll-learn-artifacts', JSON.stringify(l)); sessionStorage.setItem('seeded', '1'); } }, list);
    await page.goto(`http://127.0.0.1:${port}/learn/`);
    await fn(page);
  } finally { await browser.close(); }
}

test('U562: 成果物が無い時は案内を出し、入力欄は出さない', async () => {
  const state = { seen: [], run: (b, json) => json(200, {}) };
  const { server, port } = await start(state);
  try {
    await withPage(port, [], async (page) => {
      assert.strictEqual(await page.isVisible('#trial-empty'), true);
      assert.match(await page.innerText('#trial-empty'), /試せる成果物がまだありません/);
      assert.strictEqual(await page.isVisible('#trial-text'), false);
    });
  } finally { server.close(); }
});

test('U562: 一覧から成果物を選び、package_run へ text 指定で送り、続きを出す。トークンは保存しない', async () => {
  const state = { seen: [], run: (b, json) => json(200, { result: { kind: 'text', text: 'つづき' } }) };
  const { server, port } = await start(state);
  try {
    await withPage(port, ['./m1', './m2'], async (page) => {
      assert.strictEqual(await page.isVisible('#trial-empty'), false);
      assert.deepStrictEqual(await page.$$eval('#trial-model option', (o) => o.map((x) => x.value)), ['./m1', './m2']);
      await page.selectOption('#trial-model', './m2');
      await page.fill('#trial-text', 'こんにちは');
      await page.fill('#trial-max', '8');
      await page.click('#trial-start');
      await page.waitForFunction(() => document.getElementById('trial-out').textContent === 'つづき');
      assert.deepStrictEqual(state.seen, [{ package_dir: './m2', kind: 'text', text: 'こんにちは', max_new_tokens: 8 }]);
      const stored = await page.evaluate(() => JSON.stringify(Object.assign({}, localStorage)));
      assert.ok(!/token|つづき|こんにちは/i.test(stored), stored);
    });
  } finally { server.close(); }
});

test('U562: 長さ・文脈の上限を超えた入力は送らず、日本語で拒否する', async () => {
  const state = { seen: [], run: (b, json) => json(200, { result: { text: 'x' } }) };
  const { server, port } = await start(state);
  try {
    await withPage(port, ['./m1'], async (page) => {
      await page.fill('#trial-text', 'あ');
      await page.fill('#trial-max', '65');
      await page.click('#trial-start');
      assert.match(await page.innerText('#trial-status'), /続きの長さが上限を超えています（64 トークンまで/);
      await page.fill('#trial-max', '0');
      await page.click('#trial-start');
      assert.match(await page.innerText('#trial-status'), /1 以上の整数/);
      await page.fill('#trial-max', '8');
      await page.fill('#trial-text', 'あ'.repeat(501));
      await page.click('#trial-start');
      assert.match(await page.innerText('#trial-status'), /入力する文が長すぎます（501 文字。500 文字まで/);
      await page.fill('#trial-text', '  ');
      await page.click('#trial-start');
      assert.match(await page.innerText('#trial-status'), /入力する文を書いてください/);
      assert.deepStrictEqual(state.seen, []);
    });
  } finally { server.close(); }
});

test('U562: サーバーの拒否・失敗の理由を日本語のまま出す', async () => {
  const state = { seen: [], run: (b, json) => json(400, { error: 'このパッケージに会話モデル（conversation）がありません' }) };
  const { server, port } = await start(state);
  try {
    await withPage(port, ['./m1'], async (page) => {
      await page.fill('#trial-text', 'a');
      await page.click('#trial-start');
      await page.waitForFunction(() => /試し打ちに失敗しました/.test(document.getElementById('trial-status').textContent));
      assert.match(await page.innerText('#trial-status'), /会話モデル/);
      assert.strictEqual(await page.innerText('#trial-out'), '');
    });
  } finally { server.close(); }
});

test('U562: 評価機の規則 learn_trial は、部品と文言が揃えば pass、欠ければ fail、読めなければ unknown', () => {
  const html = fs.readFileSync(path.join(LEARN_DIR, 'index.html'), 'utf8');
  const js = fs.readFileSync(path.join(LEARN_DIR, 'app.js'), 'utf8');
  assert.strictEqual(ruleLearnTrial({ html, js }).status, 'pass');
  assert.strictEqual(ruleLearnTrial({ html: html.replace('id="trial-max"', ''), js }).status, 'fail');
  assert.strictEqual(ruleLearnTrial({ html, js: js.replace(/package_run/g, 'x') }).status, 'fail');
  assert.strictEqual(ruleLearnTrial({ html, js: js.replace('長すぎます', '') }).status, 'fail');
  assert.strictEqual(ruleLearnTrial({ html: null, js }).status, 'unknown');
});
