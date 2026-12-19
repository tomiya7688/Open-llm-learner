// 学習・チャット・エージェントの 3 画面を Chromium で開き、主要な欄が見えてコンソールにエラーが無いかを確かめる煙試験（W46）。
// 実行: cd tools/gui && timeout 200 node test_screen_smoke.js --trace off
// 注意: --trace off は既定の動作（トレースは一切取らない）。画面と静的ファイルは page.route で gui/ から返し、API（/ops/・/resources など）は空の応答に差し替える。
// 出力: 画面ごとの PASS/FAIL と、最後に件数の一行。失敗があれば終了コード 1。

'use strict';
const path = require('path');
const fs = require('fs');
const { chromium } = require('playwright');

const GUI_DIR = path.resolve(__dirname, '..', '..', 'gui');
const ORIGIN = 'http://gui.test';
const FALLBACK_EXECUTABLE = '/opt/pw-browsers/chromium';

// 画面ごとの確認内容: 開く経路、静的ファイルの置き場（画面の script が読む接頭辞と実ディレクトリ）、主要な欄（セレクタ）。
const SCREENS = [
  {
    name: '学習',
    page: '/learn/',
    html: 'learn/index.html',
    statics: [['/learn/static/', 'learn']],
    mustBeVisible: ['#train-form', '#t-dataset', '#env-summary'],
  },
  {
    name: 'チャット',
    page: '/chat/',
    html: 'chat/index.html',
    statics: [['/static/', 'chat']],
    mustBeVisible: ['#log', '#form', '#input'],
  },
  {
    name: 'エージェント',
    page: '/agent/',
    html: 'agent/index.html',
    statics: [['/agent/static/', 'agent']],
    mustBeVisible: ['#agent-form', '#a-goal', '#a-run'],
  },
];

// {"責務":"Chromium を既定の設定で起動し、失敗した時だけ用意済みの実行ファイルで起動し直す","処理":["既定の chromium.launch() を試す","失敗したら executablePath と --no-sandbox で起動する"],"戻り値":"Promise（Browser）"}
async function launchBrowser() {
  try {
    return await chromium.launch();
  } catch (defaultErr) {
    return await chromium.launch({ executablePath: FALLBACK_EXECUTABLE, args: ['--no-sandbox'] });
  }
}

// {"責務":"要求パスを gui/ 内の実ファイルへ対応づけ、画面の HTML と静的ファイルを返す","処理":["画面の経路なら対応する index.html を返す","静的接頭辞なら対応するディレクトリ内のファイルを返す（.. を含むものは拒む）","どちらでもない・無いファイルは 404 とする"],"引数":{"pathname":"要求の URL のパス","screen":"SCREENS の要素"},"戻り値":"{status, contentType, body}"}
function staticReply(pathname, screen) {
  if (pathname === screen.page) {
    return { status: 200, contentType: 'text/html; charset=utf-8', body: fs.readFileSync(path.join(GUI_DIR, screen.html)) };
  }
  for (const [prefix, dir] of screen.statics) {
    if (!pathname.startsWith(prefix)) { continue; }
    const rel = pathname.slice(prefix.length);
    if (rel.includes('..')) { return { status: 404, contentType: 'text/plain', body: 'not found' }; }
    const file = path.join(GUI_DIR, dir, rel);
    if (!fs.existsSync(file) || !fs.statSync(file).isFile()) { return { status: 404, contentType: 'text/plain', body: 'not found' }; }
    const types = { '.js': 'application/javascript', '.css': 'text/css', '.html': 'text/html' };
    return { status: 200, contentType: types[path.extname(file)] || 'application/octet-stream', body: fs.readFileSync(file) };
  }
  return null;
}

// {"責務":"ページの要求を、画面の HTML・静的ファイル・API の空応答のいずれかで返す","処理":["gui.test 以外の要求は中止する","画面と静的ファイルは staticReply の結果で返す","それ以外（API など）は 200 の空 JSON で返す"],"引数":{"page":"対象の Playwright ページ","screen":"SCREENS の要素"},"戻り値":"Promise（なし）"}
async function routeRequests(page, screen) {
  await page.route('**/*', (route) => {
    const url = new URL(route.request().url());
    if (url.origin !== ORIGIN) { return route.abort(); }
    const reply = staticReply(url.pathname, screen);
    if (reply) { return route.fulfill(reply); }
    return route.fulfill({ status: 200, contentType: 'application/json', body: '{}' });
  });
}

