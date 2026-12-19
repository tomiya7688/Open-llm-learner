// gui/agent/app.js の試験（U719）。一時的な静的サーバーで gui/agent を配り、/ops/agent_run は試験用の応答で返す。
// 確かめること: 目標が空なら送らない、上限の範囲外は送らない、送信の形が agent.agent_run の引数と一致する、ステップの表示。
'use strict';
const { test, before, after, beforeEach } = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const AGENT_DIR = path.join(__dirname, '..', '..', 'gui', 'agent');
const AGENT_PY = path.join(__dirname, '..', '..', 'core', 'cmd', 'mods', 'train', 'agent.py');

let server = null;
let browser = null;
let page = null;
let posts = []; // 受け取った POST（{url, auth, body}）

// {"責務":"gui/agent を配り、/ops/agent_run は固定の結果を返す一時サーバーを起動し、画面を開いておく","副作用":"サーバーとブラウザを起動する"}
before(async () => {
  server = http.createServer((req, res) => {
    if (req.method === 'POST' && req.url.startsWith('/ops/')) {
      let raw = '';
      req.on('data', (c) => { raw += c; });
      req.on('end', () => {
        if (req.url === '/ops/agent_tools') { // 起動時の道具の一覧は送信として数えない（W13）
          res.writeHead(200, { 'Content-Type': 'application/json' });
          res.end(JSON.stringify({ result: { tools: ['ngram_generate', 'judgment_check', 'txt2img_request', 'dataset_check', 'eval_table', 'rule_run', 'bm25_search'] } }));
          return;
        }
        posts.push({ url: req.url, auth: req.headers.authorization || null, body: JSON.parse(raw || '{}') });
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ result: { status: 'final', answer: 'done', steps: [
          { kind: 'action', action: { tool: 'ngram_generate', args: { prompt: 'a' } }, observation: 'abc' },
          { kind: 'final', action: 'FINAL done', observation: '' }] } }));
      });
      return;
    }
    const name = req.url === '/' ? 'index.html' : path.basename(req.url.split('?')[0]);
    const file = path.join(AGENT_DIR, name);
    if (!fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
    res.end(fs.readFileSync(file));
  });
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  browser = await chromium.launch();
  page = await browser.newPage();
  await page.goto(`http://127.0.0.1:${server.address().port}/`);
});

// {"責務":"ブラウザを閉じ、サーバーを止める","副作用":"ブラウザとサーバーを終わらせる"}
after(async () => {
  if (browser) await browser.close();
  if (server) server.close();
});

// {"責務":"各試験の前に、受信の記録と画面の入力を既定へ戻す"}
beforeEach(async () => {
  posts = [];
  await page.goto(`http://127.0.0.1:${server.address().port}/`);
  await page.fill('#a-model', 'models/ng');
});

test('W13: サーバーの道具の名前が、画面の道具の欄に名前のまま出る', async () => {
  // 起動時に agent_tools の一覧を取り、組み込みに無い名前も欄に出す（ラベルが無ければ名前）
  await page.waitForFunction(() => document.querySelectorAll('#a-tools input[type=checkbox]').length > 0);
  await page.evaluate(() => AgentApp.applyToolNames(['ngram_generate', 'judgment_check', 'extra_tool']));
  const values = await page.$$eval('#a-tools input[type=checkbox]', (els) => els.map((e) => e.value));
  assert.deepStrictEqual(values, ['ngram_generate', 'judgment_check', 'extra_tool']);
  const labels = await page.$$eval('#a-tools label', (els) => els.map((e) => e.textContent));
  assert.ok(labels.some((t) => t.includes('extra_tool')), '名前だけの道具がラベルに出ていない');
  // 試験の後の画面を既定へ戻す（他の試験の道具の欄を変えない）
  await page.evaluate(() => AgentApp.applyToolNames(AgentApp.TOOL_CHOICES.map((t) => t.name)));
});

// {"責務":"送信ボタンを押して、応答（または検査の誤り）が出るまで少し待つ","戻り値":"Promise"}
async function submit() {
  await page.click('#a-run');
  await page.waitForTimeout(300);
}

