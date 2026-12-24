// 深い検証の報告（core/cmd/mods/train/deep_validation.py の build_validation_report の結果）を、表示の日本語の行にする純粋な部品。
// 通信・DOM・タイマーには触れない。画面（app.js）と試験（tools/gui/test_validation_report_view.js）の両方から使う。
(function (root) {
  "use strict";

  // {"責務":"正解率（0 から 1 の数、または null）を、百分率の文字列（小数 1 桁）にする","処理":["有限の数なら百分率にして小数 1 桁の文字列を返す","それ以外（null・未定義を含む）は「なし」を返す"],"引数":{"v":"正解率（0 から 1 の数、または null）"},"戻り値":"例: 83.3%。値が無ければ「なし」","副作用":"なし","エラー":"例外は投げない"}
  function percentText(v) {
    if (typeof v !== "number" || !isFinite(v)) { return "なし"; }
    return (v * 100).toFixed(1) + "%";
  }

  // {"責務":"数値（有限の数）を小数 1 桁の文字列にし、無ければ「なし」にする","処理":["有限の数なら toFixed(1) の文字列を返す","それ以外は「なし」を返す"],"引数":{"v":"表示する数（null・未定義を含む）"},"戻り値":"表示する文字列","副作用":"なし","エラー":"例外は投げない"}
  function numberText(v) {
    if (typeof v !== "number" || !isFinite(v)) { return "なし"; }
    return v.toFixed(1);
  }

  // {"責務":"全体の正解率の行を作る（件数 0 の時は正解率を「なし」とする）","処理":["total と correct が数なら件数の文を足す","accuracy を百分率にして行の文に入れる"],"引数":{"report":"build_validation_report の結果（total・correct・accuracy を読む）"},"戻り値":"表示する一行","副作用":"なし","エラー":"例外は投げない"}
  function overallLine(report) {
    var total = typeof report.total === "number" ? report.total : null;
    var correct = typeof report.correct === "number" ? report.correct : null;
    var count = total === null || correct === null ? "" : "（" + correct + " / " + total + " 件）";
    return "全体の正解率: " + percentText(report.accuracy) + count;
  }

  // {"責務":"長さの区分ごとの正解率の行を作る（区分の並びは辞書の順）","処理":["bucket_accuracy の各区分を辞書の順に読む","区分名・件数・正解率を一行の文にする","区分が無ければ「区分ごとの結果はありません」を返す"],"引数":{"buckets":"区分名をキーとする {count, correct, accuracy} の辞書"},"戻り値":"表示する行の配列","副作用":"なし","エラー":"例外は投げない"}
  function bucketLines(buckets) {
    if (!buckets || typeof buckets !== "object") { return ["区分ごとの結果はありません"]; }
    var names = Object.keys(buckets);
    if (names.length === 0) { return ["区分ごとの結果はありません"]; }
    return names.map(function (name) {
      var b = buckets[name] || {};
      var count = typeof b.count === "number" ? b.count : 0;
      return "長さ " + name + ": 正解率 " + percentText(b.accuracy) + "（" + count + " 件）";
    });
  }

  // {"責務":"頻出の誤り組の行を作る（上位の順のまま、件数の多い順に並んでいる前提で読む）","処理":["配列でなければ空として扱う","各組を「正解 → 予測」と件数の一行にする","組が無ければ「誤りはありません」を返す"],"引数":{"pairs":"{gold, pred, count} の配列"},"戻り値":"表示する行の配列","副作用":"なし","エラー":"例外は投げない"}
  function errorPairLines(pairs) {
    if (!Array.isArray(pairs) || pairs.length === 0) { return ["誤りはありません"]; }
    return pairs.map(function (p) {
      var g = p && p.gold !== undefined ? String(p.gold) : "";
      var q = p && p.pred !== undefined ? String(p.pred) : "";
      var c = p && typeof p.count === "number" ? p.count : 0;
      return "誤り 「" + g + "」→「" + q + "」: " + c + " 件";
    });
  }

  // {"責務":"入力長のずれ（参照データとの差）の一行を作る","処理":["平均の長さ・参照の平均・参照の範囲外の割合を読む","値が無ければ「なし」と出す","範囲外の割合を百分率で一行の文にする"],"引数":{"drift":"_drift_check の結果（mean_length・reference_mean_length・outside_ratio を読む）"},"戻り値":"表示する一行","副作用":"なし","エラー":"例外は投げない"}
  function driftLine(drift) {
    var d = drift || {};
    return "入力の長さ: 平均 " + numberText(d.mean_length) + " 文字（参照の平均 " + numberText(d.reference_mean_length) + " 文字）、参照の範囲外 " + percentText(d.outside_ratio);
  }

  // {"責務":"深い検証の報告を、学習の結果の欄に出す日本語の行の配列にする（全体の正解率・区分ごとの正解率・頻出の誤り組・入力長のずれ）","処理":["報告が辞書でなければ「検証の結果がありません」の一行を返す","全体の正解率の行を作る","区分ごとの行・誤り組の行を続ける","最後に入力長のずれの行を足す"],"引数":{"report":"build_validation_report の結果（total・correct・accuracy・bucket_accuracy・top_error_pairs・drift）"},"戻り値":"日本語の行の配列","副作用":"なし","エラー":"例外は投げない（形が違えば欠けた項目は「なし」で出す）"}
  function validationReportText(report) {
    if (!report || typeof report !== "object") { return ["検証の結果がありません"]; }
    var lines = [overallLine(report)];
    bucketLines(report.bucket_accuracy).forEach(function (l) { lines.push(l); });
    errorPairLines(report.top_error_pairs).forEach(function (l) { lines.push(l); });
    lines.push(driftLine(report.drift));
    return lines;
  }

  var api = {
    validationReportText: validationReportText
  };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OllValidationReportView = api; }
})(typeof window !== "undefined" ? window : (typeof self !== "undefined" ? self : undefined));