// {"責務":"1 画面を開き、主要な欄が見えるかとコンソールエラーの有無を確かめる","処理":["コンソールのエラーと未処理の例外を集める","画面を開いて読み込みを待つ","主要な欄ごとに可視かを調べる","エラーが一つも無く欄が全て見えれば PASS とする"],"引数":{"browser":"Browser","screen":"SCREENS の要素"},"戻り値":"Promise（{name, ok, missing, errors}）"}
async function checkScreen(browser, screen) {
  const page = await browser.newPage();
  const errors = [];
  page.on('console', (msg) => { if (msg.type() === 'error') { errors.push(msg.text()); } });
  page.on('pageerror', (e) => errors.push(String(e)));
  await routeRequests(page, screen);
  await page.goto(ORIGIN + screen.page, { waitUntil: 'load' });
  const missing = [];
  for (const sel of screen.mustBeVisible) {
    const visible = await page.locator(sel).first().isVisible().catch(() => false);
    if (!visible) { missing.push(sel); }
  }
  await page.close();
  return { name: screen.name, ok: missing.length === 0 && errors.length === 0, missing, errors };
}

// {"責務":"JSON の応答（200）を作る","引数":{"obj":"応答にする値"},"戻り値":"page.route の fulfill に渡す {status, contentType, body}"}
function jsonReply(obj) {
  return { status: 200, contentType: 'application/json', body: JSON.stringify(obj) };
}

// {"責務":"エージェントの「止める」ボタンを実機で確かめる。実行中の agent_run は応答せず保留し、止めると agent_interrupt が送られて「中断」の結果が出ることを見る（W36・X75）","処理":["agent_run の要求を保留し、agent_interrupt が来たら保留を「中断」の結果で返す","実行欄に入力して実行し、止めるボタンが出て押せるまで待つ","押した後、agent_interrupt が送られ、結果欄に「中断」が出て、止めるボタンが消えれば PASS とする","コンソールのエラーが無いことも確かめる"],"引数":{"browser":"Browser"},"戻り値":"Promise（{name, ok, detail, errors}）"}
async function checkAgentStop(browser) {
  const screen = SCREENS.find((s) => s.name === 'エージェント');
  const page = await browser.newPage();
  const errors = [];
  const ops = [];
  let held = null; // 保留している agent_run の route
  page.on('console', (msg) => { if (msg.type() === 'error') { errors.push(msg.text()); } });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.route('**/*', (route) => {
    const url = new URL(route.request().url());
    if (url.origin !== ORIGIN) { return route.abort(); }
    if (url.pathname === '/ops/agent_run') { ops.push('agent_run'); held = route; return; }
    if (url.pathname === '/ops/agent_interrupt') {
      ops.push('agent_interrupt');
      if (held) { held.fulfill(jsonReply({ result: { status: 'interrupted', steps: [{ tool: 'ngram_generate', note: '中断' }] } })); held = null; }
      return route.fulfill(jsonReply({ result: { accepted: true } }));
    }
    if (url.pathname === '/ops/agent_tools') { return route.fulfill(jsonReply({ result: { tools: ['ngram_generate'] } })); }
    const reply = staticReply(url.pathname, screen);
    if (reply) { return route.fulfill(reply); }
    return route.fulfill(jsonReply({}));
  });

  let ok = false;
  let detail = '';
  try {
    await page.goto(ORIGIN + screen.page, { waitUntil: 'load' });
    await page.fill('#a-goal', 'テスト');
    await page.fill('#a-model', 'models/ng');
    await page.click('#a-run');
    await page.waitForFunction(() => !document.getElementById('a-stop').hidden, null, { timeout: 5000 });
    for (let i = 0; i < 100 && !ops.includes('agent_run'); i += 1) { await new Promise((r) => setTimeout(r, 50)); }
    if (!ops.includes('agent_run')) { throw new Error('agent_run の要求が届いていない'); }
    await page.click('#a-stop');
    await page.waitForFunction(() => /中断/.test(document.getElementById('a-result').textContent), null, { timeout: 5000 });
    const hidden = await page.isHidden('#a-stop');
    const sentInterrupt = ops.includes('agent_interrupt');
    ok = sentInterrupt && hidden && errors.length === 0;
    detail = (sentInterrupt ? '' : ' agent_interrupt が送られていない') + (hidden ? '' : ' 止めるボタンが消えない') + (errors.length ? ` エラー: ${errors.slice(0, 3).join(' | ')}` : '');
  } catch (e) {
    detail = ` 例外: ${String(e && e.message ? e.message : e).split('\n')[0]}`;
  } finally {
    if (held) { try { held.abort(); } catch (e) { /* 既に閉じていれば何もしない */ } }
    await page.close();
  }
  return { name: 'エージェントの停止', ok, detail, errors };
}

