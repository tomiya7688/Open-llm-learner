// 学習画面の「計算の関数を探して実行」欄の純粋な部品。通信と画面には触れない。
// 一覧（utility_call_list の entries）から名前で絞り込み（filterEntries）、選んだ関数の引数の JSON を検査して要求を作る（buildCallRequest）。
// 画面（app.js）と試験（tools/gui/test_utility_call_view.js）の両方から使う。要求の形は utility_dispatch.py の utility_call に合わせる。
(function (root) {
  "use strict";

  // {"責務":"一覧を名前の一部で絞り込み、先頭から件数の上限まで返す","処理":["空白で区切った語をすべて含むものだけ残す","大文字小文字を区別しない","上限の件数で切る"],"引数":{"entries":"一覧の配列","query":"検索語","limit":"返す件数"},"戻り値":"絞り込んだ一覧の配列","エラー":"なし（entries が配列でなければ空の配列）"}
  function filterEntries(entries, query, limit) {
    if (!Array.isArray(entries)) { return []; }
    var words = String(query || "").toLowerCase().split(/\s+/).filter(function (w) { return w !== ""; });
    var max = typeof limit === "number" && limit > 0 ? limit : 50;
    var out = [];
    for (var i = 0; i < entries.length && out.length < max; i++) {
      var e = entries[i];
      var hay = (e.module + " " + e.function + " " + (e.doc || "")).toLowerCase();
      var ok = words.every(function (w) { return hay.indexOf(w) !== -1; });
      if (ok) { out.push(e); }
    }
    return out;
  }

  // {"責務":"一覧の 1 件を欄に出す一行の文にする","処理":["モジュール.関数 の形にする","引数の名前を必須の印つきで並べる"],"引数":{"entry":"一覧の 1 件"},"戻り値":"一行の文字列","エラー":"なし"}
  function describeEntry(entry) {
    var params = (entry.params || []).map(function (p) {
      return p.name + (p.required ? "（必須）" : "");
    });
    return entry.module + "." + entry.function + "（" + (params.length ? params.join("、") : "引数なし") + "）";
  }

  // {"責務":"引数の JSON の欄を読み、一覧の関数に対して正しい要求を作る","処理":["空の欄は {} とみなす","JSON として読み、辞書であることを確かめる","一覧にない引数名と、足りない必須の引数を errors に入れる"],"引数":{"entry":"選んだ一覧の 1 件","text":"引数の JSON の文字列"},"戻り値":"{ok, errors, req}（errors は欄名をキーにした文）","エラー":"JSON の誤りは errors に入れ、要求は作らない"}
  function buildCallRequest(entry, text) {
    var errors = {};
    if (!entry) { return { ok: false, errors: { function: "関数を選んでください" }, req: null }; }
    var kwargs = {};
    var raw = String(text || "").trim();
    if (raw !== "") {
      try {
        kwargs = JSON.parse(raw);
      } catch (e) {
        return { ok: false, errors: { kwargs: "引数は JSON で書いてください（例: {\"x\": 1}）" }, req: null };
      }
      if (kwargs === null || typeof kwargs !== "object" || Array.isArray(kwargs)) {
        return { ok: false, errors: { kwargs: "引数は {} の形の辞書で書いてください" }, req: null };
      }
    }
    var names = {};
    (entry.params || []).forEach(function (p) { names[p.name] = p; });
    var unknown = Object.keys(kwargs).filter(function (k) { return !names[k]; });
    if (unknown.length) {
      errors.kwargs = "この関数にない引数があります: " + unknown.join("、");
    }
    var missing = (entry.params || []).filter(function (p) {
      return p.required && !Object.prototype.hasOwnProperty.call(kwargs, p.name);
    }).map(function (p) { return p.name; });
    if (missing.length && !errors.kwargs) {
      errors.kwargs = "必須の引数が足りません: " + missing.join("、");
    }
    if (Object.keys(errors).length) { return { ok: false, errors: errors, req: null }; }
    return { ok: true, errors: {}, req: { module: entry.module, function: entry.function, kwargs: kwargs } };
  }

  var api = { filterEntries: filterEntries, describeEntry: describeEntry, buildCallRequest: buildCallRequest };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OllUtilityCallView = api; }
})(typeof window !== "undefined" ? window : (typeof globalThis !== "undefined" ? globalThis : this));
