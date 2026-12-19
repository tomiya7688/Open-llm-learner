// エージェント画面の中断の文言「中断（N ステップ）」の反例試験（Z107）。
// test_screen_smoke.js の checkAgentInterruptedText と同じ考え方で、文言や件数が違う偽の結果を返すと、
// 確認が失敗（ok が false）になることを確かめる。正の対照（正しい結果は ok が true）も置いて、試験が常に失敗していないことを示す。
'use strict';
const { test, before, after } = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const AGENT_DIR = path.join(__dirname, '..', '..', 'gui', 'agent');
const WANT_TEXT = '中断（2 ステップ）'; // 正しい中断の文言（test_screen_smoke.js と同じ）

let server = null;
let browser = null;
let heldRun = null; // 保留している agent_run の応答
let fakeStatus = 'interrupted'; // 中断の op で返す偽の結果の状態
let fakeSteps = 2; // 中断の op で返すステップ数

// {"責務":"gui/agent を配り、agent_run は応答を保留し、agent_interrupt が来たら設定された偽の結果を返す一時サーバーを起動する","副作用":"サーバーとブラウザを起動する"}
before(async () => {
  server = http.createServer((req, res) => {
    if (req.method === 'POST' && req.url.startsWith('/ops/')) {
      req.resume();
      req.on('end', () => {
        if (req.url === '/ops/agent_tools') {
          res.writeHead(200, { 'Content-Type': 'application/json' });
          res.end(JSON.stringify({ result: { tools: ['ngram_generate'] } }));
          return;
        }
        if (req.url === '/ops/agent_interrupt') {
          res.writeHead(200, { 'Content-Type': 'application/json' });
          res.end(JSON.stringify({ result: { accepted: true } }));
          if (heldRun) {
            const steps = Array.from({ length: fakeSteps }, () => ({ tool: 'ngram_generate', note: '段' }));
            heldRun.writeHead(200, { 'Content-Type': 'application/json' });
            heldRun.end(JSON.stringify({ result: { status: fakeStatus, steps } }));
            heldRun = null;
          }
          return;
        }
        // agent_run は応答を返さず待たせる（道具の実行中を模す）
        heldRun = res;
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
});

// {"責務":"ブラウザと一時サーバーを閉じ、保留している応答を捨てる","副作用":"ブラウザとサーバーを終わらせる"}
after(async () => {
  if (heldRun) { try { heldRun.destroy(); } catch (e) { /* 既に閉じていれば何もしない */ } }
  if (browser) { await browser.close(); }
  if (server) { server.closeAllConnections(); server.close(); }
});

// {"責務":"エージェント画面で実行→止めるを行い、結果欄の文言が期待の文言と完全に一致するかを確かめる（checkAgentInterruptedText と同じ手順）","処理":["実行欄に入力して実行し、止めるボタンが出るまで待つ","止めるボタンを押し、結果欄に文字が出るまで待つ","結果欄の文言が期待と完全に一致し、止めるボタンが消えていれば ok とする"],"引数":{"want":"期待する文言","status":"偽の結果の状態","steps":"偽の結果のステップ数"},"戻り値":"Promise（{ok, got, detail}）"}
async function checkInterruptedWording({ want, status, steps }) {
  fakeStatus = status;
  fakeSteps = steps;
  const page = await browser.newPage();
  await page.route('**/*', (route) => {
    const url = new URL(route.request().url());
    if (url.origin !== `http://127.0.0.1:${server.address().port}`) { return route.abort(); }
    return route.continue();
  });
  let ok = false;
  let got = '';
  let detail = '';
  try {
    await page.goto(`http://127.0.0.1:${server.address().port}/`, { waitUntil: 'load' });
    await page.fill('#a-goal', 'テスト');
    await page.fill('#a-model', 'models/ng');
    await page.click('#a-run');
    await page.waitForFunction(() => !document.getElementById('a-stop').hidden, null, { timeout: 5000 });
    await page.click('#a-stop');
    // 結果欄が初期の文言から変わるまで待つ（出なければ例外になり、ok は false のまま）
    await page.waitForFunction(() => document.getElementById('a-result').textContent !== 'まだ実行していません。', null, { timeout: 5000 });
    got = await page.textContent('#a-result');
    const hidden = await page.isHidden('#a-stop');
    ok = got === want && hidden;
    detail = (got === want ? '' : ` 結果が「${want}」でない: ${got}`) + (hidden ? '' : ' 止めるボタンが消えない');
  } catch (e) {
    detail = ` 例外: ${String(e && e.message ? e.message : e).split('\n')[0]}`;
  } finally {
    await page.close();
  }
  return { ok, got, detail };
}

// {"責務":"正の対照。正しい結果（2 ステップの中断）では、期待の文言と一致して確認が通ることを確かめる","処理":["状態 interrupted・2 ステップの偽の結果で確認する","ok が true で、結果欄が「中断（2 ステップ）」と一致することを確かめる"],"引数":{},"戻り値":"なし（assert で失敗を報告する）"}
test('正の対照: 正しい 2 ステップの中断は「中断（2 ステップ）」と一致して通る', async () => {
  const r = await checkInterruptedWording({ want: WANT_TEXT, status: 'interrupted', steps: 2 });
  assert.strictEqual(r.got, WANT_TEXT, `結果の文言が違う: ${r.got}`);
  assert.strictEqual(r.ok, true, `正しい結果が通らない: ${r.detail}`);
});

// {"責務":"反例。ステップ数だけが違う偽の結果（3 ステップ）では、文言が「中断（2 ステップ）」と一致せず、確認が失敗することを確かめる","処理":["状態 interrupted・3 ステップの偽の結果で確認する","ok が false で、結果欄が「中断（3 ステップ）」になることを確かめる"],"引数":{},"戻り値":"なし（assert で失敗を報告する）"}
test('反例: ステップ数が違う「中断（3 ステップ）」は確認が失敗する', async () => {
  const r = await checkInterruptedWording({ want: WANT_TEXT, status: 'interrupted', steps: 3 });
  assert.strictEqual(r.got, '中断（3 ステップ）', `偽の結果の文言が想定と違う: ${r.got}`);
  assert.strictEqual(r.ok, false, '文言が違うのに確認が通ってしまった');
});

// {"責務":"反例。中断ではない別の文言（手数の上限で止まりました）の偽の結果では、中断の文言に一致せず、確認が失敗することを確かめる","処理":["状態 max_steps・2 ステップの偽の結果で確認する","ok が false で、結果欄が中断の文言と違うことを確かめる"],"引数":{},"戻り値":"なし（assert で失敗を報告する）"}
test('反例: 別の文言「手数の上限で止まりました」は中断の確認が失敗する', async () => {
  const r = await checkInterruptedWording({ want: WANT_TEXT, status: 'max_steps', steps: 2 });
  assert.strictEqual(r.got, '手数の上限で止まりました（2 ステップ）', `偽の結果の文言が想定と違う: ${r.got}`);
  assert.notStrictEqual(r.got, WANT_TEXT);
  assert.strictEqual(r.ok, false, '文言が違うのに確認が通ってしまった');
});
