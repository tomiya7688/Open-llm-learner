// 学習画面の「train-all を実行」（W25）の要求と結果の表示文を作る純粋な部品。学習・パッケージ化・配信を 1 回で行う train_all の op の要求を検査して作り、結果から成否と成果物の場所の文を作る。
// 通信・DOM・ファイルには触れない。画面（app.js）と試験（tools/gui/test_train_all_request.js）の両方から使う。
(function (root) {
  "use strict";

  var OP = "train_all"; // 既存の train-all の処理をサーバーの op として呼ぶ（cli_pipeline.train_all_op）
  var ARCHES = ["ngram", "gru"]; // cli_pipeline.ARCH_TRAIN_OPS と同じ並び
  var TARGETS = ["ollama", "lm_studio"]; // cli_pipeline.EXPORT_TARGETS と同じ並び

  // {"責務":"文字列の入力値を前後の空白を除いて返す。文字列でない時は空文字にする","引数":{"s":"入力の値（文字列以外も来うる）"},"戻り値":"前後の空白を除いた文字列"}
  function trimmed(s) {
    return typeof s === "string" ? s.trim() : "";
  }

  // {"責務":"時間帯の欄の文字列（開始-終了、例 22-7）を確かめる。空は時間帯なし（キーを入れない）。形と時の範囲が正しい時だけ、要求の window に入れる文字列を返す","処理":["前後の空白を除く","空なら {ok:true, value:\"\"} を返す（従来どおり時間帯は無し）","「0〜99 の数字-0〜99 の数字」の形でなければ誤りを返す","開始と終了が 0〜23 の時で、同じ時でなければ {ok:true, value} を返す（誤りなら案内を返す）"],"引数":{"s":"時間帯の欄の値（文字列以外も来うる）"},"戻り値":"{ok, value, error}。value は要求に入れる文字列（空なら空文字）","副作用":"なし"}
  function parseWindowText(s) {
    var text = trimmed(s);
    if (text === "") { return { ok: true, value: "", error: "" }; }
    var m = /^([0-9]{1,2})-([0-9]{1,2})$/.exec(text);
    if (!m) { return { ok: false, value: "", error: "時間帯は 開始-終了 の時で入れてください（例: 22-7）。空にすると時間帯は使いません。" }; }
    var start = Number(m[1]);
    var end = Number(m[2]);
    if (start > 23 || end > 23) { return { ok: false, value: "", error: "時間帯の時は 0〜23 の範囲で入れてください。" }; }
    if (start === end) { return { ok: false, value: "", error: "時間帯の開始と終了は別の時にしてください。" }; }
    return { ok: true, value: text, error: "" };
  }

  // {"責務":"画面の入力から train_all の要求を作る。必須の欄が空なら呼ばずに案内を返す。時間帯は形が正しい時だけ window に入れ、配信は書き出し形式と書き出し先が両方ある時だけ要求に入れる","処理":["dataset・outDir・packageDir が空なら、その欄の案内を返す","arch は ngram・gru のどちらかにする（それ以外は ngram）","window が空なら入れない。あれば parseWindowText で確かめ、誤りなら案内を返す。正しい時は req.window に入れる","exportTarget が空なら配信は無し。あれば TARGETS に含まれ、かつ exportDir が空でないことを確かめる（誤りなら案内を返す）","通れば {ok, op, req} を返す"],"引数":{"v":"{dataset, outDir, packageDir, arch, window, exportTarget, exportDir}"},"戻り値":"{ok, op, req} または {ok:false, error}","副作用":"なし"}
  function buildTrainAllRequest(v) {
    var input = v || {};
    var dataset = trimmed(input.dataset);
    var outDir = trimmed(input.outDir);
    var packageDir = trimmed(input.packageDir);
    if (dataset === "") { return { ok: false, error: "学習に使うテキストのファイルを入力してください。" }; }
    if (outDir === "") { return { ok: false, error: "学習の成果物のフォルダを入力してください。" }; }
    if (packageDir === "") { return { ok: false, error: "パッケージのフォルダを入力してください。" }; }
    var arch = ARCHES.indexOf(input.arch) >= 0 ? input.arch : "ngram";
    var req = { dataset: dataset, out_dir: outDir, package_dir: packageDir, arch: arch };
    var win = parseWindowText(input.window);
    if (!win.ok) { return { ok: false, error: win.error }; }
    if (win.value !== "") { req.window = win.value; } // 空の時は window を入れない（従来どおり）
    var target = trimmed(input.exportTarget);
    var exportDir = trimmed(input.exportDir);
    if (target !== "") {
      if (TARGETS.indexOf(target) < 0) { return { ok: false, error: "配信の書き出し形式は ollama か lm_studio にしてください。" }; }
      if (exportDir === "") { return { ok: false, error: "配信の書き出し先のフォルダを入力してください（配信をしない時は形式を空にしてください）。" }; }
      req.export_target = target;
      req.export_dir = exportDir;
    }
    return { ok: true, op: OP, req: req };
  }

  // {"責務":"train_all の結果から、画面に出す成否の文と成果物の場所の文の一覧を作る。失敗は止まった手順の名前と理由を出す","処理":["res.ok が真なら成功の文を先頭に出す","偽なら error か、最初に失敗した手順の op と error から失敗の文を出す","artifacts があれば、成果物・パッケージ・配信（無ければ「配信なし」）の場所を並べる"],"引数":{"res":"train_all の結果（ok・steps・artifacts）"},"戻り値":"{ok, lines} の辞書。lines は表示する文の配列","副作用":"なし"}
  function summarizeTrainAll(res) {
    var r = res || {};
    var lines = [];
    var ok = r.ok === true;
    if (ok) {
      lines.push("学習・パッケージ化・配信が完了しました。");
    } else {
      var failed = (Array.isArray(r.steps) ? r.steps : []).filter(function (s) { return s && s.ok === false; })[0];
      var why = failed ? (failed.error || "理由は不明です") : (r.error || "理由は不明です");
      var where = failed && failed.op ? "（" + failed.op + " の段階）" : "";
      lines.push("途中で失敗しました" + where + ": " + why);
    }
    var a = r.artifacts;
    if (a) {
      lines.push("成果物の場所: " + (a.model_dir || "不明"));
      lines.push("パッケージの場所: " + (a.package_dir || "不明"));
      lines.push("配信の場所: " + (a.export_dir ? a.export_dir : "配信なし"));
    }
    return { ok: ok, lines: lines };
  }

  var api = { buildTrainAllRequest: buildTrainAllRequest, parseWindowText: parseWindowText, summarizeTrainAll: summarizeTrainAll, OP: OP, ARCHES: ARCHES, TARGETS: TARGETS };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.OllTrainAllRequest = api;
})(typeof window !== "undefined" ? window : globalThis);
