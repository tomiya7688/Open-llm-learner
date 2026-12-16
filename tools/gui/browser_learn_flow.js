// 学習画面の補助機能の実操作試験（V4107）。
// 確かめること: 補助機能で「勝敗の集計」を選び、勝敗の列を入れて実行すると、結果の表が出ること。
// 注意: この試験は UI の経路だけを見る。ローカル API（/ops/<名前>・/resources）は動いていない前提で、
//       page.route で応答を作って差し替えている（stub）。実際の集計の正しさは確かめていない。
// 実行: cd tools/gui && timeout 200 node browser_learn_flow.js
// 出力: PASS または FAIL の一行。画面の写真は /tmp/claude-0/s/751808918386/scratchpad に保存する。

const path = require('path');
const fs = require('fs');
const net = require('net');
const { spawn } = require('child_process');
const { chromium } = require('playwright');

const GUI_DIR = path.resolve(__dirname, '..', '..', 'gui');
const SHOT_DIR = '/tmp/claude-0/s/751808918386/scratchpad';
const INPUT_RESULTS = '["win", "loss", "win"]';
// stub の結果: 勝敗の集計の表（列は win・loss・draw を含む）
const STUB_RESULT = [{ win: 2, loss: 1, draw: 0 }];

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

// {"責務":"学習画面で勝敗の集計を入力・実行し、stub の結果の表が出ることを確かめる","処理":["静的サーバーを起動する","API（/ops/・/resources）を page.route で stub する","learn/index.html を開き、補助機能の操作対象を勝敗の集計にする","勝敗の列を入れて実行ボタンを押す","結果の表（#util-table の table）が出るまで待つ","画面の写真を保存する"],"戻り値":"Promise（なし。失敗は例外）","副作用":"ブラウザとサーバーを起動し、終了時に両方を止める"}
async function main() {
  fs.mkdirSync(SHOT_DIR, { recursive: true });
  const { proc, base } = await startServer();
  let browser;
  try {
    browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--no-sandbox'] });
    const context = await browser.newContext({ deviceScaleFactor: 1, viewport: { width: 1000, height: 900 } });
    const page = await context.newPage();

    // stub: 勝敗の集計だけ固定の結果を返し、それ以外の op は失敗の応答にする（画面の起動時の確認を妨げないため）
    await page.route('**/*', async (route) => {
      const url = new URL(route.request().url());
      if (url.origin !== base) { return route.abort(); }
      const stat = staticReply(url.pathname);
      if (stat) { return route.fulfill(stat); }
      if (url.pathname === '/ops/utility_win_record' && route.request().method() === 'POST') {
        return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ result: STUB_RESULT }) });
      }
      if (url.pathname.startsWith('/ops/')) {
        return route.fulfill({ status: 500, contentType: 'application/json', body: '{"error":"stub"}' });
      }
      if (url.pathname === '/resources') {
        return route.fulfill({ status: 404, contentType: 'application/json', body: '{"error":"stub"}' });
      }
      return route.continue();
    });

    await page.goto(`${base}/learn/index.html`, { waitUntil: 'domcontentloaded' });
    await page.selectOption('#util-op', 'utility_win_record');
    await page.waitForSelector('#util-f-results', { state: 'attached', timeout: 10000 });
    await page.fill('#util-f-results', INPUT_RESULTS);
    await page.click('#util-run');
    await page.waitForSelector('#util-table table', { state: 'attached', timeout: 15000 });
    const headers = await page.$$eval('#util-table table th', (ths) => ths.map((th) => th.textContent.trim()));
    if (!headers.includes('win') || !headers.includes('loss')) {
      throw new Error('結果の表の見出しが期待と違います: ' + headers.join(','));
    }
    const cells = await page.$$eval('#util-table table td', (tds) => tds.map((td) => td.textContent.trim()));
    if (!cells.includes('2')) { throw new Error('結果の表に stub の値（2）がありません'); }
    await page.screenshot({ path: path.join(SHOT_DIR, 'learn_flow.png') });
    console.log('PASS: 学習画面の補助機能（勝敗の集計）の実行と結果の表（stub）');
  } finally {
    if (browser) { await browser.close(); }
    proc.kill();
  }
}

main().catch((e) => {
  console.log('FAIL: 学習画面の補助機能（勝敗の集計）の実行と結果の表（stub）');
  console.log(String(e && e.message ? e.message : e));
  process.exitCode = 1;
});