test('U719: 目標が空・空白だけの時は送らず、誤りを出す', async () => {
  for (const goal of ['', '   ']) {
    await page.fill('#a-goal', goal);
    await submit();
    assert.strictEqual(posts.length, 0);
    assert.match(await page.textContent('#a-errors'), /目標/);
    assert.strictEqual(await page.getAttribute('#a-goal', 'aria-invalid'), 'true');
  }
});

test('U719: 目標が 500 字を超える時と成果物が空の時は送らない', async () => {
  await page.fill('#a-goal', 'あ'.repeat(501));
  await submit();
  assert.strictEqual(posts.length, 0);
  await page.fill('#a-goal', 'あ'.repeat(500));
  await page.fill('#a-model', '');
  await submit();
  assert.strictEqual(posts.length, 0);
});

test('U719: max_steps・max_seconds が範囲外・型の誤りなら送らない', async () => {
  await page.fill('#a-goal', 'テスト');
  for (const steps of ['0', '9', '-1', '1.5', 'abc']) {
    await page.fill('#a-steps', steps);
    await submit();
    assert.strictEqual(posts.length, 0, `max_steps=${steps}`);
  }
  await page.fill('#a-steps', '4');
  for (const sec of ['0', '-3', '601', 'x', 'Infinity']) {
    await page.fill('#a-seconds', sec);
    await submit();
    assert.strictEqual(posts.length, 0, `max_seconds=${sec}`);
  }
});

test('U719: 境界の値（1・8・600）は送る', async () => {
  await page.fill('#a-goal', 'テスト');
  for (const [steps, sec] of [['1', '0.5'], ['8', '600']]) {
    posts = [];
    await page.fill('#a-steps', steps);
    await page.fill('#a-seconds', sec);
    await submit();
    assert.strictEqual(posts.length, 1);
    assert.strictEqual(posts[0].body.max_steps, Number(steps));
    assert.strictEqual(posts[0].body.max_seconds, Number(sec));
  }
});

