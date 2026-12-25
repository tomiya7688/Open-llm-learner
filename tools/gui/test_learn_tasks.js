// Task（学習の種類）の選択（U713）の試験。入力欄の切り替わり、送信の内容が既存の op の形と一致すること、結果・エラーの表示を確かめる。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const tasks = require('../../gui/learn/tasks.js');

const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };

// 試験用の preset 一覧（W10）。tasks.js の用途欄は、この一覧の id から選択肢を作る
const PRESET_LIST = {
  presets: ['translate', 'translate-fast', 'translate-careful', 'proofread', 'proofread-fast', 'proofread-careful',
    'annotate', 'annotate-fast', 'annotate-careful'].map((id) => ({ id, purpose: id, settings: { arch: 'transformer' } })),
  rules: [],
};

/**
 * {"責務":"gui/learn と試験用の /ops/* を配る一時サーバーを起動する","引数":{"seen":"受けた op の記録","ops":"(name,body,json)=>応答済みか"},"戻り値":"Promise<{server,port}>"}
 */
function start(seen, ops) {
  const server = http.createServer((req, res) => {
    const json = (status, doc) => { res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' }); res.end(JSON.stringify(doc)); };
    if (req.method === 'GET' && req.url === '/resources') return json(404, {});
    if (req.method === 'POST' && req.url.startsWith('/ops/')) {
      let raw = '';
      req.on('data', (c) => { raw += c; });
      req.on('end', () => {
        const name = req.url.slice(5);
        const body = raw ? JSON.parse(raw) : {};
        if (name !== 'profile_defaults' && name !== 'preset_list' && name !== 'utility_external_send_warning_op') seen.push({ name, body }); // 環境の確認と読込み時の外部送信の警告（U1316）の呼び出しは数えない
        if (name === 'preset_list') return json(200, PRESET_LIST); // 用途の選択肢の一覧（W10）。翻訳・校正・補足と、各の -fast・-careful
        if (ops && ops(name, body, json)) return;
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
 * {"責務":"画面を開いて処理を行い、閉じる","引数":{"port":"ポート","fn":"(page)=>Promise"}}
 */
async function withPage(port, fn) {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/learn/`);
    await fn(page);
  } finally { await browser.close(); }
}

const fieldKeys = (page) => page.$$eval('#task-fields [id^=task-f-]', (els) => els.map((e) => e.id.slice(7)));

test('U713: Task の表は存在する op だけで、最低限の Task を含む', () => {
  const ops = tasks.TASKS.map((t) => t.op);
  assert.deepStrictEqual(ops, ['judgment_train', 'bm25_build', 'ranker_train', 'seq2seq_train', 'img2txt_train', 'txt2img_train']);
});

test('U713: 送信の内容は既存の op の引数の形に一致する（空の任意欄は省く・不正は送らない）', () => {
  assert.deepStrictEqual(tasks.buildRequest('bm25', { dataset: 'd.txt', out_dir: 'o', k1: '1.5', b: '0.75' }),
    { ok: true, op: 'bm25_build', req: { dataset: 'd.txt', out_dir: 'o', k1: 1.5, b: 0.75 }, errors: {} });
  const s = tasks.buildRequest('seq2seq', { dataset: 'p.jsonl', out_dir: 'o', preset: 'translate', epochs: '3', batch_size: '', lr: '', seed: '' });
  assert.deepStrictEqual(s.req, { dataset: 'p.jsonl', out_dir: 'o', preset: 'translate', epochs: 3 });
  assert.strictEqual(s.op, 'seq2seq_train');
  assert.strictEqual(tasks.buildRequest('ranker', { dataset: 'd', out_dir: 'o', lr: '2' }).ok, false); // lr は 1 以下
  assert.strictEqual(tasks.buildRequest('img2txt', { dataset: 'd', out_dir: 'o', d_model: '4' }).ok, false); // d_model は 8 以上
  assert.strictEqual(tasks.buildRequest('judgment', { dataset: '', out_dir: 'o' }).errors.dataset !== undefined, true);
  assert.strictEqual(tasks.buildRequest('judgment', { dataset: 'd', out_dir: 'o', epochs: '1e3x' }).ok, false);
});

test('U713: Task の選択で入力欄が切り替わり、txt2img は画像生成だと画面に書く', async () => {
  const seen = [];
  const { server, port } = await start(seen);
  try {
    await withPage(port, async (page) => {
      const names = await page.$$eval('#task-select option', (els) => els.map((e) => e.value));
      assert.deepStrictEqual(names, ['judgment', 'bm25', 'ranker', 'seq2seq', 'img2txt', 'txt2img']);
      assert.deepStrictEqual(await fieldKeys(page), ['dataset', 'out_dir', 'epochs', 'lr', 'seed']);
      await page.selectOption('#task-select', 'seq2seq');
      assert.deepStrictEqual(await fieldKeys(page), ['dataset', 'out_dir', 'preset', 'epochs', 'batch_size', 'lr', 'seed']);
      await page.selectOption('#task-select', 'bm25');
      assert.deepStrictEqual(await fieldKeys(page), ['dataset', 'out_dir', 'k1', 'b']);
      await page.selectOption('#task-select', 'txt2img');
      assert.deepStrictEqual(await fieldKeys(page), ['dataset', 'out_dir', 'd_model', 'n_layer', 'n_head', 'steps', 'lr']);
      assert.match(await page.innerText('#task-note'), /画像生成/);
    });
  } finally { server.close(); }
});

test('U713: 送信で既存の op を呼び、成果物の場所を表示する。不正な値は送らない', async () => {
  const seen = [];
  const { server, port } = await start(seen, (name, body, json) => (name === 'seq2seq_train' ? (json(200, { result: { out_dir: 'models/s2s', pairs: 2, final_loss: 0.12345678 } }), true) : false));
  try {
    await withPage(port, async (page) => {
      await page.selectOption('#task-select', 'seq2seq');
      await page.click('#task-start');
      assert.strictEqual(seen.length, 0);
      assert.match(await page.innerText('#task-status'), /入力してください/);
      await page.fill('#task-f-dataset', 'p.jsonl');
      await page.fill('#task-f-out_dir', 'models/s2s');
      await page.selectOption('#task-f-preset', 'proofread');
      await page.fill('#task-f-epochs', '2');
      await page.click('#task-start');
      await page.waitForFunction(() => /完了/.test(document.getElementById('task-status').textContent));
      assert.strictEqual(seen.length, 1);
      assert.strictEqual(seen[0].name, 'seq2seq_train');
      // 進捗を受ける呼び出しなので stream: true が付く（U478。tasks.js は onEvent 付きで呼ぶ）
      assert.deepStrictEqual(seen[0].body, { dataset: 'p.jsonl', out_dir: 'models/s2s', preset: 'proofread', epochs: 2, batch_size: 8, lr: 0.003, seed: 0, stream: true });
      const lines = await page.$$eval('#task-result li', (els) => els.map((e) => e.textContent));
      assert.deepStrictEqual(lines, ['成果物の場所: models/s2s', 'pairs: 2', 'final_loss: 0.1235']);
    });
  } finally { server.close(); }
});

test('U713: 失敗は error と対処文（hint）を表示する', async () => {
  const seen = [];
  const { server, port } = await start(seen, (name, body, json) => (name === 'ranker_train' ? (json(400, { error: 'dataset のファイルが見つかりません', code: 'INVALID_INPUT', hint: 'データのパスを確かめてください' }), true) : false));
  try {
    await withPage(port, async (page) => {
      await page.selectOption('#task-select', 'ranker');
      await page.fill('#task-f-dataset', 'none.tsv');
      await page.fill('#task-f-out_dir', 'models/r');
      await page.click('#task-start');
      await page.waitForFunction(() => document.getElementById('task-hint').hidden === false);
      assert.match(await page.innerText('#task-status'), /見つかりません/);
      assert.strictEqual(await page.innerText('#task-hint'), 'データのパスを確かめてください');
      assert.strictEqual(seen[0].name, 'ranker_train');
    });
  } finally { server.close(); }
});
