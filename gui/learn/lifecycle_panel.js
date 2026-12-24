// 成果物の段階の操作（utility_artifact_lifecycle_op）に送る要求を、画面の入力から作る純粋な関数。通信・DOM・ファイルには触れない。
// 画面の操作名（promote・rollback・gc）を、操作の規格の action（promote・rollback・gc_plan）に直し、必須の欄を検査する。
// ブラウザでは globalThis.lifecyclePanel、Node では module.exports から使える。
(function (root) {
  "use strict";

  // 画面の操作名ごとに、送る操作の名前と必須の欄（キー・見出し・型）を決める。gc は計画だけを送る（削除の gc_apply は画面に出さない）
  var ACTIONS = {
    promote: { wire: "promote", fields: [
      { key: "candidate_dir", label: "候補のフォルダ", kind: "path" },
      { key: "canonical_dir", label: "正本のフォルダ", kind: "path" }
    ] },
    rollback: { wire: "rollback", fields: [
      { key: "canonical_dir", label: "正本のフォルダ", kind: "path" },
      { key: "backup_dir", label: "退避先のフォルダ", kind: "path" }
    ] },
    gc: { wire: "gc_plan", fields: [
      { key: "artifact_dirs", label: "成果物のフォルダ", kind: "list" },
      { key: "keep_count", label: "保持する件数", kind: "count" }
    ] }
  };

  // {"責務":{"isBlankText":"値が空（または空白だけ）の文字列かを確かめる"},
  //  "処理":["値が文字列でなければ空として扱う","前後の空白を除いて空なら true を返す"],
  //  "引数":{"value":"検査する値（任意）"},
  //  "戻り値":"空なら true、値があれば false",
  //  "副作用":"なし",
  //  "エラー":"例外は投げない",
  //  "補足":"画面の欄の値は文字列で来るため、空欄と空白だけの欄を同じに扱う"}
  function isBlankText(value) {
    return typeof value !== "string" || value.trim() === "";
  }

  // {"責務":{"checkField":"一つの必須の欄を検査し、通れば送る値を返す"},
  //  "処理":["件数の欄は 0 以上の整数（数値）であることを確かめる","一覧の欄は文字列か文字列の配列を、空でない項目だけの配列にする（項目が無ければ誤り）","パスの欄は空なら「（見出し）を入力してください」の誤りを返し、前後の空白を除いた文字列にする"],
  //  "引数":{"field":"ACTIONS の欄の定義（key・label・kind）","values":"画面の値の辞書（キーごとの値）"},
  //  "戻り値":"{ok: true, value: 送る値} または {ok: false, error: 日本語の誤り文}",
  //  "副作用":"なし",
  //  "エラー":"例外は投げない（誤りは戻り値の error で返す）",
  //  "補足":"件数は文字列でも数値でも受け付け、小数や負の数は誤りにする"}
  function checkField(field, values) {
    var raw = values[field.key];
    if (field.kind === "count") {
      var n = typeof raw === "string" ? (raw.trim() === "" ? NaN : Number(raw.trim())) : raw;
      if (typeof n !== "number" || !Number.isInteger(n) || n < 0) {
        return { ok: false, error: field.label + "は 0 以上の整数で入力してください" };
      }
      return { ok: true, value: n };
    }
    if (field.kind === "list") {
      // 一覧は文字列（一つのパス）でも文字列の配列でも受け付け、空の項目は除く
      var items = (Array.isArray(raw) ? raw : [raw]).filter(function (x) { return !isBlankText(x); }).map(function (x) { return x.trim(); });
      if (items.length === 0) { return { ok: false, error: field.label + "を入力してください" }; }
      return { ok: true, value: items };
    }
    if (isBlankText(raw)) { return { ok: false, error: field.label + "を入力してください" }; }
    return { ok: true, value: raw.trim() };
  }

  // {"責務":{"buildLifecycleForm":"画面の操作名と入力から、成果物の段階の操作に送る要求（{action, ...}）を作る"},
  //  "処理":["操作名が promote・rollback・gc のどれでもなければ、日本語の誤りを返す","操作ごとの必須の欄を順に検査し、最初の誤りを返す","通れば action に操作の規格の名前（gc は gc_plan）を入れ、欄の値を足した要求を返す"],
  //  "引数":{"action":"画面の操作名（promote・rollback・gc）","values":"欄の値の辞書。promote は candidate_dir・canonical_dir、rollback は canonical_dir・backup_dir、gc は artifact_dirs（一覧）と keep_count（件数）を持つ"},
  //  "戻り値":"{ok: true, req: {action, ...}} または {ok: false, error: 日本語の誤り文}",
  //  "副作用":"なし（要求を作るだけで、送信やファイルへの作用はしない）",
  //  "エラー":"例外は投げない（不明な操作・欠けた欄・型の誤りは error で返す）",
  //  "補足":"gc は計画だけを送る（gc_plan は読むだけ）。values が辞書でなければ空の欄として扱う"}
  function buildLifecycleForm(action, values) {
    var spec = Object.prototype.hasOwnProperty.call(ACTIONS, action) ? ACTIONS[action] : null;
    if (spec === null) { return { ok: false, error: "操作は promote・rollback・gc のどれかを選んでください" }; }
    var vals = values !== null && typeof values === "object" ? values : {};
    var req = { action: spec.wire };
    for (var i = 0; i < spec.fields.length; i++) {
      var r = checkField(spec.fields[i], vals);
      if (!r.ok) { return r; }
      req[spec.fields[i].key] = r.value;
    }
    return { ok: true, req: req };
  }

  // {"責務":{"formValues":"画面の三つの欄（パス・もう一方のパス・件数）を、操作ごとの要求の欄（キーの辞書）に割り振る"},
  //  "処理":["promote は path を candidate_dir、other を canonical_dir にする","rollback は path を canonical_dir、other を backup_dir にする","gc は path を artifact_dirs、keep を keep_count にする","未知の操作は空の辞書を返す"],
  //  "引数":{"action":"画面の操作名","path":"成果物のフォルダの欄の値","other":"もう一方のフォルダの欄の値（正本または退避先）","keep":"件数の欄の値（文字列でも数値でもよい）"},
  //  "戻り値":"buildLifecycleForm の values に渡す辞書",
  //  "副作用":"なし",
  //  "エラー":"例外は投げない",
  //  "補足":"画面の欄の名前と要求のキーを結ぶ表で、検査は buildLifecycleForm に任せる"}
  function formValues(action, path, other, keep) {
    if (action === "promote") { return { candidate_dir: path, canonical_dir: other }; }
    if (action === "rollback") { return { canonical_dir: path, backup_dir: other }; }
    if (action === "gc") { return { artifact_dirs: path, keep_count: keep }; }
    return {};
  }

  var api = { buildLifecycleForm: buildLifecycleForm, formValues: formValues };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.lifecyclePanel = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
