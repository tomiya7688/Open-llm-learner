// 学習画面の再開ボタン（G14）の試験。実行: cd tools/gui && node --test test_resume_button.js
// 確かめること:
//  - 純粋な判定（gui/learn/resume_button.js の resumeButtonView）: 検査が通った時だけ押せ、不正・矛盾・結果が無い時は押せず理由を出す
//  - 画面: 検査の結果が不正なら再開ボタンを押せず理由を出す、通れば押せて中断した学習の欄へ入れて学習の入口を呼ぶ、欄を書き換えたら押せなくなる
// 画面の試験は一時サーバーで gui/learn と /ops/resume_state_check を配る。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const { resumeButtonView } = require('../../gui/learn/resume_button.js');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');
const FOLDER = './models/run1';

// 純粋な判定の試験 ---------------------------------------------------------

test('G14: 検査が通った時だけ再開を押せる', () => {
  const v = resumeButtonView({ ok: true, errors: [] });
  assert.strictEqual(v.enabled, true);
  assert.deepStrictEqual(v.reasons, []);
  assert.match(v.text, /再開できます/);
});

test('G14: 検査が不正なら押せず、errors の文を理由として出す', () => {
  const v = resumeButtonView({ ok: false, errors: ['version は 1 のみ有効', 'step は 0 以上で指定してください'] });
  assert.strictEqual(v.enabled, false);
  assert.deepStrictEqual(v.reasons, ['version は 1 のみ有効', 'step は 0 以上で指定してください']);
  assert.match(v.text, /^再開できません: version は 1 のみ有効、step は 0 以上で指定してください$/);
});

test('G14: ok が真でも errors に項目があれば押さない（矛盾は安全側に倒す）', () => {
  const v = resumeButtonView({ ok: true, errors: ['arch は空にできません'] });
  assert.strictEqual(v.enabled, false);
  assert.deepStrictEqual(v.reasons, ['arch は空にできません']);
});

test('G14: ok が偽で errors が空なら、理由の既定の文を出す', () => {
  const v = resumeButtonView({ ok: false, errors: [] });
  assert.strictEqual(v.enabled, false);
  assert.strictEqual(v.reasons.length, 1);
  assert.match(v.reasons[0], /不正/);
});

test('G14: 結果が無い・オブジェクトでない時は押さず、状態を確かめられない文を出す', () => {
  for (const res of [null, undefined, 'x', 3, true]) {
    const v = resumeButtonView(res);
    assert.strictEqual(v.enabled, false, String(res));
    assert.match(v.text, /確かめられません/);
  }
});

test('G14: errors の文字列でない項目は理由に入れない', () => {
  const v = resumeButtonView({ ok: false, errors: [42, null, '', 'checkpoint は文字列で指定してください'] });
  assert.deepStrictEqual(v.reasons, ['checkpoint は文字列で指定してください']);
});

test('G14: 判定は引数を変更しない', () => {
  const res = { ok: false, errors: ['x'] };
  const before = JSON.stringify(res);
  resumeButtonView(res);
  assert.strictEqual(JSON.stringify(res), before);
});

// 画面の試験 ---------------------------------------------------------------

/**
 * {"責務":"gui/learn と試験用の /ops/resume_state_check・/ops/train を配る一時サーバーを起動する","引数":{"state":"{seen:[{name,body}], result:検査の結果（中身。省略で ok）}"},"戻り値":"Promise<{server,port}>"}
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
        state.seen.push({ name, body });
        if (name === 'resume_state_check') {
          if (state.fail) { return json(400, { error: state.fail }); }
          return json(200, { result: state.result });
        }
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
 * {"責務":"学習画面を開き、試験の処理を行って閉じる","引数":{"port":"ポート","fn":"(page)=>Promise"}}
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
 * {"責務":"再開の欄にフォルダを入れ、検査ボタンを押して結果の表示が出るまで待つ","引数":{"page":"画面","folder":"フォルダのパス"}}
 */
async function checkWith(page, folder) {
  await page.fill('#resume-folder', folder);
  await page.click('#resume-state-check');
  await page.waitForFunction(() => document.getElementById('resume-state-msg').textContent !== '' && document.getElementById('resume-state-msg').textContent !== '調べています…');
}

test('G14: 検査が不正なら再開ボタンを押せず、理由を画面に出す', async () => {
  const state = { seen: [], result: { ok: false, errors: ['version 2 は未対応です（対応は 1 のみ）'] } };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      assert.strictEqual(await page.isDisabled('#resume-state-go'), true, '検査の前は押せない');
      await checkWith(page, FOLDER);
      assert.strictEqual(await page.isDisabled('#resume-state-go'), true);
      const msg = (await page.innerText('#resume-state-msg')).trim();
      assert.match(msg, /^再開できません: version 2 は未対応です/);
      assert.strictEqual(state.seen.at(-1).name, 'resume_state_check');
      assert.deepStrictEqual(state.seen.at(-1).body, { out_dir: FOLDER });
    });
  } finally { server.close(); }
});

test('G14: 検査が通れば再開ボタンを押せ、押すと中断した学習の欄へ入れて学習の入口を呼ぶ', async () => {
  const state = { seen: [], result: { ok: true, errors: [], path: '/x/resume_state.json' } };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await checkWith(page, FOLDER);
      assert.strictEqual(await page.isDisabled('#resume-state-go'), false);
      assert.match((await page.innerText('#resume-state-msg')).trim(), /再開できます/);

      await page.click('#resume-state-go');
      await page.waitForFunction(() => document.getElementById('t-resume').checked === true);
      assert.strictEqual(await page.inputValue('#t-out'), FOLDER);
      assert.match((await page.innerText('#files-status')).trim(), /から再開します/);
    });
  } finally { server.close(); }
});

test('G14: 検査が通った後に欄を書き換えたら、再開ボタンは押せなくなる', async () => {
  const state = { seen: [], result: { ok: true, errors: [] } };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await checkWith(page, FOLDER);
      assert.strictEqual(await page.isDisabled('#resume-state-go'), false);
      await page.fill('#resume-folder', './models/other');
      assert.strictEqual(await page.isDisabled('#resume-state-go'), true);
    });
  } finally { server.close(); }
});

test('G14: 検査の通信が失敗したら再開ボタンを押せず、理由を出す', async () => {
  const state = { seen: [], fail: '再開の状態ファイル（resume_state.json）が見つかりません' };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await checkWith(page, FOLDER);
      assert.strictEqual(await page.isDisabled('#resume-state-go'), true);
      assert.match((await page.innerText('#resume-state-msg')).trim(), /再開の状態を調べられません/);
    });
  } finally { server.close(); }
});

test('G14: フォルダが空なら検査を送らず、案内を出す', async () => {
  const state = { seen: [], result: { ok: true, errors: [] } };
  const { server, port } = await start(state);
  try {
    await withPage(port, async (page) => {
      await page.click('#resume-state-check');
      await page.waitForFunction(() => document.getElementById('resume-state-msg').textContent === '再開するフォルダを入れてください');
      assert.strictEqual(state.seen.filter((x) => x.name === 'resume_state_check').length, 0);
      assert.strictEqual(await page.isDisabled('#resume-state-go'), true);
    });
  } finally { server.close(); }
});
