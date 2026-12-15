// 学習画面の補助機能の全 op を、ブラウザで一つずつ選んで入力し、実行して結果が出るかを確かめる試験。
// 使い方: cd tools/gui && timeout 300 node utility_ops_browser_check.js（Playwright の Chromium を使う）
// 学習画面のサーバーは起動せず、/ops/ への通信だけを応答で差し替える（応答は受け取った op 名と req を返す）。
// 画面の op の一覧と入力欄の定義は、実ファイルの utility_panel.js を読み込んだ画面の window.OllUtilityPanel から取る。
// 入力の既定値は、各項目が必要とする最小の値（下の MIN_VALUES。無い項目は種類ごとの既定）を入れる。
// 標準出力に、試した件数・確かめた件数・失敗した op と理由・pageErrors を JSON で出す。失敗があれば終了コードは 1。
const path = require("path");
const fs = require("fs");
const { chromium } = require("playwright");

// 既定の入力の上書き表（キーは "op 名.項目名"）。utility_panel.js の検査を通る最小の値だけを入れる
const MIN_VALUES = {
  "utility_unit.src": "inch",
  "utility_unit.dst": "cm",
  "utility_wareki.era": "", // 空欄は西暦を和暦へ送る形（元号を入れると和暦から西暦へ送る）
  "utility_wareki.year": "2026",
  "utility_terms.pairs": '[{"ban":"x","prefer":"y"}]',
  "utility_exif.data_b64": "AAAA", // base64 の最小（4 文字の倍数）
  "utility_timeline.text": "2026年12月14日",
  "utility_timeline.events": '[{"date":"2026-12-14","text":"x"}]',
  "utility_speaker_turns.utterances": '[{"speaker":"A","start":0,"text":"x"}]',
  "utility_one_hand_order.actions": '[{"name":"x","priority":1}]',
  "utility_annotation_layout.annotations": '[{"id":"a","x":0,"y":0,"w":1,"h":1}]',
  "utility_shopping.recipes": '[[{"name":"x","amount":1,"unit":"x"}]]',
  "utility_flashcards_parse.text": "表,裏\na,b",
  "utility_flashcards_write.cards": '[{"front":"x","back":"x"}]',
  "utility_deadline.today": "2026-12-14",
  "utility_deadline.deadline": "2026-12-18",
  "utility_deadline.holidays": "[]",
  "utility_chunks.max_chars": "1",
  "utility_chunks.overlap": "0",
  "utility_jsonl.text": '{"q":"x"}',
  "utility_jsonl.required_keys": '["q"]',
  "utility_model_card.config": '{"name":"x"}',
  "utility_model_card.metrics": '{"acc":1}',
  "utility_loss_trend.losses": "[1]",
  "utility_loss_trend.flat_ratio": "0.01",
  "utility_biblio_format.authors": '["x"]',
  "utility_biblio_format.year": "1000",
  "utility_code_check.text": "4006381333931", // EAN-13 の番号（検査が通る最小の例）
  "utility_barcode.bits": JSON.stringify(Array.from({ length: 95 }, (_, i) => i % 2)), // 明暗の列は 95 個（画面の説明どおり）
  "utility_transpose.text": "C",
  "utility_transpose.semitones": "0",
  "utility_captions.sentences": '["x"]',
  "utility_captions.total_seconds": "1",
  "utility_captions.max_chars": "1"
};

// {"責務":"op の項目の既定の入力（その項目が必要とする最小の値）を返す。上書きの表に無ければ項目の種類で決める","引数":{"op":"op の名前","f":"入力欄の定義（key・kind・options を持つ）"},"戻り値":"入力欄に入れる文字列","副作用":"なし","エラー":"JSON の項目で上書きが無い時は Error を投げる"}
function minValue(op, f) {
  const k = `${op}.${f.key}`;
  if (Object.prototype.hasOwnProperty.call(MIN_VALUES, k)) { return MIN_VALUES[k]; }
  // 選択欄は先頭の選択肢を選ぶ（先頭は検査を通る値になっている）
  if (f.kind === "select") { return f.options[0][0]; }
  if (f.kind === "text" || f.kind === "textarea") { return "x"; }
  if (f.kind === "number" || f.kind === "integer") { return "1"; }
  throw new Error(`既定の入力がありません: ${k}（${f.kind}）`);
}

