// gui/learn の設定の保存と呼び出し（U2501・M1・O4）の試験。
// 確かめること: (a) 保存は profile_save を、設定の欄の値だけで呼ぶ、(b) 呼び出しは profile_load を呼び、入力欄の値を変えるだけで学習は始めない、
// (c) 秘密（token など）は保存の要求にも、入力欄への反映にも入らない、(d) 名前が空なら要求を送らない。
// 一時的な静的サーバーで gui/learn を配り、/resources と /ops/* は試験用の応答で受ける（test_learn_flow.js と同じ方式）。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');
const SECRET_VALUE = 'SECRET-VALUE-XYZ'; // 試験用の秘密の値。画面にも保存の要求にも現れてはならない

/**
 * {"責務":"gui/learn と、試験用の /resources・/ops/* を配る一時サーバーを起動する","引数":{"state":"{seen:[], ops:(name,body,json,res)=>真なら応答済み}"},"戻り値":"Promise<{server,port}>","副作用":"ローカルのポートを一つ開く"}
 */
function start(state) {
  const server = http.createServer((req, res) => {
    const json = (status, doc) => { res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' }); res.end(JSON.stringify(doc)); };
    if (req.method === 'GET' && req.url === '/resources') return json(200, { alternatives: [], idle_monitor: null });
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
 * {"責務":"画面を開いて試験の処理を行い、閉じる","引数":{"port":"ポート","fn":"(page)=>Promise"},"副作用":"ブラウザを起動して閉じる"}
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
 * {"責務":"画面の起動時の確認（環境・用途）に答える試験用の ops を作る。それ以外は extra に任せる","引数":{"extra":"(name,body,json,res)=>真なら応答済み"},"戻り値":"(name,body,json,res)=>応答済みか"}
 */
function envOps(extra) {
  return (name, body, json, res) => {
    if (name === 'profile_defaults') return json(200, { result: { type: 'B', reason: '小さい GPU か CPU のみ', defaults: { threads: 2, nice: 5, ram_limit_mb: 4096, pause: true } } }), true;
    if (name === 'preset_list') return json(200, { result: { presets: [], rules: [] } }), true;
    return extra ? extra(name, body, json, res) : false;
  };
}

test('U2501: 設定の保存は profile_save を、設定の欄の値だけで呼ぶ。学習は始めない', async () => {
  const state = { seen: [], ops: envOps() };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await page.fill('#f-root', './models');
      await page.fill('#profile-name', '夜間用');
      // 自動の欄は学習率の決め方が「自動」の時だけ見えるため、値は直接入れる（保存の要求に入ることを見る）
      await page.evaluate(() => { document.getElementById('t-auto-min').value = '15'; });
      await page.click('#profile-save');
      await page.waitForFunction(() => /設定を保存しました/.test(document.getElementById('profile-status').textContent));
      const saves = state.seen.filter((x) => x.name === 'profile_save');
      assert.strictEqual(saves.length, 1);
      const body = saves[0].body;
      assert.deepStrictEqual(Object.keys(body).sort(), ['name', 'profile', 'root']);
      assert.strictEqual(body.root, './models');
      assert.strictEqual(body.name, '夜間用');
      assert.deepStrictEqual(Object.keys(body.profile).sort(), ['auto_minutes', 'device', 'lr_mode', 'precision', 'review_preset']);
      assert.strictEqual(body.profile.auto_minutes, '15');
      assert.strictEqual(body.profile.device, 'auto');
      assert.strictEqual(body.profile.lr_mode, 'manual');
      // 保存は学習の op を呼ばない
      assert.strictEqual(state.seen.filter((x) => x.name === 'train').length, 0);
    });
  } finally { server.close(); }
});

test('U2501: 呼び出しは profile_load を呼び、入力欄の値を変えるだけで、学習は始めない', async () => {
  const state = {
    seen: [],
    ops: envOps((name, body, json) => {
      if (name === 'profile_load') {
        return json(200, { result: { name: body.name, profile: { device: 'cpu', precision: 'bf16', auto_minutes: '25', lr_mode: 'auto', review_preset: 'no-such-preset' } } }), true;
      }
      return false;
    }),
  };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await page.fill('#f-root', './models');
      await page.fill('#profile-name', '夜間用');
      await page.evaluate(() => { document.getElementById('advanced').open = true; });
      assert.strictEqual(await page.inputValue('#t-device'), 'auto');
      await page.click('#profile-load');
      await page.waitForFunction(() => /設定を読み込みました/.test(document.getElementById('profile-status').textContent));
      assert.strictEqual(await page.inputValue('#t-device'), 'cpu');
      assert.strictEqual(await page.inputValue('#t-precision'), 'bf16');
      assert.strictEqual(await page.inputValue('#t-auto-min'), '25');
      assert.strictEqual(await page.inputValue('#t-lr-mode'), 'auto');
      assert.strictEqual(await page.isVisible('#auto-box'), true); // 学習率の決め方の変更に連動して欄が出る
      // 選択肢に無い値（no-such-preset）は入れない
      assert.strictEqual(await page.inputValue('#t-night-preset'), '');
      // 呼び出しの要求は profile_load の一回だけで、学習の op は送らない
      const loads = state.seen.filter((x) => x.name === 'profile_load');
      assert.strictEqual(loads.length, 1);
      assert.deepStrictEqual(loads[0].body, { root: './models', name: '夜間用' });
      assert.strictEqual(state.seen.filter((x) => x.name === 'train').length, 0);
    });
  } finally { server.close(); }
});

