// チャット画面の会話の検索（U2905）。会話履歴（localStorage の oll.chat.history.v1 の中身）から、検索語を含む発言を探す。
// 通信や DOM に触れない純粋な関数だけを持つ。画面（app.js）と試験（tools/gui/test_history_search.js）の両方から使う。
(function (root) {
  "use strict";

  var CONTEXT = 20; // 一致の前後に残す文字数（抜粋の長さの上限）

  // {"責務":"会話履歴の中から検索語を含む発言を探し、位置・役割・前後の抜粋を返す（大文字小文字は区別しない）","処理":["history が列か、query が空でない文字列かを確かめる","発言ごとに text を小文字にして query を含むかを見る","一致した発言は一致の前後 CONTEXT 文字までを抜粋にする"],"引数":{"history":"[{role, text}] の列","query":"検索語（空でない文字列）"},"戻り値":"[{index, role, excerpt}] の列（index は history の位置）。一致が無ければ空の列","副作用":"なし","エラー":"history が列でない、query が空の時は Error"}
  function searchHistory(history, query) {
    if (!Array.isArray(history)) {
      throw new Error("履歴は列で渡してください");
    }
    if (typeof query !== "string" || query.trim() === "") {
      throw new Error("検索語は空でない文字列にしてください");
    }
    var needle = query.toLowerCase();
    var hits = [];
    for (var i = 0; i < history.length; i++) {
      var m = history[i];
      // 文字列でない発言は検索の対象にしない
      if (!m || typeof m.text !== "string") { continue; }
      var pos = m.text.toLowerCase().indexOf(needle);
      if (pos < 0) { continue; }
      var start = Math.max(0, pos - CONTEXT);
      var end = Math.min(m.text.length, pos + needle.length + CONTEXT);
      hits.push({ index: i, role: m.role, excerpt: m.text.slice(start, end) });
    }
    return hits;
  }

  var api = {
    searchHistory: searchHistory
  };

  // 画面（ブラウザ）では window に置き、app.js から使う
  if (root) { root.OLLHistorySearch = api; }
  // 試験（node）から require する口
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
})(typeof window !== "undefined" ? window : null);
