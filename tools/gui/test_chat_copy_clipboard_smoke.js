// チャットの発言ごとの「コピー」（W45・X76）を、Chromium の実機で確かめる煙試験。
// 確かめること: 利用者の発言と返答の「コピー」を押すと、ボタンの文字が「コピーしました」になり、
// クリップボードの文字列が発言の本文（改行だけ LF に揃えたもの）と一致すること。
// 注意: 画面は http://localhost の経路で開く（gui.test だと安全な文脈でなく navigator.clipboard が無いため）。クリップボードの読み書きは context に clipboard-read と clipboard-write の権限を与えて確かめる。
//       画面と静的ファイルは page.route で gui/ から返し、API（/package・/resources）は stub にする。実モデルの応答は使わない。
// 実行: cd tools/gui && timeout 200 node test_chat_copy_clipboard_smoke.js --trace off
// 出力: 発言ごとの PASS/FAIL と、最後に件数の一行。失敗があれば終了コード 1。

'use strict';
const path = require('path');
const fs = require('fs');
const { chromium } = require('playwright');

const GUI_DIR = path.resolve(__dirname, '..', '..', 'gui');
const ORIGIN = 'http://localhost';
const USER_TEXT = '試験の文です（コピー確認）';
// Markdown の記号と複数行を含む返答。コピーは生の本文を使うので、記号は消えずに残るはず。
const STUB_REPLY = '## 試験の返答\n- **太字**の項目\n本文 `code` と <b>タグ</b>\n最後の行';
const COPIED_LABEL = 'コピーしました';
const REPLY_HEADING = '試験の返答';

// {"責務":"gui/ 内の画面と静的ファイルを、要求パスに対応づけて返す（外へ出ない・.. を拒む）","処理":["/chat/ なら chat/index.html を返す","/static/ なら gui/chat/ の同じ相対パスを返す（.. を含むものは 404）","どちらでもない・無いファイルは null、404 を返す"],"引数":{"pathname":"要求の URL のパス"},"戻り値":"{status, contentType, body} または null（静的ファイルでも画面でもない）"}
function staticReply(pathname) {
  if (pathname === '/chat/') {
    return { status: 200, contentType: 'text/html; charset=utf-8', body: fs.readFileSync(path.join(GUI_DIR, 'chat', 'index.html')) };
  }
  const prefix = '/static/';
  if (!pathname.startsWith(prefix)) { return null; }
  const rel = pathname.slice(prefix.length);
  const file = path.join(GUI_DIR, 'chat', rel);
  if (rel.includes('..') || !fs.existsSync(file) || !fs.statSync(file).isFile()) {
    return { status: 404, contentType: 'text/plain', body: 'not found' };
  }
  const types = { '.js': 'application/javascript', '.css': 'text/css', '.html': 'text/html' };
  return { status: 200, contentType: types[path.extname(file)] || 'application/octet-stream', body: fs.readFileSync(file) };
}

// {"責務":"ページの要求を、画面・静的ファイル・API の stub のいずれかで返す（gui.test 以外は中止する）","処理":["gui.test 以外の要求は中止する","画面と静的ファイルは staticReply の結果で返す","/package の POST は固定の返答を、/resources は 404 を返す","それ以外は空の JSON を返す"],"引数":{"page":"対象の Playwright ページ"},"戻り値":"Promise（なし）"}
async function routeRequests(page) {
  await page.route('**/*', (route) => {
    const url = new URL(route.request().url());
    if (url.origin !== ORIGIN) { return route.abort(); }
    const reply = staticReply(url.pathname);
    if (reply) { return route.fulfill(reply); }
    if (url.pathname === '/package' && route.request().method() === 'POST') {
      return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ text: STUB_REPLY, tokens_per_second: 1.0 }) });
    }
    if (url.pathname === '/resources') {
      return route.fulfill({ status: 404, contentType: 'application/json', body: '{"error":"stub"}' });
    }
    return route.fulfill({ status: 200, contentType: 'application/json', body: '{}' });
  });
}

