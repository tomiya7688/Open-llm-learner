// 保存点からの再開の状態の日本語の表示文を作る純粋な部品（Z217）。
// 通信・DOM・タイマーには触れない。画面（app.js）と試験（tools/gui/test_resume_status_text.js）の両方から使う。
(function (root) {
  "use strict";

  // {"責務":"step が 0 以上の整数かを確かめる","引数":{"v":"確かめる値"},"戻り値":"0 以上の整数なら真","副作用":"なし","エラー":"例外は投げない（違えば偽）"}
  function isStep(v) {
    return typeof v === "number" && Number.isInteger(v) && v >= 0;
  }

  // {"責務":"保存点の有無と step から、再開の状態の一行を作る","処理":["status がオブジェクトで、has_checkpoint が真偽値かを確かめる","has_checkpoint が偽なら「最初から始まります」の文を返す","真なら step が 0 以上の整数かを確かめ、違えば Error を投げる","「保存点から再開できます（step N）」の文を返す"],"引数":{"status":"{has_checkpoint: 真偽値, step: 0 以上の整数 または null}"},"戻り値":"表示する一行","副作用":"なし","エラー":"status の形が違う時、または has_checkpoint が真で step が無い・範囲外の時は日本語の Error を投げる"}
  function resumeStatusText(status) {
    if (!status || typeof status !== "object") { throw new Error("再開の状態はオブジェクトで指定してください"); }
    if (typeof status.has_checkpoint !== "boolean") { throw new Error("has_checkpoint は真偽値で指定してください"); }
    if (!status.has_checkpoint) { return "保存点がありません。最初から始まります"; }
    if (!isStep(status.step)) {
      throw new Error("保存点がある時は step を 0 以上の整数で指定してください");
    }
    return "保存点から再開できます（step " + status.step + "）";
  }

  var api = {
    resumeStatusText: resumeStatusText
  };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OllResumeStatusText = api; }
})(typeof window !== "undefined" ? window : (typeof self !== "undefined" ? self : undefined));
