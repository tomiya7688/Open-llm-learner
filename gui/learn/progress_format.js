// 取得の進捗の表示文字列（U3907）の純粋な部品。受け取った大きさと全体の大きさを「12.3 MB / 45.0 MB (27%)」の形にする。
// 通信・DOM・ファイルには触れない。画面（app.js）と試験（tools/gui/test_progress_format.js）の両方から使う。
(function (root) {
  "use strict";

  var MB = 1024 * 1024; // 表示の単位（MB）は 2 の累乗で割る

  // {"責務":"バイト数を MB の文字列（小数 1 桁）にする","引数":{"bytes":"バイト数（0 以上の有限の数）"},"戻り値":"例: 12.3 MB"}
  function mbText(bytes) {
    return (bytes / MB).toFixed(1) + " MB";
  }

  // {"責務":"取得の進捗を「完了 / 全体 (割合%)」の一行にする。割合は切り捨てにし、完了の時だけ 100% になる","処理":["done と total が 0 以上の有限の数かを確かめる","total が 0 の時は完了のバイト数だけを返す","done が total を超える時は total に丸める","割合を切り捨てで出し、MB の文字列を組む"],"引数":{"done":"取得済みのバイト数","total":"全体のバイト数（不明なら null か 0）"},"戻り値":"表示する文字列（例: 12.3 MB / 45.0 MB (27%)）","副作用":"なし","エラー":"done が数でない・負の時は Error を投げる"}
  function formatProgress(done, total) {
    if (typeof done !== "number" || !isFinite(done) || done < 0) {
      throw new Error("取得済みの大きさは 0 以上の数で渡してください");
    }
    if (typeof total !== "number" || !isFinite(total) || total <= 0) {
      return mbText(done) + "（全体の大きさは不明です）";
    }
    var d = Math.min(done, total);
    var pct = Math.floor((d / total) * 100);
    return mbText(d) + " / " + mbText(total) + " (" + pct + "%)";
  }

  var api = { formatProgress: formatProgress };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OllProgressFormat = api; }
})(typeof window !== "undefined" ? window : (typeof self !== "undefined" ? self : undefined));
