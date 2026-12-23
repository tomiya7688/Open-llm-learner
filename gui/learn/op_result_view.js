// 操作の結果のオブジェクトを、短い日本語の平文の一まとまりにする純粋な関数。通信・画面の書き換え・副作用はない。
// ブラウザでは globalThis.opResultView、Node では module.exports から使える。
(function (root) {
  "use strict";

  // {"責務":{"SAMPLE_LIMIT":"配列の先頭から見せる件数（既定 5）"},
  //  "補足":"配列は件数と先頭だけを見せ、全件は展開しない"}
  var SAMPLE_LIMIT = 5;

  // {"責務":{"itemText":"配列の一要素を短い文字にする"},
  //  "処理":["オブジェクトは {…}、配列は […] にする","それ以外は文字列にする"],
  //  "引数":{"item":"配列の一要素"},"戻り値":"表示用の文字列","エラー":"例外は投げない",
  //  "副作用":"なし","補足":"null は typeof が object なので先に扱う"}
  function itemText(item) {
    // null は値として文字列にする
    if (item === null) { return "null"; }
    if (Array.isArray(item)) { return "[…]"; }
    if (typeof item === "object") { return "{…}"; }
    return String(item);
  }

  // {"責務":{"valueLine":"一つのキーと値を「key: value」の一行にする"},
  //  "処理":["値が配列なら件数と先頭 5 件を並べる","値がオブジェクト（null を除く）なら {…} にする","それ以外は文字列にする"],
  //  "引数":{"key":"キー名","value":"値"},"戻り値":"一行の文字列","エラー":"例外は投げない",
  //  "副作用":"なし","補足":"配列の先頭は 、 で区切る。空の配列は件数 0 だけを出す"}
  function valueLine(key, value) {
    if (Array.isArray(value)) {
      var head = value.slice(0, SAMPLE_LIMIT).map(itemText).join("、");
      var body = "件数: " + value.length;
      return key + ": " + (head === "" ? body : body + "、" + head);
    }
    if (value !== null && typeof value === "object") { return key + ": {…}"; }
    return key + ": " + String(value);
  }

  // {"責務":{"formatOpResult":"操作の結果を、見出しと上位キーごとの一行の日本語の平文にする"},
  //  "処理":["結果が null または オブジェクトでない（配列を含む）なら「結果はありません」の一行を返す","見出し【opName】を先頭の行にする","結果の上位キーごとに valueLine の一行を並べる"],
  //  "引数":{"opName":"操作の名前（見出しに使う）","result":"操作の結果のオブジェクト"},
  //  "戻り値":"改行で区切った平文の文字列",
  //  "エラー":"なし（例外は投げない。入力が不正な時は結果はありませんを返す）",
  //  "副作用":"なし",
  //  "補足":"文字列はエスケープしない（平文として返す）。キーの順序は Object.keys の順"}
  function formatOpResult(opName, result) {
    var heading = "【" + opName + "】";
    if (result === null || typeof result !== "object" || Array.isArray(result)) {
      return heading + "結果はありません";
    }
    var lines = [heading];
    Object.keys(result).forEach(function (key) {
      lines.push(valueLine(key, result[key]));
    });
    return lines.join("\n");
  }

  var api = { formatOpResult: formatOpResult };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.opResultView = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