// {"責務":"一つの op を画面で選び、既定の入力を入れて実行し、結果が出たかを確かめる","引数":{"page":"Playwright の画面","op":"op の名前","fields":"UTILITY_FIELDS の定義","received":"モックが受け取った op 名の一覧"},"戻り値":"{ok: 真偽, reason: 失敗の理由（成功時は空）}","副作用":"画面の入力欄と選択欄を変える（実行の結果も画面に出る）","エラー":"画面の操作で例外が起きた時は呼び元へ投げる"}
async function checkOp(page, op, fields, received) {
  await page.selectOption("#util-op", op);
  for (const f of fields) {
    const v = minValue(op, f);
    if (f.kind === "select") { await page.selectOption(`#util-f-${f.key}`, v); }
    else { await page.fill(`#util-f-${f.key}`, v); }
  }
  await page.click("#util-run");
  // 実行中の文が消えるまで待つ（検査の誤りでも、通信の失敗でも、文は変わる）
  await page.waitForFunction(() => {
    const t = document.getElementById("util-status").textContent;
    return t !== "" && t !== "実行しています…";
  }, null, { timeout: 5000 }).catch(() => {});
  const status = (await page.textContent("#util-status")).trim();
  const out = (await page.textContent("#util-out")).trim();
  const tableShown = await page.$("#util-table table") !== null;
  const invalid = await page.$$eval("[aria-invalid='true']", (els) => els.map((el) => el.id));
  if (status !== "結果を表示しました") {
    const why = invalid.length > 0 ? `（印の付いた欄: ${invalid.join(", ")}）` : "";
    return { ok: false, reason: `状態が「${status}」${why}` };
  }
  if (out === "" && !tableShown) { return { ok: false, reason: "結果の欄が空です" }; }
  // 受け取った op の名前がそのまま結果に出ていることを確かめる（別の op を呼んでいないか）
  if (received[received.length - 1] !== op) { return { ok: false, reason: `呼ばれた op が違います: ${received[received.length - 1]}` }; }
  if (out !== "") {
    let echoed;
    try { echoed = JSON.parse(out).echo; } catch (e) { return { ok: false, reason: "結果の欄が JSON ではありません" }; }
    if (echoed !== op) { return { ok: false, reason: `結果の echo が違います: ${echoed}` }; }
  }
  return { ok: true, reason: "" };
}

(async () => {
  const browser = await chromium.launch({ executablePath: "/opt/pw-browsers/chromium", args: ["--no-sandbox"] });
  const failed = [];
  const pageErrors = [];
  let verified = 0;
  let total = 0;
  try {
    const page = await browser.newPage();
    page.on("pageerror", (e) => pageErrors.push(String(e)));
    // /ops/ への要求は応答で差し替える。受け取った op 名と req をそのまま結果に返す
    const received = [];
    await page.route("**/ops/**", (route) => {
      const name = route.request().url().split("/ops/")[1].split("?")[0];
      const body = JSON.parse(route.request().postData() || "{}");
      received.push(name);
      route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify({ ok: true, echo: name, req: body }) });
    });
    // 画面の script は /learn/static/ から読まれるため、そこへ実ファイルを返す
    const root = path.resolve(__dirname, "../../gui/learn");
    await page.route("**/learn/static/**", (route) => {
      const name = route.request().url().split("/learn/static/")[1].split("?")[0];
      const file = path.join(root, name);
      route.fulfill({ status: 200, contentType: name.endsWith(".js") ? "application/javascript" : "text/css", body: fs.readFileSync(file) });
    });
    await page.route("http://local.test/learn/", (route) =>
      route.fulfill({ status: 200, contentType: "text/html", body: fs.readFileSync(path.join(root, "index.html"), "utf8") }));
    await page.goto("http://local.test/learn/");
    // 画面に載っている op の一覧と入力欄の定義を、実ファイルから読む
    const { ops, fields } = await page.evaluate(() => {
      const UP = window.OllUtilityPanel;
      return { ops: UP.UTILITY_OPS, fields: UP.UTILITY_FIELDS };
    });
    total = ops.length;
    for (const op of ops) {
      try {
        const r = await checkOp(page, op, fields[op] || [], received);
        if (r.ok) { verified++; } else { failed.push({ op, reason: r.reason }); }
      } catch (e) {
        failed.push({ op, reason: String(e.message || e) });
      }
    }
  } finally {
    await browser.close();
  }
  const result = { total, verified, failed, pageErrors };
  console.log(JSON.stringify(result, null, 2));
  process.exitCode = failed.length > 0 || pageErrors.length > 0 || verified !== total ? 1 : 0;
})();