// {"責務":"中断の結果の表示を確かめる。停止の確認（checkAgentStop）とは別に、中断の結果が「中断（N ステップ）」の文言で、ステップ数まで正しく出ることを見る（Z95）","処理":["agent_run の要求を保留し、agent_interrupt が来たら 2 ステップの interrupted の結果で返す","実行欄に入力して実行し、止めるボタンが出るまで待つ","止めるボタンを押し、結果欄が「中断（2 ステップ）」と完全に一致するまで待つ","止めるボタンが消え、コンソールのエラーが無ければ PASS とする"],"引数":{"browser":"Browser"},"戻り値":"Promise（{name, ok, detail, errors}）"}
async function checkAgentInterruptedText(browser) {
  const screen = SCREENS.find((s) => s.name === 'エージェント');
  const page = await browser.newPage();
  const errors = [];
  const ops = [];
  let held = null; // 保留している agent_run の route
  const wantText = '中断（2 ステップ）';
  page.on('console', (msg) => { if (msg.type() === 'error') { errors.push(msg.text()); } });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.route('**/*', (route) => {
    const url = new URL(route.request().url());
    if (url.origin !== ORIGIN) { return route.abort(); }
    if (url.pathname === '/ops/agent_run') { ops.push('agent_run'); held = route; return; }
    if (url.pathname === '/ops/agent_interrupt') {
      ops.push('agent_interrupt');
      if (held) {
        const steps = [{ tool: 'ngram_generate', note: '一つ目' }, { tool: 'ngram_generate', note: '二つ目' }];
        held.fulfill(jsonReply({ result: { status: 'interrupted', steps } }));
        held = null;
      }
      return route.fulfill(jsonReply({ result: { accepted: true } }));
    }
    if (url.pathname === '/ops/agent_tools') { return route.fulfill(jsonReply({ result: { tools: ['ngram_generate'] } })); }
    const reply = staticReply(url.pathname, screen);
    if (reply) { return route.fulfill(reply); }
    return route.fulfill(jsonReply({}));
  });

  let ok = false;
  let detail = '';
  try {
    await page.goto(ORIGIN + screen.page, { waitUntil: 'load' });
    await page.fill('#a-goal', 'テスト');
    await page.fill('#a-model', 'models/ng');
    await page.click('#a-run');
    await page.waitForFunction(() => !document.getElementById('a-stop').hidden, null, { timeout: 5000 });
    for (let i = 0; i < 100 && !ops.includes('agent_run'); i += 1) { await new Promise((r) => setTimeout(r, 50)); }
    if (!ops.includes('agent_run')) { throw new Error('agent_run の要求が届いていない'); }
    await page.click('#a-stop');
    await page.waitForFunction((t) => document.getElementById('a-result').textContent === t, wantText, { timeout: 5000 });
    const got = await page.textContent('#a-result');
    const hidden = await page.isHidden('#a-stop');
    const sentInterrupt = ops.includes('agent_interrupt');
    ok = sentInterrupt && got === wantText && hidden && errors.length === 0;
    detail = (sentInterrupt ? '' : ' agent_interrupt が送られていない') + (got === wantText ? '' : ` 結果が「${wantText}」でない: ${got}`) + (hidden ? '' : ' 止めるボタンが消えない') + (errors.length ? ` エラー: ${errors.slice(0, 3).join(' | ')}` : '');
  } catch (e) {
    detail = ` 例外: ${String(e && e.message ? e.message : e).split('\n')[0]}`;
  } finally {
    if (held) { try { held.abort(); } catch (e) { /* 既に閉じていれば何もしない */ } }
    await page.close();
  }
  return { name: 'エージェントの中断の結果', ok, detail, errors };
}

// {"責務":"3 画面の煙試験と、エージェントの停止と中断の結果の確認を順に回し、結果を表示して失敗の件数を返す","処理":["ブラウザを起動する","各画面を checkScreen で確かめ、一行ずつ表示する","エージェントの停止を checkAgentStop で確かめ、一行表示する","エージェントの中断の結果を checkAgentInterruptedText で確かめ、一行表示する","ブラウザを閉じる","失敗の件数を返す"],"戻り値":"Promise（失敗の件数）"}
async function main() {
  const browser = await launchBrowser();
  let failed = 0;
  try {
    for (const screen of SCREENS) {
      const r = await checkScreen(browser, screen);
      if (!r.ok) { failed += 1; }
      const detail = (r.missing.length ? ` 欄なし: ${r.missing.join(', ')}` : '') + (r.errors.length ? ` エラー: ${r.errors.slice(0, 3).join(' | ')}` : '');
      console.log(`${r.ok ? 'PASS' : 'FAIL'} ${r.name}${detail}`);
    }
    const stop = await checkAgentStop(browser);
    if (!stop.ok) { failed += 1; }
    console.log(`${stop.ok ? 'PASS' : 'FAIL'} ${stop.name}${stop.detail}`);
    const interrupted = await checkAgentInterruptedText(browser);
    if (!interrupted.ok) { failed += 1; }
    console.log(`${interrupted.ok ? 'PASS' : 'FAIL'} ${interrupted.name}${interrupted.detail}`);
  } finally {
    await browser.close();
  }
  console.log(`画面の煙試験: ${SCREENS.length + 2} 件中 失敗 ${failed} 件`);
  return failed;
}

main().then((failed) => { process.exitCode = failed ? 1 : 0; }).catch((e) => { console.error(e); process.exitCode = 1; });
