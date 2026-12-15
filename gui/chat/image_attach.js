// チャット画面の画像の添付の検査（U3723）。core/cmd/mods/train/image_attach.py の check_image と同じ規則を持つ。
// 通信や DOM に触れない純粋な関数だけを持つ。画面（app.js）と試験（tools/gui/test_chat_image_attach.js）の両方から使う。
(function (root) {
  "use strict";

  var ALLOWED_MIME = ["image/png", "image/jpeg", "image/webp", "image/gif"]; // 許す形式（サーバーの _ALLOWED_MIME と同じ）
  var MAX_BYTES = 5000000; // 既定の上限（バイト）。サーバーの check_image の既定値と同じ

  // {"責務":"添付する画像の名前・サイズ・形式が許される範囲かを確かめる（サーバーの check_image と同じ規則）","処理":["名前が空でない文字列か確かめる","サイズが 0 より大きく上限以下か確かめる","形式が許す一覧に含まれるか確かめる"],
  //  "引数":{"filename":"画像のファイル名","size_bytes":"画像のサイズ（バイト数）","mime":"MIME 型"},
  //  "戻り値":"{ok: true, kind: 形式} か、{ok: false, reason: 理由の文}","副作用":"なし"}
  function checkImageAttach(filename, size_bytes, mime) {
    // ファイル名は空でない文字列でなければならない
    if (typeof filename !== "string" || filename.trim() === "") {
      return { ok: false, reason: "ファイル名が空です。" };
    }
    // 空の画像は添付として意味がないので拒否する
    if (typeof size_bytes !== "number" || !(size_bytes > 0)) {
      return { ok: false, reason: "画像のサイズが 0 バイトです。" };
    }
    // 上限を超える画像は拒否する
    if (size_bytes > MAX_BYTES) {
      return { ok: false, reason: "画像のサイズは " + MAX_BYTES + " バイト以下にしてください。" };
    }
    // 許す形式以外は拒否する
    if (ALLOWED_MIME.indexOf(mime) < 0) {
      return { ok: false, reason: "未対応の形式です: " + String(mime) + "（png・jpeg・webp・gif のみ）" };
    }
    return { ok: true, kind: mime };
  }

  var api = {
    checkImageAttach: checkImageAttach,
    ALLOWED_MIME: ALLOWED_MIME,
    MAX_BYTES: MAX_BYTES
  };

  // 画面（ブラウザ）では window に置き、app.js から使う
  if (root) { root.OLLImageAttach = api; }
  // 試験（node）から require する口
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
})(typeof window !== "undefined" ? window : null);
