// 学習画面の退避欄の「退避の見積もり」（utility_evacuation_plan・W16）の入力を、op の要求の形に直す純粋な部品。
// 通信や DOM には触れない。画面（app.js）と試験（tools/gui/test_evacuation_plan_form.js）の両方から使う。
// 要求の形は core/cmd/mods/train/assist_ops9.py の utility_evacuation_plan_wrap_op に合わせる（generations・free_bytes・need_bytes）。
(function (root) {
  "use strict";

  var INT_RE = /^\d+$/; // 0 以上の整数の文字列（空白を除いてから見る）

  // {"責務":{"parseBytes":"バイト数の入力欄の文字列を 0 以上の整数にする"},
  //  "処理":["前後の空白を除く","0 以上の整数の文字列でなければ null を返す","整数なら数にして返す"],
  //  "引数":{"text":"入力欄の文字列"},
  //  "戻り値":"0 以上の整数、または不正なら null",
  //  "副作用":"なし",
  //  "エラー":"例外は投げない"}
  function parseBytes(text) {
    var s = typeof text === "string" ? text.trim() : "";
    if (!INT_RE.test(s)) { return null; }
    var n = Number(s);
    return isFinite(n) && n <= Number.MAX_SAFE_INTEGER ? n : null;
  }

  // {"責務":{"buildRequest":"退避欄の三つの入力（世代の JSON・空き・必要量）を、utility_evacuation_plan の要求にする"},
  //  "処理":["世代の欄を JSON として読み、列でなければ誤りにする","空きと必要量を 0 以上の整数にし、どちらかが不正なら誤りにする","三つが揃えば要求の辞書を作る（誤りがあれば要求は作らない）"],
  //  "引数":{"genText":"世代の JSON の文字列（各件は {name, step, bytes}）","freeText":"空き（バイト）の文字列","needText":"必要（バイト）の文字列"},
  //  "戻り値":"{ok: 真偽, req: 要求の辞書（ok が真の時）, error: 利用者に示す文（ok が偽の時）}",
  //  "副作用":"なし",
  //  "エラー":"例外は投げない。誤りは error に入れる"}
  function buildRequest(genText, freeText, needText) {
    var gens;
    try { gens = JSON.parse(typeof genText === "string" ? genText : ""); }
    catch (err) { return { ok: false, error: "世代は JSON の列（[ ]で囲む）で入力してください" }; }
    if (!Array.isArray(gens)) { return { ok: false, error: "世代は JSON の列（[ ]で囲む）で入力してください" }; }
    var free = parseBytes(freeText);
    if (free === null) { return { ok: false, error: "空きは 0 以上の整数（バイト）で入力してください" }; }
    var need = parseBytes(needText);
    if (need === null) { return { ok: false, error: "必要量は 0 以上の整数（バイト）で入力してください" }; }
    return { ok: true, req: { generations: gens, free_bytes: free, need_bytes: need } };
  }

  // {"責務":{"summaryText":"op の結果から、表示する一行の文（summary）を取り出す"},
  //  "処理":["結果が辞書で summary が文字列なら、その文を返す","それ以外は空文字を返す"],
  //  "引数":{"result":"utility_evacuation_plan の結果（summary を含む辞書）"},
  //  "戻り値":"表示する一行の文。無ければ空文字",
  //  "副作用":"なし",
  //  "エラー":"例外は投げない"}
  function summaryText(result) {
    if (!result || typeof result !== "object") { return ""; }
    return typeof result.summary === "string" ? result.summary : "";
  }

  var api = {
    parseBytes: parseBytes,
    buildRequest: buildRequest,
    summaryText: summaryText
  };

  // 画面（ブラウザ）では window に置き、app.js から使う
  if (root) { root.OllEvacuationForm = api; }
  // 試験（node）から require する口
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
})(typeof window !== "undefined" ? window : null);
