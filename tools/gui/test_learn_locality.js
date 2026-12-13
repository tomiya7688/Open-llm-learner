// 学習画面の機密の表示（U1316）の試験。判定の文言を画面に出す。
// 確かめること:
//   1. 画面の文言（app.js の LOCALITY_WARNING）と判定の文言（data_locality.py）が一致する。
//   2. 既定の一覧（外部へ送る設定が無い）の時は、表示の行が空で隠れている。
//   3. 外部へ送る設定がある時は、警告の文言が表示される。
//   4. 画面の判定（localityWarning）は data_locality.external_send_warning と同じ結果になる。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');
const { chromium } = require('playwright');

const ROOT = path.join(__dirname, '..', '..');
const LEARN_DIR = path.join(ROOT, 'gui', 'learn');
const APP_JS = path.join(LEARN_DIR, 'app.js');
const PY_LOCALITY = path.join(ROOT, 'core', 'cmd', 'mods', 'train', 'data_locality.py');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };

/**
 * {"責務":"data_locality.py の LOCALITY_WARNING の文字列を取り出す","戻り値":"文字列（見つからない時は null）"}
 */
function pyWarning() {
  const src = fs.readFileSync(PY_LOCALITY, 'utf8');
  const m = src.match(/^LOCALITY_WARNING\s*=\s*"([^"]*)"/m);
  return m ? m[1] : null;
}

/**
 * {"責務":"app.js の LOCALITY_WARNING の文字列を取り出す","戻り値":"文字列（見つからない時は null）"}
 */
function appWarning() {
  const src = fs.readFileSync(APP_JS, 'utf8');
  const m = src.match(/var LOCALITY_WARNING\s*=\s*"([^"]*)"/);
  return m ? m[1] : null;
}

/**
 * {"責務":"data_locality.py の external_send_warning を Python で呼び、結果を返す（既定の一覧、または渡した一覧）","引数":{"settings":"外部送信の設定の名前の配列（省略時は既定の一覧）"},"戻り値":"判定の文字列","副作用":{"プロセス":"python3 を一時的に起動する（ファイルは書かない）"},"エラー":"python3 が失敗すると例外"}
 */
function pyJudge(settings) {
  const code = 'import json,sys;sys.path.insert(0,sys.argv[1]);import data_locality as d;'
    + 'a=json.loads(sys.argv[2]);print(json.dumps(d.external_send_warning(None if a is None else tuple(a)),ensure_ascii=False))';
  const dir = path.join(ROOT, 'core', 'cmd', 'mods', 'train');
  const r = spawnSync('python3', ['-I', '-c', code, dir, JSON.stringify(settings === undefined ? null : settings)], { encoding: 'utf8' });
  assert.strictEqual(r.status, 0, 'python3 の呼び出しに失敗: ' + r.stderr);
  return JSON.parse(r.stdout);
}

/**
 * {"責務":"gui/learn を配る一時サーバーを起動する","戻り値":"Promise<{server,port}>"}
 */
function start() {
  const server = http.createServer((req, res) => {
    if (req.method === 'POST') { res.writeHead(200, { 'Content-Type': 'application/json' }); res.end('{}'); return; }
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

test('画面の文言と判定の文言（data_locality.py）が一致する', () => {
  const py = pyWarning();
  assert.ok(py && py.length > 0, 'data_locality.py の LOCALITY_WARNING が読めない');
  assert.strictEqual(appWarning(), py, '画面の LOCALITY_WARNING が data_locality.py と一致しない');
});

test('既定の一覧は Python と同じく空で、既定の判定は空文字', () => {
  assert.strictEqual(pyJudge(), '');
  const src = fs.readFileSync(APP_JS, 'utf8');
  assert.ok(/var EXTERNAL_SEND_SETTINGS\s*=\s*\[\]\s*;/.test(src), '画面の既定の一覧が空でない');
});

test('画面の判定は Python の判定と同じ結果になる（空・一つ以上）', async () => {
  const { server, port } = await start();
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/learn/`);
    const cases = [[], ['chat_loopback'], ['a', 'b']];
    for (const s of cases) {
      const ui = await page.evaluate((arg) => window.LearnApp.localityWarning(arg), s);
      assert.strictEqual(ui, pyJudge(s), '一覧 ' + JSON.stringify(s) + ' の判定が一致しない');
    }
  } finally {
    await browser.close();
    server.close();
  }
});

test('外部へ送る設定が無い時は、表示の行が空で隠れている', async () => {
  const { server, port } = await start();
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/learn/`);
    const note = page.locator('#locality-note');
    assert.strictEqual(await note.count(), 1, '#locality-note の行が無い');
    assert.strictEqual(await note.isVisible(), false, '設定が無いのに行が見える');
    assert.strictEqual((await note.textContent()).trim(), '', '設定が無いのに文言がある');
  } finally {
    await browser.close();
    server.close();
  }
});

test('外部へ送る設定がある時は、警告の文言が表示される', async () => {
  const { server, port } = await start();
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/learn/`);
    const shown = await page.evaluate(() => window.LearnApp.renderLocality(['external_x']));
    const note = page.locator('#locality-note');
    assert.strictEqual(await note.isVisible(), true, '設定があるのに行が見えない');
    assert.strictEqual((await note.textContent()).trim(), pyWarning(), '警告の文言が一致しない');
    assert.strictEqual(shown, pyWarning());
    // 設定が無くなれば、また隠れる
    await page.evaluate(() => window.LearnApp.renderLocality([]));
    assert.strictEqual(await note.isVisible(), false, '設定が無くなっても行が残る');
  } finally {
    await browser.close();
    server.close();
  }
});