test('U719: 送信の形が agent_run の引数と一致し、既定は最小限の道具になる', async () => {
  await page.fill('#a-goal', '  こんにちは  ');
  await submit();
  assert.strictEqual(posts.length, 1);
  assert.strictEqual(posts[0].url, '/ops/agent_run');
  assert.strictEqual(posts[0].auth, null);
  const body = posts[0].body;
  // run_id は実行ごとの名前（中断 op が使う。W41）。字数の上限内の文字列であることを確かめ、残りの形は従来どおり比べる
  assert.ok(typeof body.run_id === 'string' && body.run_id.length >= 1 && body.run_id.length <= 64, 'run_id は 1〜64 字の文字列');
  const { run_id: _runId, ...sent } = body;
  assert.deepStrictEqual(sent, { goal: 'こんにちは', model_dir: 'models/ng', max_steps: 4, max_seconds: 60, tools: ['ngram_generate'] });
  // agent.py の agent_run が読む鍵（req.get("x")・req["x"]）の中にあること、型が検査と合うこと
  const src = fs.readFileSync(AGENT_PY, 'utf8');
  const fn = src.slice(src.indexOf('def agent_run(req):'));
  const keys = new Set([...fn.matchAll(/req(?:\.get\(|\[)"([a-z_]+)"/g)].map((m) => m[1]));
  for (const k of Object.keys(body)) { assert.ok(keys.has(k), `agent_run が読まない鍵: ${k}`); }
  assert.ok(body.goal.length >= 1 && body.goal.length <= 500);
  assert.ok(Number.isInteger(body.max_steps) && body.max_steps >= 1 && body.max_steps <= 8);
  assert.ok(typeof body.max_seconds === 'number' && body.max_seconds > 0 && body.max_seconds <= 600);
  assert.ok(Array.isArray(body.tools) && body.tools.every((n) => typeof n === 'string'));
  const declared = src.slice(src.indexOf('TOOLS = {'), src.indexOf('}', src.indexOf('TOOLS = {')));
  const known = new Set(['ngram_generate', 'dataset_check', 'eval_table', 'rule_run', 'bm25_search', ...[...declared.matchAll(/"([a-z_0-9]+)":/g)].map((m) => m[1])]);
  const choices = await page.evaluate(() => AgentApp.TOOL_CHOICES.map((t) => t.name));
  for (const n of choices) { assert.ok(known.has(n), `agent.py に無い道具: ${n}`); }
});

test('U719: 道具の選択が tools に入り、全て外すと空の配列を送る', async () => {
  await page.fill('#a-goal', 'テスト');
  await page.check('#a-tools input[value=judgment_check]');
  await submit();
  assert.deepStrictEqual(posts[0].body.tools, ['ngram_generate', 'judgment_check']);
  posts = [];
  await page.uncheck('#a-tools input[value=ngram_generate]');
  await page.uncheck('#a-tools input[value=judgment_check]');
  await page.fill('#a-seconds', '');
  await submit();
  assert.deepStrictEqual(posts[0].body.tools, []);
  assert.ok(!('max_seconds' in posts[0].body));
});

test('U719: 結果の steps を順に表示する', async () => {
  await page.fill('#a-goal', 'テスト');
  await submit();
  const items = await page.$$eval('#a-steps-list li', (els) => els.map((e) => e.textContent));
  assert.strictEqual(items.length, 2);
  assert.match(items[0], /action/);
  assert.match(items[0], /ngram_generate/);
  assert.match(items[1], /final/);
  assert.match(await page.textContent('#a-result'), /完了（2 ステップ）/);
});

test('U719: トークンは Authorization に付くが localStorage・sessionStorage には残らない', async () => {
  await page.evaluate(() => { document.getElementById('token-box').hidden = false; });
  await page.fill('#token-input', 'secret-token');
  await page.click('#token-set');
  await page.fill('#a-goal', 'テスト');
  await submit();
  assert.strictEqual(posts[0].auth, 'Bearer secret-token');
  const stored = await page.evaluate(() => JSON.stringify(localStorage) + JSON.stringify(sessionStorage));
  assert.ok(!stored.includes('secret-token'));
});

test('U730: datasets・model_dirs を要する道具は、入力欄の値を一覧にして agent_run の鍵で送る', async () => {
  await page.fill('#a-goal', 'テスト');
  await page.uncheck('#a-tools input[value=ngram_generate]');
  for (const n of ['dataset_check', 'eval_table', 'rule_run', 'bm25_search']) { await page.check(`#a-tools input[value=${n}]`); }
  await page.fill('#a-datasets', ' data/a.txt \n\n data/b.txt\n');
  await page.fill('#a-model-dirs', 'models/ng1\nmodels/ng2');
  await submit();
  assert.strictEqual(posts.length, 1);
  const body = posts[0].body;
  assert.deepStrictEqual(body.tools, ['dataset_check', 'eval_table', 'rule_run', 'bm25_search']);
  assert.deepStrictEqual(body.datasets, ['data/a.txt', 'data/b.txt']);
  assert.deepStrictEqual(body.model_dirs, ['models/ng1', 'models/ng2']);
  const src = fs.readFileSync(AGENT_PY, 'utf8');
  const fn = src.slice(src.indexOf('def agent_run(req):'));
  for (const k of ['datasets', 'model_dirs']) { assert.ok(fn.includes(`req.get("${k}"`) || fn.includes(`req["${k}"]`) || fn.includes(`"${k}" in req`), `agent_run が読まない鍵: ${k}`); }
});

test('U730: 道具が要る一覧が空なら送らず、誤りを出す', async () => {
  await page.fill('#a-goal', 'テスト');
  await page.check('#a-tools input[value=dataset_check]');
  await submit();
  assert.strictEqual(posts.length, 0);
  assert.match(await page.textContent('#a-errors'), /datasets/);
  await page.uncheck('#a-tools input[value=dataset_check]');
  await page.check('#a-tools input[value=rule_run]');
  await submit();
  assert.strictEqual(posts.length, 0);
  assert.match(await page.textContent('#a-errors'), /model_dirs/);
  await page.fill('#a-model-dirs', 'models/ng');
  await submit();
  assert.strictEqual(posts.length, 1);
  assert.ok(!('datasets' in posts[0].body));
  assert.deepStrictEqual(posts[0].body.model_dirs, ['models/ng']);
});
