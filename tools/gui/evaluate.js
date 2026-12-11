#!/usr/bin/env node
// GUI の評価機（U392）。gui/chat の画面を Playwright で開き、規則ごとの合否を JSON で出す。
// 規則: (a) 入力欄と送信ボタン、(b) 送信の往復、(c) 色のコントラスト（WCAG AA）、(d) 幅 390px の横スクロール。
// pass になるのは全規則が pass の時だけ。fail も unknown（未確認）も合格にしない。
// 使い方: node evaluate.js [URL またはポート番号]（既定は http://127.0.0.1:8080/）
// 終了コード: pass が真なら 0、偽なら 1。実行そのものが失敗した時は 2。
'use strict';
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const { resolveUrl } = require('./self_review');

const VIEWPORT = { width: 390, height: 844 };
const API_PATH = '/package';
// サーバーが /package を持たない時の応答。この時は不合格ではなく未確認にする
const MISSING_API_STATUS = [404, 405, 501];
const INPUT_SELECTOR = '#form input[type="text"]'; // 発言の入力欄（トークン欄など他の form は含めない）
const SEND_SELECTOR = '#form button[type="submit"], #form input[type="submit"]';
const BOT_SELECTOR = '.msg.bot';
const ROUND_TRIP_TIMEOUT_MS = 5000;
const BOT_WAIT_MS = 3000;
const TEST_MESSAGE = '評価テスト';
const AXE_PATH = require.resolve('axe-core/axe.min.js');

/**
 * {"責務":"規則の結果を同じ形の値にする","処理":["名前・合否・理由を一つのオブジェクトにまとめる"],
 *  "引数":{"name":"規則の名前","status":"pass|fail|unknown","reason":"理由（日本語）"},"戻り値":"{name,status,reason}"}
 */
function rule(name, status, reason) {
  return { name, status, reason };
}

/**
 * {"責務":"規則 (a) 入力欄と送信ボタンが存在するかを判定","処理":["入力欄の有無を見る","送信ボタンの有無を見る","両方あれば pass、無いものを理由に書く"],
 *  "引数":{"dom":"{inputFound:真偽, sendFound:真偽}（DOM から集めた値）"},"戻り値":"規則の結果",
 *  "補足":"判定だけを行い、ブラウザには触らない"}
 */
function ruleControlsExist(dom) {
  const missing = [];
  if (!dom.inputFound) missing.push('入力欄');
  if (!dom.sendFound) missing.push('送信ボタン');
  if (missing.length === 0) return rule('controls_exist', 'pass', '入力欄と送信ボタンがあります');
  return rule('controls_exist', 'fail', `${missing.join('と')}が見つかりません`);
}

/**
 * {"責務":"規則 (b) 送信の往復が返答まで届いたかを判定","処理":["送れなかった時は未確認","応答が無い・/package が無い時は未確認","返答の文字があれば pass、無ければ fail"],
 *  "引数":{"obs":"{tried:真偽, response:null|{status:数値}, botText:文字列|null}（送信の観測値）"},"戻り値":"規則の結果",
 *  "補足":"サーバーが無い環境で不合格にしないため、未確認（unknown）を使う"}
 */
function ruleRoundTrip(obs) {
  const name = 'round_trip';
  if (!obs.tried) return rule(name, 'unknown', '入力欄か送信ボタンが無いため、送信を試せず未確認です');
  if (!obs.response) return rule(name, 'unknown', '応答なし: POST ' + API_PATH + ' の応答が無いため未確認です（サーバーが無い可能性）');
  if (MISSING_API_STATUS.includes(obs.response.status)) {
    return rule(name, 'unknown', `サーバーに ${API_PATH} が無いため未確認です（HTTP ${obs.response.status}）`);
  }
  if (typeof obs.botText === 'string' && obs.botText.trim() !== '') {
    return rule(name, 'pass', '応答欄に返答が出ました');
  }
  return rule(name, 'fail', `返答が応答欄に出ません（HTTP ${obs.response.status}）`);
}

/**
 * {"責務":"規則 (c) 文字の色のコントラストが WCAG AA を満たすかを判定","処理":["違反があれば fail","判定できない文字があれば unknown","検査した文字が無ければ unknown、全部通れば pass"],
 *  "引数":{"counts":"{violations:数値, incomplete:数値, passes:数値}（axe の color-contrast の該当ノード数）"},"戻り値":"規則の結果",
 *  "補足":"基準は axe-core の color-contrast（通常の文字 4.5:1）"}
 */
function ruleContrast(counts) {
  const name = 'contrast_aa';
  if (counts.violations > 0) {
    return rule(name, 'fail', `WCAG AA（4.5:1）を満たさない文字が ${counts.violations} 件あります`);
  }
  if (counts.incomplete > 0) {
    return rule(name, 'unknown', `背景色を機械的に判定できない文字が ${counts.incomplete} 件あり、未確認です`);
  }
  if (counts.passes === 0) return rule(name, 'unknown', '検査できる文字がありません');
  return rule(name, 'pass', `WCAG AA（4.5:1）を満たします（検査した文字 ${counts.passes} 件）`);
}

/**
 * {"責務":"規則 (d) 幅 390px で横スクロールが出ないかを判定","処理":["文書の幅が表示幅を超えていれば fail","超えていなければ pass"],
 *  "引数":{"m":"{scrollWidth:数値, clientWidth:数値, width:数値}（文書の幅の測定値）"},"戻り値":"規則の結果"}
 */
