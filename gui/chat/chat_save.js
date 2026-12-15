// チャット画面の会話の保存（U3906）の純粋な部品。発言の列を、role と content だけの JSON の文字列にする。
// 通信・DOM・ファイルには触れない。画面（app.js）と試験（tools/gui/test_chat_save.js）の両方から使う。
(function (root) {
  "use strict";

  // {"責務":"発言の列を、役割（role）と本文（content）だけを持つ JSON の文字列にする（保存の形を一つに決める）","処理":["messages が列か確かめる（列でなければ拒否する）","各発言から role と content の二つだけを取り出す（他の項目は捨てる）","整形した JSON の文字列を返す（字下げは 2 個の空白）"],"引数":{"messages":"発言の列。各要素は {role, content} を持つ辞書"},"戻り値":"JSON の文字列","副作用":"なし","エラー":"messages が列でない時は Error を投げる"}
  function conversationToJson(messages) {
    if (!Array.isArray(messages)) {
      throw new Error("発言は列で渡してください");
    }
    var kept = messages.map(function (m) {
      var item = m && typeof m === "object" ? m : {};
      return { role: item.role, content: item.content };
    });
    return JSON.stringify(kept, null, 2);
  }

  var api = { conversationToJson: conversationToJson };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OLLChatSave = api; }
})(typeof window !== "undefined" ? window : (typeof self !== "undefined" ? self : undefined));
