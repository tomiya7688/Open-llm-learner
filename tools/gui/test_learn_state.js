// gui/learn/app.js の学習の状態の表示の試験（W23）。停止中・停止済み・再開中・完了の文字が遷移に合わせて変わることを確かめる。
// 一時的な静的サーバーで gui/learn を配り、/ops/* は試験用の応答で受ける（test_learn_app.js と同じ作り）。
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
 * {"責務":"gui/learn を /learn/ 以下で配る一時サーバーを起動する（/ops/<名前> は api に任せる）","引数":{"api":"(req,res,name,body)=>なし"},"戻り値":"Promise<{server,port}>"}
 */
function startLearn(api) {
  const server = http.createServer((req, res) => {
    if (req.method === 'POST' && req.url.startsWith('/ops/')) {
      let raw = '';
      req.on('data', (c) => { raw += c; });
      req.on('end', () => {
        const name = req.url.slice(5);
        if (name === 'profile_defaults' || name === 'preset_list') return sendJson(res, 200, {}); // 画面の読込み時の確認は対象外
        api(req, res, name, raw ? JSON.parse(raw) : {});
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
 * {"責務":"JSON の応答を返す","引数":{"res":"応答","status":"HTTP の状態","doc":"JSON の辞書"}}
 */
function sendJson(res, status, doc) {
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' });
  res.end(JSON.stringify(doc));
}

/**
 * {"責務":"ブラウザで学習画面を開き、試験の処理を行って閉じる","引数":{"port":"ポート","fn":"(page)=>Promise"},"副作用":"ブラウザを起動して閉じる"}
 */
async function withPage(port, fn) {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/learn/`);
    await page.evaluate(() => { document.getElementById('advanced').open = true; }); // 詳細設定は既定で閉じている
    await fn(page);
  } finally {
    await browser.close();
  }
}

/**
 * {"責務":"学習の状態の欄の文字を読む（隠れている時は空文字）","引数":{"page":"ブラウザの画面"},"戻り値":"Promise<string>"}
 */
async function stateText(page) {
  return page.evaluate(() => {
    const el = document.getElementById('train-state');
    return el.hidden ? '' : el.textContent;
  });
}

test('W23: 再開して学習を始めると「再開中」、停止で「停止中」、停止で終わると「停止済み」になる', async () => {
  let release = null;
  const { server, port } = await startLearn((req, res, name) => {
    if (name === 'stop') { sendJson(res, 200, { accepted: true }); if (release) release(); return; }
    res.writeHead(200, { 'Content-Type': 'application/x-ndjson; charset=utf-8' });
    res.write(JSON.stringify({ event: { name: 'progress', data: { step: 1 } } }) + '\n');
    release = () => res.end(JSON.stringify({ done: true, result: { stopped: true, stopped_at_step: 1 } }) + '\n');
  });
  try {
    await withPage(port, async (page) => {
      assert.strictEqual(await stateText(page), ''); // 学習の前は状態を出さない
      await page.fill('#t-dataset', 'data.txt');
      await page.fill('#t-out', 'models/w23a');
      await page.check('#t-resume');
      await page.click('#train-start');
      await page.waitForFunction(() => document.querySelectorAll('#train-progress li').length === 1);
      assert.strictEqual(await stateText(page), '再開中');
      await page.click('#train-stop');
      assert.strictEqual(await stateText(page), '停止中');
      await page.waitForFunction(() => /停止しました/.test(document.getElementById('train-status').textContent));
      assert.strictEqual(await stateText(page), '停止済み');
    });
  } finally { server.close(); }
});

test('W23: 再開を指定しない学習は、完走すると「完了」になる（開始の時点では再開中を出さない）', async () => {
  const { server, port } = await startLearn((req, res) => {
    res.writeHead(200, { 'Content-Type': 'application/x-ndjson; charset=utf-8' });
    res.end(JSON.stringify({ done: true, result: { perplexity: 2.5 } }) + '\n');
  });
  try {
    await withPage(port, async (page) => {
      await page.fill('#t-dataset', 'data.txt');
      await page.fill('#t-out', 'models/w23b');
      await page.click('#train-start');
      await page.waitForFunction(() => /学習が終わりました/.test(document.getElementById('train-status').textContent));
      assert.strictEqual(await stateText(page), '完了');
    });
  } finally { server.close(); }
});
