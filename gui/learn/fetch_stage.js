// 元モデルの取得（model_fetch）の段階を、画面に出す一行の文字列にする純粋な部品（W37）。
// サーバーは取得の途中の進みを返さない（model_fetch に進捗の出力は無い）ため、画面に出せる段階は「開始・完了・失敗」だけである。
// 取得中・検査中の段階は、サーバーの進みが届くまで出さない。token の値は受け取らず、文字列にも入れない。
// 通信・DOM・ファイルには触れない。画面（app.js）と試験（tools/gui/test_fetch_stage.js）の両方から使う。
(function (root) {
  "use strict";

  // {"責務":"取得の段階と付随の情報から、画面に出す一行の日本語の文を作る","処理":["段階が start・done・failed のどれでもなければ、段階が不明な旨の文を返す","start は取得の開始の文を返す","done は取得の完了の文を返し、ファイルの数が有限の非負の数の時だけ添える","failed は失敗の文を返し、理由が文字列で空でなければ理由を添える（理由は呼び出し側がサーバーの伏せた文を渡す）"],"引数":{"stage":"段階の名前（start・done・failed）","info":"付随の情報の辞書。done では files（ファイルの数）、failed では reason（サーバーが返した理由の文字列）。無ければ省く"},"戻り値":"画面のステータスに出す日本語の文字列","副作用":"なし","エラー":"なし（例外を投げない）"}
  function fetchStageText(stage, info) {
    var extra = info && typeof info === "object" ? info : {};
    if (stage === "start") {
      return "取得を開始しました。サーバーからは途中の進みが届かないため、完了か失敗かを待っています。";
    }
    if (stage === "done") {
      var files = extra.files;
      if (typeof files === "number" && isFinite(files) && files >= 0) {
        return "取得が完了しました（ファイル " + Math.floor(files) + " 個）";
      }
      return "取得が完了しました";
    }
    if (stage === "failed") {
      var reason = typeof extra.reason === "string" ? extra.reason.trim() : "";
      return reason === "" ? "取得に失敗しました" : "取得に失敗しました: " + reason;
    }
    return "取得の段階が不明です（" + String(stage) + "）";
  }

  var api = { fetchStageText: fetchStageText };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OllFetchStage = api; }
})(typeof window !== "undefined" ? window : (typeof self !== "undefined" ? self : undefined));
