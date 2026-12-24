// モデル取得計画（utility_hf_fetch_plan_op の戻り値の plan）を、学習画面に出す日本語の平文にする純粋な関数。通信・画面の書き換え・ファイルへの作用はない。
// ブラウザでは globalThis.fetchPlanText、Node では module.exports から使える。
(function (root) {
  "use strict";

  // 容量が分からない時の表示。
  var UNKNOWN_TEXT = "不明";
  // 1 GB のバイト数（10 の 9 乗）。表示は GB の小数第1位にする。
  var BYTES_PER_GB = 1000000000;

  // {"責務":{"isByteCount":"バイト数として使える有限で 0 以上の数かを判定する"},
  //  "処理":["数（有限・0 以上）でなければ false を返す","数なら true を返す"],
  //  "引数":{"value":"判定する値（何でも可）"},
  //  "戻り値":"バイト数として使えれば true、そうでなければ false",
  //  "エラー":"例外は投げない",
  //  "副作用":"なし",
  //  "補足":"文字列や負の値は false にして容量の行を「不明」にする"}
  function isByteCount(value) {
    return typeof value === "number" && isFinite(value) && value >= 0;
  }

  // {"責務":{"formatGb":"バイト数を「N.N GB」の表示文字列（小数第1位）にする"},
  //  "処理":["バイト数でなければ null を返す","GB に換算して小数第1位に四捨五入した文字列にする"],
  //  "引数":{"bytes":"バイト数（無い時は null や undefined）"},
  //  "戻り値":"「N.N GB」の文字列、または表示しない時は null",
  //  "エラー":"例外は投げない",
  //  "副作用":"なし",
  //  "補足":"0 は「0.0 GB」として出す。換算は 10 の 9 乗バイトを 1 GB とする"}
  function formatGb(bytes) {
    if (!isByteCount(bytes)) { return null; }
    return (Math.round(bytes / BYTES_PER_GB * 10) / 10).toFixed(1) + " GB";
  }

  // {"責務":{"fetchPlanText":"モデル取得計画を「取得元」「容量」「空き容量との比較」の日本語の行にして改行で連結する"},
  //  "処理":["plan が null・undefined なら Error を投げる","plan が配列や数などのオブジェクト以外なら Error を投げる","repo を「取得元」の行にする（無ければ「不明」）","size_bytes があれば「容量」を GB（小数第1位）で出す（無ければ「不明」）","size_bytes と free_bytes の両方があれば「足りる」か「足りない」かを出す（無ければ「不明」）"],
  //  "引数":{"plan":"取得計画の辞書。utility_hf_fetch_plan_op の戻り値の plan（キー repo・filename・dest_dir・revision）を想定し、容量の判断用に任意のキー size_bytes（ファイルのバイト数）と free_bytes（保存先の空きバイト数）を読む"},
  //  "戻り値":"改行で区切った日本語の平文",
  //  "エラー":"plan が非オブジェクト（null・配列を含む）の時は「取得計画はオブジェクトで指定してください」という Error を投げる",
  //  "副作用":"なし（ネットワークにもファイルにも画面にも触れない）",
  //  "補足":"現在の utility_hf_fetch_plan_op は容量を返さないため、size_bytes と free_bytes が無い時は容量と比較を「不明」と出す。token は読まず表示もしない"}
  function fetchPlanText(plan) {
    if (plan === null || typeof plan !== "object" || Array.isArray(plan)) {
      throw new Error("取得計画はオブジェクトで指定してください");
    }

    var lines = [];
    var source = (typeof plan.repo === "string" && plan.repo.trim() !== "") ? plan.repo : UNKNOWN_TEXT;
    lines.push("取得元: " + source);

    var sizeText = formatGb(plan.size_bytes);
    lines.push("容量: " + (sizeText !== null ? sizeText : UNKNOWN_TEXT));

    var comparison = UNKNOWN_TEXT;
    if (isByteCount(plan.size_bytes) && isByteCount(plan.free_bytes)) {
      comparison = plan.size_bytes <= plan.free_bytes ? "足りる" : "足りない";
    }
    lines.push("空き容量との比較: " + comparison);

    return lines.join("\n");
  }

  var api = { fetchPlanText: fetchPlanText };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.fetchPlanText = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
