// 実行前の設定の解決（N311）の結果を、画面に出す日本語の行の文字にする純粋な関数。
// 配信 op utility_config_resolve_op の結果（{resolved, changed_keys}）を受け、「変わった項目」と解決後の値を並べる。
// 通信・DOM・ファイルには触れない。画面（app.js 等）と試験（tools/gui/test_resolve_panel.js）の両方から使う。
(function (root) {
  "use strict";

  // 変わった項目が無い時の表示
  var NONE_LABEL = "なし";

  // {"責務":"値を画面に出す短い文字にする。文字列はそのまま、それ以外は JSON の文字にする","処理":["文字列ならそのまま返す","undefined は「未設定」と返す","JSON.stringify で文字にし、失敗したら String で返す"],"引数":{"v":"表示する値"},"戻り値":"表示する文字列","副作用":"なし","エラー":"例外は投げない"}
  function formatValue(v) {
    if (typeof v === "string") { return v; }
    if (v === undefined) { return "未設定"; }
    try {
      var text = JSON.stringify(v);
      return text === undefined ? String(v) : text;
    } catch (e) {
      return String(v);
    }
  }

  // {"責務":"結果が解決の結果らしい dict かを確かめる","処理":["null や非オブジェクトなら偽を返す","resolved がオブジェクトで、changed_keys が配列なら真を返す"],"引数":{"result":"確かめる値"},"戻り値":"解決の結果の形なら真、そうでなければ偽","副作用":"なし","エラー":"例外は投げない"}
  function isResolveResult(result) {
    if (result === null || typeof result !== "object") { return false; }
    if (result.resolved === null || typeof result.resolved !== "object") { return false; }
    return Array.isArray(result.changed_keys);
  }

  // {"責務":"解決の結果を、画面に出す日本語の行の文字（改行区切り）にする","処理":["結果の形を確かめ、外れていれば「設定の解決の結果がありません」を返す","changed_keys を「変わった項目」の行にし、無ければ「なし」と書く","resolved の各キーを「キー: 値」の行にして並べる"],"引数":{"result":"utility_config_resolve_op の結果 {resolved: dict, changed_keys: list}"},"戻り値":"改行で区切った日本語の文字列","副作用":"なし","エラー":"例外は投げない"}
  function previewText(result) {
    if (!isResolveResult(result)) { return "設定の解決の結果がありません"; }
    var changed = result.changed_keys.map(function (k) { return String(k); });
    var lines = [];
    lines.push("変わった項目: " + (changed.length > 0 ? changed.join("、") : NONE_LABEL));
    lines.push("解決後の値:");
    Object.keys(result.resolved).forEach(function (key) {
      lines.push("  " + key + ": " + formatValue(result.resolved[key]));
    });
    return lines.join("\n");
  }

  var api = { previewText: previewText, formatValue: formatValue, isResolveResult: isResolveResult };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OllResolvePanel = api; }
})(typeof window !== "undefined" ? window : (typeof self !== "undefined" ? self : undefined));
