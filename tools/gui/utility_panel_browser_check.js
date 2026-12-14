// 補助機能の画面をブラウザで開き、op を一つ実行して結果欄に出るかを確かめる手順（U2806）。
// 使い方: cd tools/gui && node utility_panel_browser_check.js（Playwright の Chromium を使う）
// 学習画面のサーバーは起動せず、/ops/ への通信だけを応答で差し替える。
const path = require("path");
const { chromium } = require("playwright");

(async () => {
  const browser = await chromium.launch({ executablePath: "/opt/pw-browsers/chromium", args: ["--no-sandbox"] });
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  await page.route("**/ops/**", (route) => {
    const body = route.request().postDataJSON ? route.request().postDataJSON() : {};
    route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify({ ok: true, echo: body }) });
  });
  // 画面の script は /learn/static/ から読まれるため、そこへ実ファイルを返す。
  const fs = require("fs");
  const root = path.resolve(__dirname, "../../gui/learn");
  await page.route("**/learn/static/**", (route) => {
    const name = route.request().url().split("/learn/static/")[1].split("?")[0];
    const file = path.join(root, name);
    route.fulfill({ status: 200, contentType: name.endsWith(".js") ? "application/javascript" : "text/css", body: fs.readFileSync(file) });
  });
  await page.route("http://local.test/learn/", (route) =>
    route.fulfill({ status: 200, contentType: "text/html", body: fs.readFileSync(path.join(root, "index.html"), "utf8") }));
  await page.goto("http://local.test/learn/");
  await page.selectOption("#util-op", "utility_unit").catch(() => {});
  const fields = await page.$$eval("#util-fields input, #util-fields textarea", (els) => els.length);
  // 入力欄を順に埋めて、実行した結果（モックの応答）が結果欄に出ることを確かめる。
  const values = ["10", "m", "cm"];
  const inputs = await page.$$("#util-fields input");
  for (let i = 0; i < inputs.length && i < values.length; i++) { await inputs[i].fill(values[i]); }
  await page.click("#util-run");
  await page.waitForSelector("#util-out:not(:empty)", { timeout: 5000 }).catch(() => {});
  const status = await page.textContent("#util-status").catch(() => "");
  const out = await page.textContent("#util-out").catch(() => "");
  console.log(JSON.stringify({ fields, status: status.trim(), out: out.slice(0, 200), pageErrors: errors }, null, 2));
  await browser.close();
})();
