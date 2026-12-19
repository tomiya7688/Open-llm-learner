// 学習画面の「会話の指示」の表示が system_prompt.txt の有無に合うことの試験（Z113）。
// 確かめること: 有れば「会話の指示: あり（system_prompt.txt）」、無い・空白だけなら「会話の指示: 無し」、本文は画面に出さないこと。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');
const SECRET_BODY = '試験用の会話の指示の本文ZZZ';

/**
 * {"責務":"JSON 応答を書く","引数":{"res":"応答","status":"状態番号","doc":"本文の辞書"},"副作用":"応答を書いて終える"}
 */
function sendJson(res, status, doc) {
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' });
  res.end(JSON.stringify(doc));
}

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
        if (name === 'profile_defaults' || name === 'preset_list') return sendJson(res, 200, {});
        api(req, res, name, raw ? JSON.parse(raw) : {});
      });
      return;
    }
    let name = null;
    if (req.url === '/learn' || req.url === '/learn/') name = 'index.html';
    else if (req.url.startsWith('/learn/static/')) name = path.basename(req.url.split('?')[0]);
    const file = name && path.join(LEARN_DIR, name);
    if (!file || !fs.existsSync(file)) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
    res.end(fs.readFileSync(file));
  });
  return new Promise((resolve) => {
    server.listen(0, '127.0.0.1', () => resolve({ server, port: server.address().port }));
  });
}

/**
 * {"責務":"ブラウザで学習画面を開き、試験の処理を行って閉じる","引数":{"port":"ポート","fn":"(page)=>Promise"},"副作用":"ブラウザを起動して閉じる"}
 */
async function withPage(port, fn) {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/learn/`);
    await page.evaluate(() => { document.getElementById('advanced').open = true; });
    await fn(page);
  } finally {
    await browser.close();
  }
}

/**
 * {"責務":"成果物を二つ（models/a・models/b）学習画面の一覧に入れる","引数":{"page":"学習画面"},"副作用":"一覧の欄に成果物の行を足す"}
 */
async function addTwoArtifacts(page) {
  for (const out of ['models/a', 'models/b']) {
    await page.fill('#t-dataset', 'data.txt');
    await page.fill('#t-out', out);
    await page.click('#train-start');
    await page.waitForFunction((n) => document.getElementById('artifacts').children.length === n, out === 'models/a' ? 1 : 2);
  }
}

/**
 * {"責務":"指定の行の「種類と大きさ」を押し、会話の指示の行が出るまで待つ","引数":{"page":"学習画面","index":"一覧の行の番号（先頭が 0）"},"戻り値":"その行の会話の指示の行の文字列","副作用":"package_describe を一回呼ぶ"}
 */
async function describeRow(page, index) {
  await page.locator('#artifacts li').nth(index).locator('button:has-text("種類と大きさ")').click();
  await page.waitForFunction((i) => {
    const li = document.querySelectorAll('#artifacts li')[i];
    return /会話の指示|調べられません/.test(li.textContent);
  }, index);
  return page.locator('#artifacts li').nth(index).innerText();
}

test('Z113: system_prompt.txt が有る成果物は「会話の指示: あり（system_prompt.txt）」と出し、本文は出さない', async () => {
  const { server, port } = await startLearn((req, res, name, body) => {
    if (name === 'train') return sendJson(res, 200, { result: {}, events: [] });
    // 本文は返さない（有無だけ）。本文の文字列が画面に出ないことも確かめる
    return sendJson(res, 200, { result: { roles: ['conversation'], kinds: { text: { available: true } }, size_bytes: 1024,
      system_prompt_file: { exists: true, has_content: true } }, events: [] });
  });
  try {
    await withPage(port, async (page) => {
      await addTwoArtifacts(page);
      const text = await describeRow(page, 0);
      assert.match(text, /会話の指示: あり（system_prompt.txt）/);
      assert.doesNotMatch(text, /指示なし|実行時に渡す/);
      assert.ok(!(await page.content()).includes(SECRET_BODY));
    });
  } finally { server.close(); }
});

test('Z113: system_prompt.txt が無い、または空白だけの成果物は「会話の指示: 無し」と出す', async () => {
  const { server, port } = await startLearn((req, res, name, body) => {
    if (name === 'train') return sendJson(res, 200, { result: {}, events: [] });
    const state = body.package_dir === 'models/a'
      ? { exists: false, has_content: false } // ファイルが無い
      : { exists: true, has_content: false }; // 空白だけのファイル
    return sendJson(res, 200, { result: { roles: ['conversation'], kinds: {}, size_bytes: 0, system_prompt_file: state }, events: [] });
  });
  try {
    await withPage(port, async (page) => {
      await addTwoArtifacts(page);
      assert.match(await describeRow(page, 1), /会話の指示: 無し/); // models/a（無い）
      assert.match(await describeRow(page, 0), /会話の指示: 無し/); // models/b（空白だけ）
    });
  } finally { server.close(); }
});

test('Z113: system_prompt_file の値が無い・壊れていても「無し」にし、画面は落ちない', async () => {
  const { server, port } = await startLearn((req, res, name) => {
    if (name === 'train') return sendJson(res, 200, { result: {}, events: [] });
    return sendJson(res, 200, { result: { roles: [], kinds: {}, size_bytes: 0, system_prompt_file: null }, events: [] });
  });
  try {
    await withPage(port, async (page) => {
      const fmt = await page.evaluate(() => [
        LearnApp.instructionSummary(undefined),
        LearnApp.instructionSummary(null),
        LearnApp.instructionSummary({}),
        LearnApp.instructionSummary({ system_prompt_file: null }),
        LearnApp.instructionSummary({ system_prompt_file: 'あり' }),
        LearnApp.instructionSummary({ system_prompt_file: { exists: true, has_content: true } }),
      ]);
      assert.deepStrictEqual(fmt, [
        '会話の指示: 無し', '会話の指示: 無し', '会話の指示: 無し', '会話の指示: 無し', '会話の指示: 無し',
        '会話の指示: あり（system_prompt.txt）',
      ]);
      await addTwoArtifacts(page);
      assert.match(await describeRow(page, 0), /会話の指示: 無し/);
    });
  } finally { server.close(); }
});

test('Z113: package_describe が失敗した時は会話の指示の行を空にし、理由を出す', async () => {
  const { server, port } = await startLearn((req, res, name) => {
    if (name === 'train') return sendJson(res, 200, { result: {}, events: [] });
    return sendJson(res, 500, { error: 'ValueError: package.json が見つかりません' });
  });
  try {
    await withPage(port, async (page) => {
      await addTwoArtifacts(page);
      await page.locator('#artifacts li').nth(0).locator('button:has-text("種類と大きさ")').click();
      await page.waitForFunction(() => /調べられません/.test(document.querySelectorAll('#artifacts li')[0].textContent));
      const text = await page.locator('#artifacts li').nth(0).innerText();
      assert.doesNotMatch(text, /会話の指示/);
    });
  } finally { server.close(); }
});
