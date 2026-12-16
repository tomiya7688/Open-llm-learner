// チャット画面の実操作試験（V4106）。
// 確かめること: 入力欄に文を入れて送信すると、応答の文が発言の一覧に出ること。
// 注意: この試験は UI の経路だけを見る。ローカル API（/package・/resources）は動いていない前提で、
//       page.route で応答を作って差し替えている（stub）。実モデルや実機の応答は確かめていない。
// 実行: cd tools/gui && timeout 200 node browser_chat_flow.js
// 出力: PASS または FAIL の一行。画面の写真は /tmp/claude-0/s/751808918386/scratchpad に保存する。

const path = require('path');
const fs = require('fs');
const net = require('net');
const { spawn } = require('child_process');
const { chromium } = require('playwright');

const GUI_DIR = path.resolve(__dirname, '..', '..', 'gui');
const SHOT_DIR = '/tmp/claude-0/s/751808918386/scratchpad';
const STUB_REPLY = 'これは試験用の応答です（stub）';
const USER_TEXT = '試験の文です';

// {"責務":"画面の静的ファイル（/static/ と /learn/static/）を gui/ の対応する場所から返す（本物のサーバーの配り方の代わり）","処理":["/static/ の後ろを gui/chat/ の同じ相対パスとして読む","/learn/static/ の後ろを gui/learn/ の同じ相対パスとして読む","ファイルが無ければ 404 を返す"],"引数":{"pathname":"要求のパス"},"戻り値":"{status, contentType, body} または null（静的ファイルの要求ではない）"}
function staticReply(pathname) {
  let rel = null;
  let root = null;
  if (pathname.startsWith('/static/')) { root = path.join(GUI_DIR, 'chat'); rel = pathname.slice('/static/'.length); }
  else if (pathname.startsWith('/learn/static/')) { root = path.join(GUI_DIR, 'learn'); rel = pathname.slice('/learn/static/'.length); }
  if (rel === null || rel.includes('..')) { return null; }
  const file = path.join(root, rel);
  if (!fs.existsSync(file) || !fs.statSync(file).isFile()) { return { status: 404, contentType: 'text/plain', body: 'not found' }; }
  const types = { '.js': 'application/javascript', '.css': 'text/css', '.html': 'text/html' };
  return { status: 200, contentType: types[path.extname(file)] || 'application/octet-stream', body: fs.readFileSync(file) };
}

// {"責務":"空いている TCP ポートを一つ選ぶ","処理":["port 0 で一時的に待ち受け、割り当てられた番号を返す","待ち受けを閉じる"],"戻り値":"Promise（ポート番号）"}
function freePort() {
  return new Promise((resolve, reject) => {
    const srv = net.createServer();
    srv.unref();
    srv.on('error', reject);
    srv.listen(0, '127.0.0.1', () => {
      const port = srv.address().port;
      srv.close(() => resolve(port));
    });
  });
}

// {"責務":"gui/ を配る静的サーバーを、空いたポートで別プロセスとして起動する","処理":["python3 -m http.server を gui/ を根にして起動する","起動を待つ（ポートに接続できるまで）"],"戻り値":"Promise（{proc, base}）"}
async function startServer() {
  const port = await freePort();
  const proc = spawn('python3', ['-m', 'http.server', String(port), '--bind', '127.0.0.1', '--directory', GUI_DIR], { stdio: 'ignore' });
  const base = `http://127.0.0.1:${port}`;
  for (let i = 0; i < 50; i++) {
    const ok = await new Promise((resolve) => {
      const s = net.connect(port, '127.0.0.1');
      s.on('connect', () => { s.destroy(); resolve(true); });
      s.on('error', () => resolve(false));
    });
    if (ok) { return { proc, base }; }
    await new Promise((r) => setTimeout(r, 100));
  }
  proc.kill();
  throw new Error('静的サーバーが起動しませんでした');
}

// {"責務":"チャット画面で文を送り、stub の応答が発言の一覧に出ることを確かめる","処理":["静的サーバーを起動する","API（/package・/resources）を page.route で stub する","chat/index.html を開き、入力・送信する","発言の一覧（#log）に stub の応答の文が出るまで待つ","画面の写真を保存する"],"戻り値":"Promise（なし。失敗は例外）","副作用":"ブラウザとサーバーを起動し、終了時に両方を止める"}
async function main() {
  fs.mkdirSync(SHOT_DIR, { recursive: true });
  const { proc, base } = await startServer();
  let browser;
  try {
    browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--no-sandbox'] });
    const context = await browser.newContext({ deviceScaleFactor: 1, viewport: { width: 1000, height: 800 } });
    const page = await context.newPage();

    // stub: 本物の API の代わりに、固定の応答を返す（UI の経路の試験のため）
    await page.route('**/*', async (route) => {
      const url = new URL(route.request().url());
      if (url.origin !== base) { return route.abort(); }
      const stat = staticReply(url.pathname);
      if (stat) { return route.fulfill(stat); }
      if (url.pathname === '/package' && route.request().method() === 'POST') {
        return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ text: STUB_REPLY, tokens_per_second: 1.0 }) });
      }
      if (url.pathname === '/resources') {
        return route.fulfill({ status: 404, contentType: 'application/json', body: '{"error":"stub"}' });
      }
      return route.continue();
    });

    await page.goto(`${base}/chat/index.html`, { waitUntil: 'domcontentloaded' });
    await page.fill('#input', USER_TEXT);
    await page.click('#send');
    await page.waitForFunction(
      (t) => document.getElementById('log') && document.getElementById('log').textContent.includes(t),
      STUB_REPLY,
      { timeout: 15000 }
    );
    const log = await page.textContent('#log');
    if (!log.includes(USER_TEXT)) { throw new Error('送った文が発言の一覧に出ていません'); }
    await page.screenshot({ path: path.join(SHOT_DIR, 'chat_flow.png') });
    console.log('PASS: チャットの入力・送信・応答の表示（stub）');
  } finally {
    if (browser) { await browser.close(); }
    proc.kill();
  }
}

main().catch((e) => {
  console.log('FAIL: チャットの入力・送信・応答の表示（stub）');
  console.log(String(e && e.message ? e.message : e));
  process.exitCode = 1;
});
