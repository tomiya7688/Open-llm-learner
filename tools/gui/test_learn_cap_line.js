// 学習画面の結果欄に出す、チェックポイント上限で消した件数の一行（Z135）の試験。一時サーバーで gui/learn を配り、window.LearnApp.capRemovedLine を呼ぶ。
// 確かめること: 消した件数が 0（checkpoint_cap が無い・delete が空）なら何も出さない（空文字）、
// 消した件数が 2 なら『上限のため古いチェックポイントを 2 件消しました。』と出す、
// 複数の checkpoint_cap の行は件数を足す、checkpoint_cap 以外の行は数えない、壊れた行でも落ちない。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');

// {"責務":"gui/learn を配る一時サーバーを起動する（/ops/* は使わない。この試験は画面の関数だけを呼ぶ）","戻り値":"Promise<{server,port}>"}
function startLearn() {
  const server = http.createServer((req, res) => {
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

// {"責務":"画面を開き、LearnApp.capRemovedLine に events を渡した結果を返す","引数":{"port":"ポート","events":"学習の EVENT 行の列"},"戻り値":"Promise<string>"}
async function capLine(port, events) {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/learn/`);
    return await page.evaluate((ev) => window.LearnApp.capRemovedLine(ev), events);
  } finally { await browser.close(); }
}

test('Z135: 消した件数が 0 なら何も出さない（checkpoint_cap の行が無い）', async () => {
  const { server, port } = await startLearn();
  try {
    assert.strictEqual(await capLine(port, []), '');
    assert.strictEqual(await capLine(port, [{ name: 'step', data: { step: 1 } }]), '');
    assert.strictEqual(await capLine(port, undefined), '');
  } finally { server.close(); }
});

test('Z135: delete が空の checkpoint_cap は 0 件として何も出さない', async () => {
  const { server, port } = await startLearn();
  try {
    assert.strictEqual(await capLine(port, [{ name: 'checkpoint_cap', data: { delete: [] } }]), '');
  } finally { server.close(); }
});

test('Z135: 消した件数が 2 なら、一行で『上限のため古いチェックポイントを 2 件消しました。』を出す', async () => {
  const { server, port } = await startLearn();
  try {
    const events = [{ name: 'step', data: { step: 10 } }, { name: 'checkpoint_cap', data: { delete: ['step_000001.pt', 'step_000002.pt'] } }];
    const line = await capLine(port, events);
    assert.strictEqual(line, '上限のため古いチェックポイントを 2 件消しました。');
    assert.ok(!line.includes('\n'), '一行でなければならない');
  } finally { server.close(); }
});

test('Z135: 複数の checkpoint_cap の行は件数を足す。checkpoint_cap 以外の行は数えない', async () => {
  const { server, port } = await startLearn();
  try {
    const events = [
      { name: 'checkpoint_cap', data: { delete: ['a.pt'] } },
      { name: 'checkpoint_warning', data: { delete: ['x.pt', 'y.pt', 'z.pt'] } },
      { name: 'checkpoint_cap', data: { delete: ['b.pt'] } },
      null,
      { name: 'checkpoint_cap', data: 'broken' },
    ];
    assert.strictEqual(await capLine(port, events), '上限のため古いチェックポイントを 2 件消しました。');
  } finally { server.close(); }
});
