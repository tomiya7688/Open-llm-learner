// チャット画面の画像の添付サイズの表示文（N1）。core/cmd/mods/train/image_attach.py の check_image（上限 5,000,000 バイト）と同じ上限を使う。
// 通信や DOM に触れない純粋な関数だけを持つ。画面（app.js）と試験（tools/gui/test_attach_check.js）の両方から使う。
(function (root) {
  "use strict";

  var BYTES_PER_MB = 1000000; // 表示に使う MB の単位（10 進数。上限 5,000,000 バイトを 5 MB と書けるように）

  // {"責務":"添付する画像のサイズが上限内かを、画面に出す日本語の一行で返す","処理":["サイズが 0 以上の有限の数かを確かめる","上限が 0 より大きい有限の数かを確かめる","サイズが上限以下なら「上限内」を返す","超えていれば上限を MB で書いた「大きすぎます」の文を返す"],
  //  "引数":{"bytes":"添付する画像のサイズ（バイト数）","limitBytes":"許す上限（バイト数。正の数）"},
  //  "戻り値":"「上限内」または「大きすぎます（上限 N MB）」の文","副作用":"なし","エラー":"サイズが負・数でない、または上限が 0 以下・数でない時は Error を投げる（メッセージは日本語）"}
  function attachCheckText(bytes, limitBytes) {
    // サイズは 0 以上の有限の数でなければならない（負のサイズは意味を持たない）
    if (typeof bytes !== "number" || !isFinite(bytes) || bytes < 0) {
      throw new Error("画像のサイズは 0 以上の数で指定してください: " + String(bytes));
    }
    // 上限は正の有限の数でなければならない（0 以下の上限では判定が成り立たない）
    if (typeof limitBytes !== "number" || !isFinite(limitBytes) || limitBytes <= 0) {
      throw new Error("上限は 0 より大きい数で指定してください: " + String(limitBytes));
    }
    if (bytes <= limitBytes) { return "上限内"; }
    // 表示は MB の単位にそろえ、超えた理由と上限を一行で示す
    return "大きすぎます（上限 " + (limitBytes / BYTES_PER_MB) + " MB）";
  }

  var api = {
    attachCheckText: attachCheckText,
    BYTES_PER_MB: BYTES_PER_MB
  };

  // 画面（ブラウザ）では window に置き、app.js から使う
  if (root) { root.OLLAttachCheck = api; }
  // 試験（node）から require する口
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
})(typeof window !== "undefined" ? window : null);
