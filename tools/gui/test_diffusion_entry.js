// 拡散（テキスト）の入口（U952）の試験。欄の既定が閉じていること、送る op 名と引数が既存の op と一致すること、CPU の一文があることを確かめる。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };

/**
 * {"責務":"gui/learn を配り、/ops/* の呼び出しを記録する一時サーバーを起動する","引数":{"seen":"受けた op の記録の配列"},"戻り値":"Promise<{server,port}>"}
 */
function start(seen) {
  const server = http.createServer((req, res) => {
    const json = (status, doc) => { res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' }); res.end(JSON.stringify(doc)); };
    if (req.method === 'GET' && req.url === '/resources') return json(404, {});
    if (req.method === 'POST' && req.url.startsWith('/ops/')) {
      let raw = '';
      req.on('data', (c) => { raw += c; });
      req.on('end', () => {
        const name = req.url.slice(5);
        const body = raw ? JSON.parse(raw) : {};
        if (name !== 'profile_defaults' && name !== 'preset_list') seen.push({ name, body });
        if (name === 'diffusion_generate') return json(200, { result: { ids: [3, 1, 2], length: 3 } });
        if (name === 'diffusion_train') return json(200, { result: { out_dir: body.out_dir, first_loss: 1.5, last_loss: 0.5 } });
        json(200, {});
      });
      return;
    }
    let name = null;
    if (req.url === '/learn/') name = 'index.html';
    else if (req.url.startsWith('/learn/static/')) name = path.basename(req.url.split('?')[0]);
    const file = name && path.join(LEARN_DIR, name);
    if (!file || !fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
    res.end(fs.readFileSync(file));
  });
  return new Promise((resolve) => server.listen(0, '127.0.0.1', () => resolve({ server, port: server.address().port })));
}

/**
 * {"責務":"画面を開いて処理を行い、ブラウザを閉じる","引数":{"port":"ポート","fn":"(page)=>Promise"}}
 */
async function withPage(port, fn) {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/learn/`);
    await fn(page);
  } finally { await browser.close(); }
}

test('U952: 拡散の欄は学習規則の下、Task の欄の前にあり、既定は閉じている', async () => {
  const seen = [];
  const { server, port } = await start(seen);
  try {
    await withPage(port, async (page) => {
      const ids = await page.$$eval('main > section', (els) => els.map((e) => e.id || e.getAttribute('aria-labelledby')));
      const train = ids.indexOf('train-h');
      const diff = ids.indexOf('diff-h');
      const task = ids.indexOf('task-h');
      assert.ok(train >= 0 && diff === train + 1 && task === diff + 1, '学習の直後・Task の前に置く');
      assert.strictEqual(await page.getAttribute('#diff-adv', 'open'), null, '折りたたみの既定は閉じている');
      assert.match(await page.innerText('#diff-adv > summary'), /上級者向け/);
    });
  } finally { server.close(); }
});

test('U952: 既定の用途の選択（自己回帰）と学習の開始の欄は変わらない', async () => {
  const seen = [];
  const { server, port } = await start(seen);
  try {
    await withPage(port, async (page) => {
      assert.strictEqual(await page.$eval('#train-start', (e) => e.getAttribute('form')), 'train-form');
      assert.strictEqual(await page.$eval('#train-form', (e) => e.id), 'train-form');
      assert.ok(await page.$('#preset-list'), '用途の欄は残っている');
      assert.strictEqual(await page.$eval('#diff-train-form', (e) => e.getAttribute('id')), 'diff-train-form');
    });
  } finally { server.close(); }
});

test('U952: 拡散の欄に CPU だけで検証したという一文があり、GPU は未確認と書く', async () => {
  const seen = [];
  const { server, port } = await start(seen);
  try {
    await withPage(port, async (page) => {
      const text = await page.textContent('#diff-adv'); // 閉じた折りたたみでも文は DOM にある（innerText は隠れた文を返さない）
      assert.ok(text.includes('この拡散（テキスト）の学習と生成は CPU でだけ検証しています。GPU での動作は未確認です。'), 'CPU の一文がある');
      const notes = await page.$$eval('#diff-adv p', (els) => els.filter((e) => /CPU/.test(e.textContent)).length);
      assert.strictEqual(notes, 1, 'CPU の文は一つだけ');
    });
  } finally { server.close(); }
});

test('U952: 学習の送信は diffusion_train を既存の送信で呼び、生成は diffusion_generate を呼ぶ', async () => {
  const seen = [];
  const { server, port } = await start(seen);
  try {
    await withPage(port, async (page) => {
      await page.click('#diff-adv > summary');
      await page.fill('#d-out', 'models/diff-1');
      await page.fill('#d-tokens', '[[1,2,0,3],[2,0,1,3]]');
      await page.fill('#d-vocab', '4');
      await page.fill('#d-context', '4');
      await page.click('#diff-train-start');
      await page.waitForFunction(() => /終わりました/.test(document.getElementById('diff-train-status').textContent));
      assert.strictEqual(seen.length, 1);
      assert.strictEqual(seen[0].name, 'diffusion_train');
      assert.deepStrictEqual(seen[0].body.tokens, [[1, 2, 0, 3], [2, 0, 1, 3]]);
      assert.strictEqual(seen[0].body.out_dir, 'models/diff-1');
      assert.strictEqual(seen[0].body.vocab, 4);
      assert.strictEqual(seen[0].body.d_model, 32);
      assert.ok(!('stream' in seen[0].body), '進捗の stream は付けない');

      await page.fill('#d-model-dir', 'models/diff-1');
      await page.fill('#d-length', '3');
      await page.fill('#d-gsteps', '2');
      await page.fill('#d-gvocab', '4');
      await page.click('#diff-gen-start');
      await page.waitForFunction(() => /終わりました/.test(document.getElementById('diff-gen-status').textContent));
      assert.strictEqual(seen.length, 2);
      assert.deepStrictEqual(seen[1], { name: 'diffusion_generate', body: { model_dir: 'models/diff-1', length: 3, steps: 2, vocab: 4 } });
      assert.strictEqual(await page.innerText('#diff-gen-out'), '3 1 2');
    });
  } finally { server.close(); }
});

test('U952: 不正な入力は送らず、誤りを欄に出す（tokens の形・範囲・steps）', async () => {
  const seen = [];
  const { server, port } = await start(seen);
  try {
    await withPage(port, async (page) => {
      await page.click('#diff-adv > summary');
      await page.fill('#d-out', 'o');
      await page.fill('#d-tokens', '[[1,2],[3]]'); // 長さが揃わない
      await page.fill('#d-vocab', '4');
      await page.click('#diff-train-start');
      assert.match(await page.textContent('#diff-train-status'), /tokens/);
      await page.fill('#d-tokens', '[[1,9]]'); // vocab の範囲外
      await page.click('#diff-train-start');
      assert.match(await page.textContent('#diff-train-status'), /vocab 未満/);
      await page.fill('#d-model-dir', 'm');
      await page.fill('#d-length', '2');
      await page.fill('#d-gsteps', '3'); // steps は length 以下
      await page.fill('#d-gvocab', '4');
      await page.click('#diff-gen-start');
      assert.match(await page.textContent('#diff-gen-status'), /steps/);
      assert.strictEqual(seen.length, 0, '誤りの入力は一つも送らない');
    });
  } finally { server.close(); }
});
