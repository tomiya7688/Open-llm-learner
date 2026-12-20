// GPU 退避計画の記録（vram_eviction_record.record_eviction_plan が状態 JSON に書いた列）を、学習画面に読み取り専用で出す（G13）。
// 読むだけで、状態は書き換えない。記録が無い・壊れている時は「記録なし」として扱い、例外で画面を止めない。通信はしない。
(function (root) {
  "use strict";

  // {"責務":{"MAX":"画面に出す最大件数（新しい順）"},
  //  "補足":"状態ファイルは古い順に追記されるため、表示は末尾（新しい記録）から MAX 件を使う"}
  var MAX = 20;

  // {"責務":{"EMPTY_TEXT":"記録が無い時に画面へ出す文字"},
  //  "補足":"画面の文言の仕様。変える時は試験も合わせる"}
  var EMPTY_TEXT = "記録なし";

  // {"責務":{"isFiniteNumber":"値が有限の数（bool を除く）かどうかを判定する"},
  //  "処理":["typeof が number で、有限かどうかを返す"],
  //  "引数":{"v":"判定する値"},"戻り値":"有限の数なら true、それ以外は false","エラー":"なし（判定のみ）"}
  function isFiniteNumber(v) {
    return typeof v === "number" && isFinite(v);
  }

  // {"責務":{"normalize":"退避計画の記録一件を、表示に使える形に整える"},
  //  "処理":["オブジェクトでなければ null を返す","need_mb・freed_mb が有限の数、enough が bool、evict が文字列の配列でなければ null","at・requester・note は文字列の時だけ入れ、それ以外は空文字にする"],
  //  "引数":{"r":"記録の一件（任意の値）"},
  //  "戻り値":"整えた {at, requester, need_mb, freed_mb, enough, evict, note} または null",
  //  "エラー":"例外は投げない"}
  function normalize(r) {
    if (!r || typeof r !== "object") { return null; }
    if (!isFiniteNumber(r.need_mb) || !isFiniteNumber(r.freed_mb)) { return null; }
    if (typeof r.enough !== "boolean") { return null; }
    if (!Array.isArray(r.evict)) { return null; }
    for (var i = 0; i < r.evict.length; i++) {
      if (typeof r.evict[i] !== "string") { return null; }
    }
    var str = function (v) { return typeof v === "string" ? v : ""; };
    return {
      at: str(r.at),
      requester: str(r.requester),
      need_mb: r.need_mb,
      freed_mb: r.freed_mb,
      enough: r.enough,
      evict: r.evict.slice(),
      note: str(r.note)
    };
  }

  // {"責務":{"parse":"状態 JSON（文字列または配列）を、表示用の記録の配列（新しい順）にする。読めなければ空",
  //   "処理":["文字列なら JSON として読む。読めなければ空の配列","配列でなければ空の配列","末尾（新しい記録）から順に normalize し、有効なものだけを MAX 件まで残す"]},
  //  "引数":{"raw":"状態 JSON の文字列、または読み込み済みの配列（null も可）"},
  //  "戻り値":"記録の配列（新しい順）","エラー":"例外は投げない。壊れた値は空として扱う"}
  function parse(raw) {
    var data = raw;
    if (typeof raw === "string") {
      try { data = JSON.parse(raw); } catch (err) { return []; }
    }
    if (!Array.isArray(data)) { return []; }
    var out = [];
    for (var i = data.length - 1; i >= 0 && out.length < MAX; i--) {
      var n = normalize(data[i]);
      if (n) { out.push(n); }
    }
    return out;
  }

  // {"責務":{"describe":"記録の一件を画面に出す一行の文字にする"},
  //  "処理":["一件を normalize する。不正なら空文字","時刻・要求者は空でなければ先頭に付ける","必要量・解放量・足りたか・退避候補（無ければ「なし」）を並べる"],
  //  "引数":{"r":"記録の一件"},"戻り値":"表示用の文字列（一件が不正なら空文字）","エラー":"例外は投げない"}
  function describe(r) {
    var n = normalize(r);
    if (!n) { return ""; }
    var parts = [];
    if (n.at) { parts.push(n.at); }
    if (n.requester) { parts.push("要求者 " + n.requester); }
    parts.push("必要 " + n.need_mb + " MB");
    parts.push("解放 " + n.freed_mb + " MB");
    parts.push("退避候補 " + (n.evict.length ? n.evict.join(", ") : "なし"));
    parts.push(n.enough ? "足りた" : "足りなかった");
    if (n.note) { parts.push(n.note); }
    return parts.join(" / ");
  }

  // {"責務":{"summary":"記録の件数から、画面の案内文を決める"},
  //  "処理":["記録が 0 件なら EMPTY_TEXT を返す","あれば件数を含む文を返す"],
  //  "引数":{"list":"parse の結果の配列"},"戻り値":"案内の文字列","エラー":"例外は投げない"}
  function summary(list) {
    var items = Array.isArray(list) ? list : [];
    if (items.length === 0) { return EMPTY_TEXT; }
    return "退避計画の記録 " + items.length + " 件（新しい順）";
  }

  // {"責務":{"render":"退避計画の記録を画面の要素へ描く。読み取りだけで、状態は変えない"},
  //  "処理":["案内の要素（summaryEl）に summary の文字を入れる","一覧の要素（listEl）を空にし、記録ごとに li を describe の文字で足す","要素が無ければ何もしない"],
  //  "引数":{"doc":"document 相当（createElement・getElementById を持つ）","list":"parse の結果の配列","ids":"{summary, list} の要素 id"},
  //  "戻り値":"なし","エラー":"例外は投げない（要素が無い・doc が無い時は何もしない）",
  //  "副作用":"指定の要素の textContent と子要素を書き換える"}
  function render(doc, list, ids) {
    if (!doc || typeof doc.getElementById !== "function") { return; }
    var summaryEl = doc.getElementById(ids && ids.summary);
    var listEl = doc.getElementById(ids && ids.list);
    var items = Array.isArray(list) ? list : [];
    if (summaryEl) { summaryEl.textContent = summary(items); }
    if (!listEl) { return; }
    listEl.textContent = "";
    items.forEach(function (r) {
      var text = describe(r);
      if (!text) { return; }
      var li = doc.createElement("li");
      li.textContent = text;
      listEl.appendChild(li);
    });
  }

  var api = { MAX: MAX, EMPTY_TEXT: EMPTY_TEXT, normalize: normalize, parse: parse, describe: describe, summary: summary, render: render };
  root.EvictionPanel = api;
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
})(typeof window !== "undefined" ? window : globalThis);
