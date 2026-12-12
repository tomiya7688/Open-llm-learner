// gui/learn の一画面の導入（U540）・常駐監視（U541）・失敗の対処文（U542）の試験。
// 一時的な静的サーバーで gui/learn を配り、/resources と /ops/* は試験用の応答で受ける。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');
const PRESETS = [
  { id: 'chat-tiny', purpose: '短い会話', settings: { arch: 'transformer', d_model: 128, n_layer: 2, n_head: 4, context: 128, steps: 2000 } },
  { id: 'classify-short', purpose: '分類（gru）', settings: { arch: 'gru', d_model: 64, n_layer: 1, context: 64, steps: 800 } },
  { id: 'size-small', purpose: '小さい', settings: { arch: 'transformer', d_model: 96, n_layer: 3, n_head: 4, context: 64, steps: 800 } },
  { id: 'name-generator', purpose: '名前', settings: { arch: 'lstm', d_model: 96, n_layer: 1, context: 32, steps: 1500 } },
];

/**
 * {"責務":"gui/learn と、試験用の /resources・/ops/* を配る一時サーバーを起動する","引数":{"state":"{resources, ops:(name,body,res)=>真なら応答済み}"},"戻り値":"Promise<{server,port}>"}
 */
function start(state) {
  const server = http.createServer((req, res) => {
    const json = (status, doc) => { res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' }); res.end(JSON.stringify(doc)); };
    if (req.method === 'GET' && req.url === '/resources') return state.resources ? json(200, state.resources()) : json(404, {});
    if (req.method === 'POST' && req.url.startsWith('/ops/')) {
      let raw = '';
      req.on('data', (c) => { raw += c; });
      req.on('end', () => {
        const name = req.url.slice(5);
        const body = raw ? JSON.parse(raw) : {};
        state.seen.push({ name, body });
        if (state.ops && state.ops(name, body, json, res)) return;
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
 * {"責務":"画面を開いて試験の処理を行い、閉じる","引数":{"port":"ポート","fn":"(page)=>Promise"}}
 */
async function withPage(port, fn) {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/learn/`);
    await fn(page);
  } finally { await browser.close(); }
}

/**
 * {"責務":"環境の確認の応答を返す試験用の ops（profile_defaults・preset_list）","戻り値":"(name,body,json)=>応答済みか"}
 */
function envOps(extra) {
  return (name, body, json, res) => {
    if (name === 'profile_defaults') return json(200, { result: { type: 'B', reason: '小さい GPU か CPU のみ', defaults: { threads: 2, nice: 5, ram_limit_mb: 4096, pause: true } } }), true;
    if (name === 'preset_list') return json(200, { result: { presets: PRESETS, rules: [] } }), true;
    return extra ? extra(name, body, json, res) : false;
  };
}

test('U540: 環境の要約・おすすめの用途が既定で選ばれ、設定が入力欄へ入る。この画面が受けない構造の用途は出さない', async () => {
  const state = { seen: [], resources: () => ({ ram_free_bytes: 8 * 1073741824, vram_free_bytes: null, cores: 4, alternatives: [{ id: 'chat-tiny', purpose: '短い会話' }], idle_monitor: null }), ops: envOps() };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await page.waitForFunction(() => document.querySelectorAll('#preset-list input[type=radio]').length > 0);
      const summary = await page.innerText('#env-summary');
      assert.match(summary, /類型 B/);
      assert.match(summary, /8\.0 GB/);
      assert.match(summary, /GPU の空き なし/);
      assert.match(summary, /スレッド 2/);
      const ids = await page.$$eval('#preset-list input', (els) => els.map((e) => e.value));
      assert.deepStrictEqual(ids, ['chat-tiny', 'size-small', 'name-generator']); // おすすめが先頭、gru は除く
      assert.strictEqual(await page.isChecked('#preset-chat-tiny'), true);
      await page.evaluate(() => { document.getElementById('advanced').open = true; });
      assert.strictEqual(await page.inputValue('#t-dmodel'), '128');
      assert.strictEqual(await page.inputValue('#t-steps'), '2000');
      await page.check('#preset-name-generator');
      assert.strictEqual(await page.inputValue('#t-arch'), 'lstm');
      assert.strictEqual(await page.inputValue('#t-context'), '32');
    });
  } finally { server.close(); }
});

test('U540: 画面の順序（環境 → 用途 → 開始）と、詳細設定が既定で閉じていること。選んだ用途の値で train を送る', async () => {
  const state = { seen: [], resources: () => ({ alternatives: [] }), ops: envOps((name, body, json) => (name === 'train' ? (json(200, { result: { perplexity: 2 }, events: [] }), true) : false)) };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      const order = await page.$$eval('#env-h, #preset-h, #go-h, #train-start', (els) => els.map((e) => e.id));
      assert.deepStrictEqual(order, ['env-h', 'preset-h', 'go-h', 'train-start']);
      assert.strictEqual(await page.evaluate(() => document.getElementById('advanced').open), false);
      assert.strictEqual(await page.locator('#t-steps').isVisible(), false);
      await page.waitForFunction(() => document.querySelectorAll('#preset-list input[type=radio]').length > 0);
      assert.strictEqual(await page.isChecked('#preset-size-small'), true); // おすすめが無い時は最小の用途
      await page.fill('#t-dataset', 'd.txt');
      await page.fill('#t-out', 'models/p1');
      await page.click('#train-start');
      await page.waitForFunction(() => /perplexity 2/.test(document.getElementById('train-status').textContent));
      const sent = state.seen.filter((x) => x.name === 'train')[0].body;
      assert.strictEqual(sent.d_model, 96);
      assert.strictEqual(sent.n_layer, 3);
      assert.strictEqual(sent.steps, 800);
    });
  } finally { server.close(); }
});

test('U540: 環境が取れなくても進められる（要約に注記し、用途の欄は案内を出す）', async () => {
  const state = { seen: [], ops: (name, body, json) => (json(500, { error: 'x' }), true) };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await page.waitForFunction(() => /取得できませんでした/.test(document.getElementById('env-summary').textContent));
      assert.strictEqual(await page.locator('#preset-empty').isVisible(), true);
      assert.strictEqual(await page.locator('#train-start').isDisabled(), false);
    });
  } finally { server.close(); }
});

test('U541: 常駐監視は既定で停止。開始は idle_start（B・C・F の既定値）、状態は待機中→動作中→一時停止、停止で戻る', async () => {
  let monitor = { running: false, ticks: 0, last: null, last_error: null };
  const state = {
    seen: [], resources: () => ({ idle_monitor: monitor }),
    ops: envOps((name, body, json) => {
      if (name === 'idle_start') { monitor = { running: true, ticks: 0, last: null, last_error: null }; return json(200, monitor), true; }
      if (name === 'idle_stop') { monitor = { running: false, ticks: 3, last: null, last_error: null }; return json(200, monitor), true; }
      return false;
    }),
  };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await page.waitForFunction(() => document.querySelectorAll('#preset-list input').length > 0 || true);
      assert.strictEqual(await page.innerText('#idle-state'), '停止中');
      assert.strictEqual(await page.locator('#idle-stop').isDisabled(), true);
      await page.click('#idle-start');
      await page.waitForFunction(() => document.getElementById('idle-state').textContent === '待機中');
      const start = state.seen.filter((x) => x.name === 'idle_start')[0].body;
      assert.deepStrictEqual(start, { os_readers: true, idle_threshold_seconds: 300, idle_cpu_threshold_percent: 20, interval_seconds: 30 });
      assert.strictEqual(await page.locator('#idle-start').isDisabled(), true);
      assert.strictEqual(await page.locator('#idle-stop').isDisabled(), false);
      // 判定の結果ごとの表示
      const labels = await page.evaluate(() => [
        window.LearnApp.idleLabel({ running: true, last: { run: true, reason: 'idle' } }).state,
        window.LearnApp.idleLabel({ running: true, last: { run: false, reason: 'user_active' } }).state,
        window.LearnApp.idleLabel({ running: true, last: { run: false, reason: 'user_active' } }).detail,
        window.LearnApp.idleLabel(null).state,
      ]);
      assert.deepStrictEqual(labels, ['動作中', '一時停止', 'パソコンを使っているため一時停止', '停止中']);
      await page.click('#idle-stop');
      await page.waitForFunction(() => document.getElementById('idle-state').textContent === '停止中');
      assert.strictEqual(await page.locator('#idle-start').isDisabled(), false);
      assert.strictEqual(state.seen.filter((x) => x.name === 'idle_stop').length, 1);
    });
  } finally { server.close(); }
});

test('U710・U711: 監視の開始に失敗したら、理由と対処文を詳細に出し、停止中のまま（開始ボタンは押せる）', async () => {
  const state = { seen: [], ops: envOps((name, body, json) => (name === 'idle_start' ? (json(400, { error: 'idle_threshold_seconds は 0 以上の数にしてください', code: 'INVALID_INPUT', hint: '入力の値に誤りがあります。赤く示された項目を直して、もう一度開始してください。' }), true) : false)) };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      assert.strictEqual(await page.innerText('#idle-state'), '停止中');
      await page.click('#idle-start');
      await page.waitForFunction(() => /idle_threshold_seconds/.test(document.getElementById('idle-detail').textContent));
      assert.match(await page.innerText('#idle-detail'), /もう一度開始してください/);
      assert.strictEqual(await page.innerText('#idle-state'), '停止中');
      assert.strictEqual(await page.locator('#idle-start').isDisabled(), false);
    });
  } finally { server.close(); }
});

test('U711: GPU の記憶の不足・GPU が使えない符号の対処文を学習の状態の下に出す。評価の失敗にも出る', async () => {
  const HINTS = {
    OUT_OF_VRAM: 'GPU の記憶（VRAM）が足りません。用途を小さくするか、バッチの大きさを下げて、もう一度開始してください。',
    GPU_UNAVAILABLE: 'GPU が見つからないか、使えません。GPU のドライバと学習用の環境を確かめてください。',
  };
  let next = 'OUT_OF_VRAM';
  const fail = (json) => (json(500, { error: 'RuntimeError: ' + next, code: next, hint: HINTS[next] }), true);
  const state = { seen: [], ops: envOps((name, body, json) => (name === 'train' || name === 'evaluate' ? fail(json) : false)) };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await page.fill('#t-dataset', 'd.txt');
      await page.fill('#t-out', 'models/f1');
      await page.click('#train-start');
      await page.waitForFunction(() => document.getElementById('train-hint').textContent.length > 0);
      assert.strictEqual(await page.innerText('#train-hint'), HINTS.OUT_OF_VRAM);
      next = 'GPU_UNAVAILABLE';
      await page.fill('#e-model', 'models/f1');
      await page.fill('#e-dataset', 'd.txt');
      assert.strictEqual(await page.locator('#eval-hint').isVisible(), false);
      await page.click('#eval-start');
      await page.waitForFunction(() => document.getElementById('eval-hint').textContent.length > 0);
      assert.strictEqual(await page.innerText('#eval-hint'), HINTS.GPU_UNAVAILABLE);
    });
  } finally { server.close(); }
});

test('U541: 資源の値（トークン）は保存しない。監視の開始・停止の要求にも値を載せない', async () => {
  const state = { seen: [], ops: envOps((name, body, json) => (name.startsWith('idle_') ? (json(200, { running: name === 'idle_start' }), true) : false)) };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await page.click('#idle-start');
      await page.waitForFunction(() => document.getElementById('idle-state').textContent === '待機中');
      const stored = await page.evaluate(() => JSON.stringify(Object.assign({}, localStorage)) + JSON.stringify(Object.assign({}, sessionStorage)));
      assert.strictEqual(stored, '{}{}');
    });
  } finally { server.close(); }
});

test('U542: 失敗の符号（メモリ不足・容量不足）に応じた対処文を学習の状態の下に出し、次の開始で消える', async () => {
  const HINTS = {
    OUT_OF_MEMORY: 'メモリが足りません。上の「用途」でより小さいものを選ぶか、詳細設定で退避先を指定して、もう一度開始してください。',
    DISK_FULL: '保存先の空き容量が足りません。別の保存先か退避先に空きのある場所を指定するか、不要なファイルを消してから、もう一度開始してください。',
  };
  let next = 'OUT_OF_MEMORY';
  const state = { seen: [], ops: envOps((name, body, json) => (name === 'train' ? (json(500, { error: 'RuntimeError: ' + next, code: next, hint: HINTS[next] }), true) : false)) };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await page.fill('#t-dataset', 'd.txt');
      await page.fill('#t-out', 'models/f1');
      assert.strictEqual(await page.locator('#train-hint').isVisible(), false);
      await page.click('#train-start');
      await page.waitForFunction(() => document.getElementById('train-hint').textContent.length > 0);
      assert.strictEqual(await page.innerText('#train-hint'), HINTS.OUT_OF_MEMORY);
      assert.match(await page.innerText('#train-hint'), /小さい/);
      assert.match(await page.innerText('#train-status'), /RuntimeError/);
      next = 'DISK_FULL';
      await page.click('#train-start');
      await page.waitForFunction(() => /容量/.test(document.getElementById('train-hint').textContent));
      assert.match(await page.innerText('#train-hint'), /退避先/);
      assert.strictEqual(await page.locator('#artifacts li').count(), 0);
    });
  } finally { server.close(); }
});

test('U542: 進捗の途中の error の行（NDJSON）の符号でも対処文を出す。符号が無い失敗では出さない', async () => {
  let withHint = true;
  const state = {
    seen: [],
    ops: envOps((name, body, json, res) => {
      if (name !== 'train') return false;
      res.writeHead(200, { 'Content-Type': 'application/x-ndjson; charset=utf-8' });
      res.write(JSON.stringify({ event: { name: 'progress', data: { step: 1 } } }) + '\n');
      res.end(JSON.stringify(withHint ? { error: 'OSError: No space left', code: 'DISK_FULL', hint: '保存先の空き容量が足りません。退避先を指定してください。' } : { error: 'boom' }) + '\n');
      return true;
    }),
  };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await page.fill('#t-dataset', 'd.txt');
      await page.fill('#t-out', 'models/f2');
      await page.click('#train-start');
      await page.waitForFunction(() => /空き容量/.test(document.getElementById('train-hint').textContent));
      withHint = false;
      await page.click('#train-start');
      await page.waitForFunction(() => document.getElementById('train-status').textContent === 'boom');
      assert.strictEqual(await page.locator('#train-hint').isVisible(), false);
    });
  } finally { server.close(); }
});
