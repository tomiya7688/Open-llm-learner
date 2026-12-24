// 層（レイヤー）の一覧の日本語の表示文を作る純粋な部品（Z216）。
// 通信・DOM・タイマーには触れない。画面（app.js）と試験（tools/gui/test_layer_list_text.js）の両方から使う。
(function (root) {
  "use strict";

  // {"責務":"バイト数を MB（1024 × 1024 バイト）の小数 1 桁の文字列にする","処理":["バイト数を 1024 の二乗で割る","小数 1 桁の文字列にする"],"引数":{"bytes":"バイト数（0 以上の整数）"},"戻り値":"MB の小数 1 桁の文字列（例: 12.3）","副作用":"なし","エラー":"例外は投げない"}
  function toMbText(bytes) {
    return (bytes / (1024 * 1024)).toFixed(1);
  }

  // {"責務":"層の一覧を、バイト数の大きい順の行と最後の合計の行にする","処理":["layers が配列かを確かめ、空なら「層はありません」を返す","各要素が name（文字列）と bytes（0 以上の整数）を持つかを確かめる","コピーを bytes の降順に並べる","「<name>  <MB> MB」の行を作り、合計の行「合計 N MB」を最後に足す"],"引数":{"layers":"層の配列（各要素は {name: 文字列, bytes: 0 以上の整数}）"},"戻り値":"改行で結んだ日本語の文（空の時は「層はありません」）","副作用":"引数の配列は変えない","エラー":"配列でない・要素の型や範囲が違う時は日本語の Error を投げる"}
  function layerListText(layers) {
    if (!Array.isArray(layers)) { throw new Error("層の一覧は配列で指定してください"); }
    if (layers.length === 0) { return "層はありません"; }
    var total = 0;
    var items = layers.map(function (layer, i) {
      if (!layer || typeof layer !== "object") { throw new Error("層の要素" + i + " はオブジェクトで指定してください"); }
      if (typeof layer.name !== "string") { throw new Error("層の要素 " + i + " の name は文字列で指定してください"); }
      if (typeof layer.bytes !== "number" || !Number.isInteger(layer.bytes) || layer.bytes < 0) {
        throw new Error("層の要素 " + i + " の bytes は 0 以上の整数で指定してください");
      }
      total += layer.bytes;
      return { name: layer.name, bytes: layer.bytes };
    });
    // 大きい順に並べる（同じ大きさは元の順を保つ）
    items.sort(function (a, b) { return b.bytes - a.bytes; });
    var lines = items.map(function (it) {
      return it.name + "  " + toMbText(it.bytes) + " MB";
    });
    lines.push("合計 " + toMbText(total) + " MB");
    return lines.join("\n");
  }

  var api = {
    layerListText: layerListText
  };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OllLayerListText = api; }
})(typeof window !== "undefined" ? window : (typeof self !== "undefined" ? self : undefined));