// {"責務":"発言の「コピー」を押し、ボタンの表示とクリップボードの文字列が本文と一致するかを確かめる","処理":["該当する発言の行の「コピー」ボタンを押す","ボタンの文字が「コピーしました」になるまで待つ","navigator.clipboard.readText() でクリップボードの文字列を読む","本文を LF に揃えた期待値と比べる"],"引数":{"page":"チャット画面のページ","role":"user か bot","expected":"発言の本文（LF に揃えた期待値）"},"戻り値":"Promise（{name, ok, actual}）","副作用":"クリップボードの中身を書き換える"}
async function checkCopy(page, role, expected) {
  const button = page.locator(`#log .msg-row.${role} .msg-copy`).last();
  await button.click();
  // 表示が「コピーしました」になるのを待つ（失敗の文字のままなら、待ち切れた後に FAIL になる）
  await page.waitForFunction(
    ([r, label]) => {
      const b = Array.from(document.querySelectorAll('#log .msg-row.' + r + ' .msg-copy')).pop();
      return !!b && b.textContent === label;
    },
    [role, COPIED_LABEL],
    { timeout: 5000 }
  ).catch(() => {});
  const label = await button.textContent();
  const actual = await page.evaluate(() => navigator.clipboard.readText());
  const ok = label === COPIED_LABEL && actual === expected;
  return { name: role === 'user' ? '利用者の発言' : '返答', ok, label, actual };
}

// {"責務":"チャット画面で文を送り、返答が出た後で利用者の発言と返答の両方をコピーして確かめる","処理":["context に clipboard-read と clipboard-write の権限を与えて開く","stub 経由で文を送り、返答の表示を待つ","利用者の発言と返答のそれぞれで checkCopy を行う","結果を一行ずつ表示する"],"引数":{"browser":"Browser"},"戻り値":"Promise（失敗の件数）"}
async function runChecks(browser) {
  const context = await browser.newContext({ permissions: ['clipboard-read', 'clipboard-write'], viewport: { width: 1000, height: 800 } });
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  await routeRequests(page);
  await page.goto(`${ORIGIN}/chat/`, { waitUntil: 'load' });
  await page.fill('#input', USER_TEXT);
  await page.click('#send');
  // 返答は Markdown の見出しとして出るので、見出しの文字が一覧に入るのを待つ
  await page.waitForFunction(
    (t) => document.getElementById('log') && document.getElementById('log').textContent.includes(t),
    REPLY_HEADING,
    { timeout: 15000 }
  );
  const results = [
    await checkCopy(page, 'user', USER_TEXT),
    await checkCopy(page, 'bot', STUB_REPLY.replace(/\r\n?/g, '\n')),
  ];
  await context.close();
  let failed = 0;
  for (const r of results) {
    if (!r.ok) { failed += 1; }
    const detail = r.ok ? '' : ` ボタン: ${r.label} / 読めた文字列: ${JSON.stringify(r.actual)}`;
    console.log(`${r.ok ? 'PASS' : 'FAIL'} ${r.name}のコピー${detail}`);
  }
  if (errors.length) { console.log(`FAIL ページのエラー: ${errors.slice(0, 3).join(' | ')}`); failed += 1; }
  return failed;
}

// {"責務":"ブラウザを既定の chromium.launch() で起動して、コピーの煙試験を回し、失敗の件数を表示する","処理":["既定の設定で chromium.launch() を呼ぶ","runChecks で発言のコピーを確かめる","ブラウザを閉じ、件数を一行で表示する"],"戻り値":"Promise（失敗の件数）"}
async function main() {
  const browser = await chromium.launch();
  let failed = 0;
  try {
    failed = await runChecks(browser);
  } finally {
    await browser.close();
  }
  console.log(`チャットのコピーの煙試験: 2 件中 失敗 ${failed} 件`);
  return failed;
}

main().then((failed) => { process.exitCode = failed ? 1 : 0; }).catch((e) => { console.error(e); process.exitCode = 1; });
