// 学習データの事前検査（preflight op）の結果を、利用者向けの日本語の行にする純粋関数。
// 通信・DOM・ファイルには触れない。画面（app.js）と試験（tools/gui/test_preflight_view.js）の両方から使う。
// ブラウザでは globalThis.preflightView、Node では module.exports から使える。
(function (root) {
  "use strict";

  // 一覧に出す最大の行数（「ほか N 件」の行を含む）
  var MAX_LINES = 20;

  // {"責務":"問題の一覧を、画面に出せる行の数に切り詰めて日本語の行にする","処理":["問題が MAX_LINES 以下ならそのまま一行ずつ並べる","超えたら先頭から MAX_LINES - 1 行を出し、残りの件数を「ほか N 件」の行にする"],"引数":{"problems":"問題の文字列の配列（空でも可）"},"戻り値":"行の配列（最大 MAX_LINES 行）","エラー":"例外は投げない","副作用":"なし","補足":"「ほか」の行を含めて最大 20 行に収めるため、表示する問題は 19 件になる"}
  function limitLines(problems) {
    if (problems.length <= MAX_LINES) { return problems.slice(); }
    var shown = problems.slice(0, MAX_LINES - 1);
    shown.push("ほか " + (problems.length - (MAX_LINES - 1)) + " 件");
    return shown;
  }

  // {"責務":"検査の報告（preflight の戻り値）を、利用者向けの日本語の行の配列にする","処理":["報告が無い・オブジェクトでない時は「検査の結果がありません」の一行を返す","ok が真なら「問題なし」の一行を返す","ok が偽なら errors と warnings を先に並べ、limitLines で行数を切り詰める","問題が一つも無いのに ok が偽なら、内容が返らなかった旨の一行にする"],"引数":{"result":"preflight の報告（{ok, errors, warnings, ...}）。null や undefined も可"},"戻り値":"日本語の行の配列（空にはならない・最大 MAX_LINES 行）","エラー":"例外は投げない","副作用":"なし","補足":"errors と warnings が配列でない時は空として扱う。表示の形だけを決め、判定は報告の ok に従う"}
  function preflightText(result) {
    if (result === null || typeof result !== "object" || Array.isArray(result)) {
      return ["検査の結果がありません"];
    }
    if (result.ok === true) { return ["問題なし"]; }
    var errors = Array.isArray(result.errors) ? result.errors : [];
    var warnings = Array.isArray(result.warnings) ? result.warnings : [];
    var problems = errors.concat(warnings).map(function (p) { return String(p); });
    if (problems.length === 0) {
      return ["問題があります（内容は返りませんでした）"];
    }
    return limitLines(problems);
  }

  var api = { preflightText: preflightText, MAX_LINES: MAX_LINES };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.preflightView = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
