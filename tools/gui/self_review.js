#!/usr/bin/env node
// GUI の自己レビュー（U391）。2 つの幅でスクリーンショットを撮り、axe-core と
// コンソールエラーを集めて JSON を標準出力に出す。違反かエラーがあれば終了コード 1。
// 使い方: node self_review.js [URL またはポート番号]（既定は http://127.0.0.1:8080/）
'use strict';
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const VIEWPORTS = [
  { name: 'mobile', width: 390, height: 844 },
  { name: 'desktop', width: 1280, height: 800 },
];
const OUT_DIR = path.join(__dirname, 'out');

/**
 * {"責務":"引数から検査する URL を決める","引数":{"arg":"URL・ポート番号・省略のいずれか"},"戻り値":"URL 文字列"}
 */
function resolveUrl(arg) {
  if (!arg) return 'http://127.0.0.1:8080/';
  if (/^\d+$/.test(arg)) return `http://127.0.0.1:${arg}/`;
  return arg;
}

/**
 * {"責務":"画面を検査して結果の JSON を作る","処理":["幅ごとに開く","スクリーンショット","axe 検査","エラー収集"],
 *  "引数":{"url":"検査する URL"},"戻り値":"結果のオブジェクト","副作用":"tools/gui/out/ に PNG を書く",
 *  "エラー":"ブラウザの起動や遷移の失敗は例外のまま投げる"}
 */
async function review(url) {
  fs.mkdirSync(OUT_DIR, { recursive: true });
  const axeSource = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
  const browser = await chromium.launch();
  const result = { viewports: [], axe_violations: [], console_errors: [], screenshots: [] };
  try {
    for (const vp of VIEWPORTS) {
      // 自己確認用なので deviceScaleFactor は 1 にする
      const context = await browser.newContext({
        viewport: { width: vp.width, height: vp.height },
        deviceScaleFactor: 1,
      });
      const page = await context.newPage();
      page.on('console', (m) => {
        if (m.type() === 'error') result.console_errors.push(`[${vp.name}] console: ${m.text()}`);
      });
      page.on('pageerror', (e) => result.console_errors.push(`[${vp.name}] pageerror: ${e.message}`));
      await page.goto(url, { waitUntil: 'load' });
      const shot = path.join(OUT_DIR, `chat-${vp.width}.png`);
      await page.screenshot({ path: shot, fullPage: true });
      result.screenshots.push(shot);
      await page.evaluate(axeSource);
      const axe = await page.evaluate(() => axe.run());
      for (const v of axe.violations) {
        result.axe_violations.push({ id: v.id, impact: v.impact, nodes: v.nodes.length, viewport: vp.name });
      }
      result.viewports.push({ name: vp.name, width: vp.width, height: vp.height });
      await context.close();
    }
  } finally {
    await browser.close();
  }
  return result;
}

/**
 * {"責務":"入口。結果を JSON で出し、違反かエラーがあれば 1 を返す","引数":{"argv":"引数"},"戻り値":"終了コード"}
 */
async function main(argv) {
  const result = await review(resolveUrl(argv[2]));
  process.stdout.write(JSON.stringify(result, null, 2) + '\n');
  return result.axe_violations.length || result.console_errors.length ? 1 : 0;
}

if (require.main === module) {
  main(process.argv).then(
    (code) => process.exit(code),
    (e) => {
      process.stderr.write(`self_review: ${e.message}\n`);
      process.exit(2);
    },
  );
}

module.exports = { review, resolveUrl };
