// 学習画面の再開ボタン（G14）の表示を決める純粋な部品。
// 再開状態の検査 op（resume_state_check）の結果 {ok, errors} から、ボタンを押せるか・添える文を決める。
// 通信と DOM には触れない。画面（app.js）と試験（tools/gui/test_resume_button.js）の両方から使う。
// 検査の基準は Python の check_resume_state に一つだけ置き、ここでは結果の形だけを読む。
(function (root) {
  "use strict";

  // {"責務":"検査の結果を、再開ボタンの可否と添える文にする。ok が真で errors が空の時だけ押せる","処理":["res が対象外（null・非オブジェクト）なら押せず、状態を確かめられない文にする","ok が真でも errors に項目があれば押さない（検査の結果の矛盾を安全側に倒す）","押せない時は errors の文を理由として連ねる"],"引数":{"res":"resume_state_check の結果 {ok, errors}"},"戻り値":{"enabled":"押せるなら真","text":"画面に出す状態の文","reasons":"押せない時の理由の文の list（押せる時は空）"},"副作用":"なし","補足":["errors は文字列だけを採る（それ以外は捨てる）"]}
  function resumeButtonView(res) {
    if (!res || typeof res !== "object") {
      return { enabled: false, text: "再開の状態を確かめられませんでした", reasons: ["再開の状態の検査の結果がありません"] };
    }
    var errors = Array.isArray(res.errors) ? res.errors.filter(function (e) { return typeof e === "string" && e !== ""; }) : [];
    if (res.ok !== true || errors.length > 0) {
      var reasons = errors.length > 0 ? errors : ["再開の状態が不正なため、再開しません"];
      return { enabled: false, text: "再開できません: " + reasons.join("、"), reasons: reasons };
    }
    return { enabled: true, text: "再開の状態は正常です。中断した学習を再開できます", reasons: [] };
  }

  var api = { resumeButtonView: resumeButtonView };
  root.OllResumeButton = api;
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
})(typeof window !== "undefined" ? window : globalThis);
