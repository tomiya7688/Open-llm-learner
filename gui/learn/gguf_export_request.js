// 学習画面の「GGUF に書き出す」（W20）の要求を作る純粋な部品。成果物のフォルダ・書き出し先・書き出し形式を検査し、runtime_export の要求を返す。
// 通信・DOM・ファイルには触れない。画面（app.js）と試験（tools/gui/test_gguf_export_request.js）の両方から使う。
(function (root) {
  "use strict";

  var EXPORT_OP = "runtime_export"; // 書き出しは既存の runtime_export の op を呼ぶ（trainer.OPS の登録済みの op）
  var TARGETS = ["ollama", "lm_studio"]; // runtime_export.TARGETS と同じ並び

  // {"責務":"文字列の入力値を前後の空白を除いて返す。文字列でない・空の時は空文字にする","引数":{"s":"入力の値（文字列以外も来うる）"},"戻り値":"前後の空白を除いた文字列。空なら空文字"}
  function trimmed(s) {
    return typeof s === "string" ? s.trim() : "";
  }

  // {"責務":"GGUF の書き出しの要求（runtime_export の要求）を作る。成果物のフォルダが空なら呼ばずに案内の文を返す","処理":["成果物のフォルダ（model_dir）が空なら、呼ばずに案内の文を返す","書き出し先（out_dir）が空なら、呼ばずに案内の文を返す","書き出し形式（target）が既知でなければ ollama にする","検査が通れば runtime_export の要求を返す"],"引数":{"modelDir":"成果物のフォルダのパス（入力欄の値）","outDir":"書き出し先のフォルダのパス（入力欄の値）","target":"書き出し形式（ollama か lm_studio）。省略や未知の値は ollama"},"戻り値":"{ok:true, op, req} または {ok:false, error}（error は画面に出す日本語の案内）","副作用":"なし","エラー":"なし（例外を投げない）"}
  function buildGgufExportRequest(modelDir, outDir, target) {
    var model = trimmed(modelDir);
    var out = trimmed(outDir);
    if (model === "") {
      return { ok: false, error: "成果物のフォルダが空です。学習で作った成果物のフォルダを入力してください。" };
    }
    if (out === "") {
      return { ok: false, error: "書き出し先のフォルダが空です。書き出し先を入力してください。" };
    }
    var t = TARGETS.indexOf(target) >= 0 ? target : "ollama";
    return { ok: true, op: EXPORT_OP, req: { target: t, model_dir: model, out_dir: out } };
  }

  var api = { buildGgufExportRequest: buildGgufExportRequest, EXPORT_OP: EXPORT_OP, TARGETS: TARGETS };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.OllGgufExportRequest = api;
})(typeof window !== "undefined" ? window : globalThis);