test('U2501: 秘密（token など）は保存の要求にも、入力欄への反映にも入らない', async () => {
  const state = {
    seen: [],
    ops: envOps((name, body, json) => {
      if (name === 'profile_load') {
        return json(200, { result: { name: body.name, profile: { device: 'cuda', hf_token: SECRET_VALUE, api_key: SECRET_VALUE, auto_minutes: '5' } } }), true;
      }
      return false;
    }),
  };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      // 読込: 秘密の鍵は画面に入らず、他の値は入る
      await page.fill('#f-root', './models');
      await page.fill('#profile-name', '夜間用');
      await page.click('#profile-load');
      await page.waitForFunction(() => /設定を読み込みました/.test(document.getElementById('profile-status').textContent));
      assert.strictEqual(await page.inputValue('#t-device'), 'cuda');
      assert.strictEqual(await page.inputValue('#t-auto-min'), '5');
      const pageText = await page.content();
      assert.strictEqual(pageText.includes(SECRET_VALUE), false, '画面に秘密の値が出ている');
      // 保存: 画面の欄の値だけを送り、token を含む鍵は送らない
      await page.click('#profile-save');
      await page.waitForFunction(() => /設定を保存しました/.test(document.getElementById('profile-status').textContent));
      const saved = state.seen.filter((x) => x.name === 'profile_save')[0].body;
      assert.strictEqual(JSON.stringify(saved).includes(SECRET_VALUE), false, '保存の要求に秘密の値が入っている');
      assert.strictEqual(/token|api_key|password|secret/i.test(JSON.stringify(saved)), false, '保存の要求に秘密の鍵が入っている');
    });
  } finally { server.close(); }
});

test('U2501: 名前が空なら保存も呼び出しも要求を送らず、理由を状態の欄に出す', async () => {
  const state = { seen: [], ops: envOps() };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await page.fill('#f-root', './models');
      await page.fill('#profile-name', '   ');
      await page.click('#profile-save');
      await page.waitForFunction(() => document.getElementById('profile-status').textContent.length > 0);
      assert.strictEqual(await page.getAttribute('#profile-status', 'class'), 'status error');
      await page.click('#profile-load');
      await page.waitForFunction(() => /読み込む設定の名前/.test(document.getElementById('profile-status').textContent));
      assert.strictEqual(state.seen.filter((x) => x.name === 'profile_save' || x.name === 'profile_load').length, 0);
    });
  } finally { server.close(); }
});
