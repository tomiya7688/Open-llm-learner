// チャットの発言ごとの「コピー」（W45）の純粋な部品。発言の本文を、クリップボードに入れる文字列にする。
// HTML は作らない（表示は markdown.js が escape して行う）。画面（app.js）と試験（tools/gui/test_chat_copy.js）の両方から使う。
(function (root) {
  "use strict";

  // {"責務":"発言の本文を、クリップボードに入れる文字列にする（改行を LF に揃える）","処理":["null と undefined は空の文字列にする","それ以外は文字列にしてから CRLF と CR を LF に直す","本文の中身（Markdown の記号）はそのまま残す"],"引数":{"text":"発言の本文（文字列でなくてもよい）"},"戻り値":"クリップボードに入れる文字列","副作用":"なし"}
  function copyTextFor(text) {
    if (text === null || text === undefined) { return ""; }
    return String(text).replace(/\r\n?/g, "\n");
  }

  // {"責務":"文字列をクリップボードに書き込む。書き込めない環境では失敗として返す（例外を外へ出さない）","処理":["clipboard が writeText を持つか確かめ、無ければ false で終える","writeText を呼び、成功なら true、例外・拒否なら false を返す"],"引数":{"text":"書き込む文字列","clipboard":"navigator.clipboard 相当の辞書（writeText を持つ）。省略可"},"戻り値":"書き込めたら true、書けなければ false を解決する Promise","副作用":"clipboard.writeText を呼ぶ（クリップボードを書き換える）","エラー":"例外は投げず false にする"}
  function writeClipboard(text, clipboard) {
    if (!clipboard || typeof clipboard.writeText !== "function") {
      return Promise.resolve(false);
    }
    try {
      return Promise.resolve(clipboard.writeText(String(text))).then(
        function () { return true; },
        function () { return false; }
      );
    } catch (e) {
      return Promise.resolve(false);
    }
  }

  var api = { copyTextFor: copyTextFor, writeClipboard: writeClipboard };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.OllCopyText = api;
})(typeof window !== "undefined" ? window : globalThis);
