// 入力データの検査（dataset_check op）の入力を確かめ、結果を利用者向けの日本語の行にする純粋関数（W39）。
// 種類と項目は core/cmd/mods/train/datacheck.py（dataset_check・check_*）の戻り値に合わせる。
// 通信・DOM・ファイルには触れない。画面（app.js）と試験（tools/gui/test_dataset_check_view.js）の両方から使う。
(function (root) {
  "use strict";

  // 検査できる種類と、画面に出す名前。サーバー側の KINDS（datacheck.py）と同じ並びにする
  var KINDS = [
    { value: "text", label: "テキスト（1 ファイル）" },
    { value: "labelled", label: "ラベル付きテキスト（ラベル<TAB>文）" },
    { value: "images", label: "画像と説明文（JSON）" },
    { value: "image_labelled", label: "画像とラベル（JSON）" }
  ];
  var OP_NAME = "dataset_check"; // サーバー側の op の名前（trainer.py の OPS）

  // {"責務":"データ検査の入力（種類とパス）を確かめ、dataset_check に送る要求を作る","処理":["パスが空でない文字列かを確かめる（前後の空白は除く）","種類が KINDS の値のどれかを確かめる","誤りは error に入れ、req は作らない"],"引数":{"kind":"種類の文字列（text・labelled・images・image_labelled）","path":"検査するファイルのパス"},"戻り値":"{ok, req, error}。ok が偽なら req は null で error に理由の文","副作用":"なし","エラー":"なし（例外を投げない）"}
  function buildDatasetCheckRequest(kind, path) {
    var p = typeof path === "string" ? path.trim() : "";
    if (p === "") { return { ok: false, req: null, error: "検査するデータのパスを入力してください" }; }
    var known = KINDS.some(function (k) { return k.value === kind; });
    if (!known) { return { ok: false, req: null, error: "データの種類を選んでください" }; }
    return { ok: true, req: { kind: kind, path: p }, error: "" };
  }

  // 数の表示（件数の桁区切りは付けず、そのまま文字列にする）
  // {"責務":"値が数なら文字列にし、数でなければ「不明」を返す","引数":{"v":"サーバーの値"},"戻り値":"文字列"}
  function num(v) {
    return typeof v === "number" && isFinite(v) ? String(v) : "不明";
  }

  // ラベルごとの件数の辞書を「ラベル: 件数」の並びの文字列にする
  // {"責務":"ラベルごとの件数を一行の文にする","引数":{"labels":"{ラベル: 件数} の辞書"},"戻り値":"文字列（無い時は「なし」）"}
  function labelText(labels) {
    if (!labels || typeof labels !== "object") { return "なし"; }
    var keys = Object.keys(labels).sort(); // サーバーの辞書の順（ラベルの昇順）に揃える
    if (keys.length === 0) { return "なし"; }
    return keys.map(function (k) { return k + ": " + num(labels[k]) + " 件"; }).join("、");
  }

  // {"責務":"サーバーの dataset_check の結果を、画面に出す日本語の行の並びにする（件数・文字数・警告など）","処理":["種類ごとに、件数・文字数・ラベルの件数・重複・壊れた行・警告を行にする","結果が無い・形が違う時は、結果が返らなかった旨の一行にする"],"引数":{"res":"dataset_check の応答の result（{kind, result}）"},"戻り値":"文字列の配列（画面の一覧の各行）","副作用":"なし","エラー":"なし（例外を投げない）"}
  function summarizeDatasetCheck(res) {
    var r = res && res.result ? res.result : null;
    var kind = r && r.kind ? r.kind : (res && res.kind);
    var d = r && r.result ? r.result : null;
    if (!d || typeof d !== "object") { return ["検査の結果が返りませんでした"]; }
    var lines = [];
    if (kind === "text") {
      lines.push("文字数（バイト数）: " + num(d.bytes));
      lines.push("使われた byte の種類: " + num(d.distinct_bytes));
      lines.push("改行の数（行数の目安）: " + num(d.lines));
    } else if (kind === "labelled") {
      lines.push("正しい行の件数: " + num(d.rows));
      lines.push("ラベルごとの件数: " + labelText(d.labels));
      lines.push("重複した行: " + num(d.duplicates) + " 件");
      var bad = Array.isArray(d.bad_lines) ? d.bad_lines : [];
      lines.push("壊れた行: " + bad.length + " 件" + (bad.length ? "（行番号 " + bad.slice(0, 10).join(", ") + (bad.length > 10 ? " ほか" : "") + "）" : ""));
    } else if (kind === "images" || kind === "image_labelled") {
      lines.push("件数（組の数）: " + num(d.examples));
      lines.push("チャネル数: " + num(d.channels) + "（1 は濃淡、3 は色）");
      if (kind === "image_labelled") { lines.push("ラベルごとの件数: " + labelText(d.labels)); }
    } else {
      lines.push("未知の種類の結果です: " + String(kind));
    }
    var warnings = Array.isArray(d.warnings) ? d.warnings : [];
    warnings.forEach(function (w) { lines.push("警告: " + String(w)); });
    return lines;
  }

  var api = { OP_NAME: OP_NAME, KINDS: KINDS, buildDatasetCheckRequest: buildDatasetCheckRequest, summarizeDatasetCheck: summarizeDatasetCheck };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.OllDatasetCheckView = api;
})(typeof window !== "undefined" ? window : globalThis);