function ruleNoHorizontalScroll(m) {
  const name = 'no_horizontal_scroll';
  if (m.scrollWidth > m.clientWidth) {
    return rule(name, 'fail', `幅 ${m.width}px で横に ${m.scrollWidth - m.clientWidth}px はみ出しています`);
  }
  return rule(name, 'pass', `幅 ${m.width}px で横スクロールはありません`);
}

/**
 * {"責務":"全規則の結果から合否をまとめる","処理":["規則が一つも無ければ不合格","全規則が pass の時だけ合格"],
 *  "引数":{"rules":"規則の結果の配列"},"戻り値":"{pass:真偽, rules:配列}",
 *  "補足":"fail も unknown も合格にしない"}
 */
function summarize(rules) {
  const pass = rules.length > 0 && rules.every((r) => r.status === 'pass');
  return { pass, rules };
}

/**
 * {"責務":"axe の結果からノード数を数える","処理":["各分類の nodes の長さを足す"],
 *  "引数":{"list":"axe の violations・incomplete・passes の配列"},"戻り値":"ノード数"}
 */
function countNodes(list) {
  return list.reduce((n, item) => n + item.nodes.length, 0);
}

/**
 * {"責務":"送信の往復を一度試し、観測値を集める","処理":["応答を受ける準備をする","入力欄に文字を入れて送信する","応答の状態を読む","応答欄の最後の返答を読む"],
 *  "引数":{"page":"Playwright の Page"},"戻り値":"{tried,response,botText}",
 *  "副作用":"画面に発言が一つ増える"}
 */
async function observeRoundTrip(page) {
  // 送信前に待ち受けを作っておく（応答が先に来ても取り逃がさないため）
  const responded = page
    .waitForResponse(
      (r) => r.request().method() === 'POST' && new URL(r.url()).pathname === API_PATH,
      { timeout: ROUND_TRIP_TIMEOUT_MS },
    )
    .catch(() => null);
  await page.fill(INPUT_SELECTOR, TEST_MESSAGE);
  await page.click(SEND_SELECTOR);
  const res = await responded;
  if (res) {
    // 応答があっても返答の描画は少し遅れるので、返答の出現を短く待つ
    await page.waitForSelector(BOT_SELECTOR, { timeout: BOT_WAIT_MS }).catch(() => null);
  }
  const botText = await page.$$eval(BOT_SELECTOR, (els) => (els.length ? els[els.length - 1].textContent : null));
  return { tried: true, response: res ? { status: res.status() } : null, botText };
}

/**
 * {"責務":"画面を開いて四つの規則を評価し、合否を返す","処理":["画面を開く","入力欄と送信ボタンを見る","送信の往復を試す","axe で色を検査する","横スクロールを測る","規則をまとめる"],
 *  "引数":{"url":"評価する URL"},"戻り値":"{pass,rules}",
 *  "副作用":"ブラウザを起動して画面に発言を一つ足す（保存はしない）",
 *  "エラー":"ブラウザの起動や画面の読込に失敗した時は例外のまま投げる"}
 */
async function evaluate(url) {
  const axeSource = fs.readFileSync(AXE_PATH, 'utf8');
  const browser = await chromium.launch();
  try {
    const context = await browser.newContext({
      viewport: { width: VIEWPORT.width, height: VIEWPORT.height },
      deviceScaleFactor: 1,
    });
    const page = await context.newPage();
    await page.goto(url, { waitUntil: 'load' });

    const dom = await page.evaluate(
      ([inSel, sendSel]) => ({
        inputFound: !!document.querySelector(inSel),
        sendFound: !!document.querySelector(sendSel),
      }),
      [INPUT_SELECTOR, SEND_SELECTOR],
    );
    const rules = [ruleControlsExist(dom)];

    const obs = dom.inputFound && dom.sendFound
      ? await observeRoundTrip(page)
      : { tried: false, response: null, botText: null };
    rules.push(ruleRoundTrip(obs));

    // 色と幅は送信後の画面で測る（発言が増えた後の状態も対象にするため）
    await page.evaluate(axeSource);
    const axe = await page.evaluate(() =>
      axe.run(document, { runOnly: { type: 'rule', values: ['color-contrast'] } }),
    );
    rules.push(ruleContrast({
      violations: countNodes(axe.violations),
      incomplete: countNodes(axe.incomplete),
      passes: countNodes(axe.passes),
    }));

    const metrics = await page.evaluate(() => ({
      scrollWidth: document.documentElement.scrollWidth,
      clientWidth: document.documentElement.clientWidth,
    }));
    rules.push(ruleNoHorizontalScroll({ ...metrics, width: VIEWPORT.width }));

    await context.close();
    return summarize(rules);
  } finally {
    await browser.close();
  }
}

/**
 * {"責務":"入口。評価の JSON を標準出力に出し、合否に応じた終了コードを返す","処理":["URL を決める","評価する","JSON を出す"],
 *  "引数":{"argv":"コマンドライン引数"},"戻り値":"終了コード（pass は 0、それ以外は 1）"}
 */
async function main(argv) {
  const result = await evaluate(resolveUrl(argv[2]));
  process.stdout.write(JSON.stringify(result, null, 2) + '\n');
  return result.pass ? 0 : 1;
}

if (require.main === module) {
  main(process.argv).then(
    (code) => process.exit(code),
    (e) => {
      process.stderr.write(`evaluate: ${e.message}\n`);
      process.exit(2);
    },
  );
}

module.exports = {
  evaluate,
  ruleControlsExist,
  ruleRoundTrip,
  ruleContrast,
  ruleNoHorizontalScroll,
  summarize,
};
