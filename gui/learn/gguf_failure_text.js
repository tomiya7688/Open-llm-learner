// GGUF への書き出し（配信の段階）が失敗した時、サーバーが返した理由を利用者向けの日本語の文にする純粋関数（W20）。
// 理由の文字列は core/cmd/mods/train/runtime_export.py（_gguf_for・runtime_export）と trainer.py の export_gguf が出す文に合わせる。
// 通信・DOM・ファイルには触れない。画面（app.js）と試験（tools/gui/test_gguf_failure_text.js）の両方から使う。
(function (root) {
  "use strict";

  // 既知の理由の並び。上から順に一致を探し、最初に当たったものを使う（n-gram の理由を先に判定する）
  var RULES = [
    { match: ["config.json と model.pt"], text: "この成果物は神経モデルの重み（model.pt）を持たないため、GGUF を作れません。n-gram の成果物では GGUF は作れません。GGUF は llama の構造の神経モデルだけ書き出せます。" },
    { match: ["GGUF にできない成果物"], text: "この成果物は GGUF に書き出せない構造のため、書き出しを拒否しました。GGUF は llama の構造の神経モデルだけ書き出せます。" },
    { match: ["torch が使えません"], text: "GGUF を作るための torch が使えないため、書き出せません。torch の環境を確かめてください。" },
    { match: [".gguf が複数あります"], text: "成果物のフォルダに GGUF が複数あるため、どれを使うか決められません。一つだけ残してください。" },
    { match: ["書き出し先のフォルダがありません"], text: "書き出し先のフォルダがありません。先に作るか、別の場所を指定してください。" },
    { match: ["model_dir（成果物のフォルダ）がありません"], text: "成果物のフォルダが見つかりません。学習で作った出力先を指定してください。" }
  ];

  // {"責務":"サーバーが返した GGUF の書き出しの理由（文字列）を、利用者向けの日本語の文にする。既知の理由は案内の文に言い換え、未知の理由はそのまま添える","処理":["理由が空・文字列でなければ、理由が返らなかった旨の文を返す","既知の並び（RULES）を上から調べ、含む文字列があればその案内の文を返す","どれにも当たらなければ、理由をそのまま添えた文を返す"],"引数":{"reason":"サーバーが返した理由の文字列（error の文）。無い時は空文字や null"},"戻り値":"画面のステータスに出す日本語の文字列","副作用":"なし","エラー":"なし（例外を投げない）"}
  function ggufFailureText(reason) {
    if (typeof reason !== "string" || reason.trim() === "") {
      return "GGUF の書き出しに失敗しました（サーバーから理由が返されませんでした）。";
    }
    for (var i = 0; i < RULES.length; i++) {
      var rule = RULES[i];
      for (var j = 0; j < rule.match.length; j++) {
        if (reason.indexOf(rule.match[j]) >= 0) { return rule.text; }
      }
    }
    return "GGUF の書き出しに失敗しました: " + reason.trim();
  }

  var api = { ggufFailureText: ggufFailureText };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.OllGgufFailureText = api;
})(typeof window !== "undefined" ? window : globalThis);
