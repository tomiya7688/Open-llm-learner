// 学習画面の容量の見積もり（H07）を決める純粋な関数。保存する世代の数と 1 件の大きさから、必要な容量を求める。
// 式は core/cmd/mods/train/checkpoint_budget_estimate.py の estimate_budget と同じ（合計バイト = 世代数 × 1 件のバイト、GB = 合計バイト ÷ 10 の 9 乗）。
// 通信・DOM・ファイルには触れない。画面（app.js）と試験（tools/gui/test_budget_estimate.js）の両方から使う。
(function (root) {
  "use strict";

  // 1 GB をバイトで表す（10 の 9 乗。GiB ではない。checkpoint_budget_estimate.BYTES_PER_GB と同じ）
  var BYTES_PER_GB = 1000000000;

  // 画面に出す GB の小数の桁数
  var GB_DIGITS = 3;

  // {"責務":"欄の値（数または数字だけの文字列）を 0 以上の安全な整数にする。bool・小数・符号・空は受け付けない","処理":["未定義・null・空白だけなら誤り（未入力）","数なら有限で 0 以上の安全な整数かを確かめる","文字列なら前後の空白を除き、数字だけの書式かを確かめてから数にする","安全な整数の範囲を超えるなら誤り"],"引数":{"v":"欄の値（数または文字列）","label":"誤りの文に出す欄の名前"},"戻り値":{"value":"整数（誤りの時は null）","error":"誤りの文（正しい時は空文字）"},"副作用":"なし","エラー":"例外は投げない"}
  function parseNonNegativeInt(v, label) {
    if (v === undefined || v === null || String(v).trim() === "") {
      return { value: null, error: label + "を入力してください。" };
    }
    var n;
    if (typeof v === "number") {
      n = v;
    } else if (typeof v === "string" && /^\d+$/.test(v.trim())) {
      n = Number(v.trim());
    } else {
      return { value: null, error: label + "は 0 以上の整数で入力してください。" };
    }
    if (!Number.isSafeInteger(n) || n < 0) {
      return { value: null, error: label + "は 0 以上の整数で入力してください。" };
    }
    return { value: n, error: "" };
  }

  // {"責務":"保存する世代の数と 1 件の大きさから、必要な容量（バイトと GB）を求める。estimate_budget と同じ式","処理":["両方の引数を 0 以上の整数として検査する（誤りなら理由を返す）","合計バイト = 世代数 × 1 件のバイトを求める","合計バイトが安全な整数の範囲を超えるなら、正確に計算できないと返す","合計バイトを 10 の 9 乗で割って GB を求める"],"引数":{"maxCount":"保存する世代の数（数または数字だけの文字列）","sizeBytes":"1 件の大きさ（バイト、数または数字だけの文字列）"},"戻り値":{"ok":"真なら計算できた","totalBytes":"合計バイト（整数。ok が偽なら null）","totalGb":"合計 GB（数。ok が偽なら null）","error":"誤りの文（ok が真なら空文字）"},"副作用":"なし","エラー":"例外は投げない。誤りは error に入れて返す"}
  function estimateBudget(maxCount, sizeBytes) {
    var c = parseNonNegativeInt(maxCount, "保存する世代の数");
    if (c.error) { return { ok: false, totalBytes: null, totalGb: null, error: c.error }; }
    var s = parseNonNegativeInt(sizeBytes, "1 件の大きさ（バイト）");
    if (s.error) { return { ok: false, totalBytes: null, totalGb: null, error: s.error }; }
    var total = c.value * s.value;
    // 安全な整数の範囲を超えると桁が落ちるので、正確な値として出さない
    if (!Number.isSafeInteger(total)) {
      return { ok: false, totalBytes: null, totalGb: null, error: "合計が大きすぎて正確に計算できません。" };
    }
    return { ok: true, totalBytes: total, totalGb: total / BYTES_PER_GB, error: "" };
  }

  // {"責務":"見積もりの結果を画面の一行にする。計算できたら「合計 N バイト（約 X GB）」、できなければ理由の文を返す","処理":["estimateBudget で結果を求める","ok が偽なら error をそのまま返す","ok なら合計バイトの桁区切り無しの数と GB（小数 3 桁）の文を作る"],"引数":{"maxCount":"保存する世代の数","sizeBytes":"1 件の大きさ（バイト）"},"戻り値":"画面に出す文字列","副作用":"なし","エラー":"例外は投げない"}
  function budgetText(maxCount, sizeBytes) {
    var r = estimateBudget(maxCount, sizeBytes);
    if (!r.ok) { return r.error; }
    return "合計 " + r.totalBytes + " バイト（約 " + r.totalGb.toFixed(GB_DIGITS) + " GB）";
  }

  var api = { BYTES_PER_GB: BYTES_PER_GB, estimateBudget: estimateBudget, budgetText: budgetText };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OllBudgetEstimate = api; }
})(typeof window !== "undefined" ? window : (typeof self !== "undefined" ? self : undefined));
