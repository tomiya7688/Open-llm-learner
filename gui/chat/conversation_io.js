// チャット会話のテキスト書き出し・読み込み（Z214）の純粋な部品。
// 発言の列を version 1 の JSON 文字列にし、JSON 文字列を検査して発言の列に戻す。画像のバイトは含めない（参照だけを持つ）。
// 通信・DOM・ファイルには触れない。画面と試験（tools/gui/test_conversation_io.js）の両方から使う。
(function (root) {
  "use strict";

  var VERSION = 1; // 書き出し形式の版
  var ROLES = ["user", "assistant", "system"]; // 許される役割

  // {"責務":"発言の列を version 1 の JSON 文字列にする（画像は参照だけを残し、バイトは書かない）","処理":["messages が列か確かめる（列でなければ拒否する）","各発言から role・text・image_ref の三つだけを取り出す","text が無い時は空文字、image_ref が文字列でない時は null にする","{version, messages} を字下げ 2 個の JSON 文字列にして返す"],"引数":{"messages":"発言の列。各要素は {role, text, image_ref} を持つ辞書（image_ref は省略可）"},"戻り値":"JSON の文字列","副作用":"なし","エラー":"messages が列でない時は Error を投げる（日本語）"}
  function exportConversation(messages) {
    if (!Array.isArray(messages)) {
      throw new Error("会話は発言の列で渡してください");
    }
    var out = messages.map(function (m) {
      var item = m && typeof m === "object" ? m : {};
      var text = typeof item.text === "string" ? item.text : (item.text == null ? "" : String(item.text));
      var ref = typeof item.image_ref === "string" ? item.image_ref : null;
      return { role: item.role, text: text, image_ref: ref };
    });
    return JSON.stringify({ version: VERSION, messages: out }, null, 2);
  }

  // {"責務":"exportConversation が作った JSON 文字列を検査し、発言の列に戻す（不正な入力は読み込まない）","処理":["JSON として読めるか確かめる（読めなければ拒否する）","トップレベルが辞書で version が 1 か確かめる","messages が列で、各発言の role が user・assistant・system のどれか、text が文字列か確かめる","image_ref は無い時 null にし、文字列以外は拒否する","{version, messages} を返す"],"引数":{"text":"書き出した JSON の文字列"},"戻り値":"{version: 1, messages: [{role, text, image_ref}]} の辞書","副作用":"なし","エラー":"JSON として読めない・版が違う・形が違う時は Error を投げる（メッセージは日本語）"}
  function importConversation(text) {
    if (typeof text !== "string") {
      throw new Error("読み込む内容は文字列で渡してください");
    }
    var data;
    try {
      data = JSON.parse(text);
    } catch (e) {
      throw new Error("JSON として読めません");
    }
    if (!data || typeof data !== "object" || Array.isArray(data)) {
      throw new Error("会話の形式が正しくありません");
    }
    if (data.version !== VERSION) {
      throw new Error("未対応の版です（version は 1 のみ対応）");
    }
    if (!Array.isArray(data.messages)) {
      throw new Error("messages は列で書いてください");
    }
    var messages = data.messages.map(function (m, i) {
      if (!m || typeof m !== "object" || Array.isArray(m)) {
        throw new Error((i + 1) + " 件目の発言の形式が正しくありません");
      }
      if (ROLES.indexOf(m.role) < 0) {
        throw new Error((i + 1) + " 件目の role が不正です（user・assistant・system のいずれか）");
      }
      if (typeof m.text !== "string") {
        throw new Error((i + 1) + " 件目の text は文字列で書いてください");
      }
      if (m.image_ref !== undefined && m.image_ref !== null && typeof m.image_ref !== "string") {
        throw new Error((i + 1) + " 件目の image_ref は文字列か null にしてください");
      }
      return { role: m.role, text: m.text, image_ref: typeof m.image_ref === "string" ? m.image_ref : null };
    });
    return { version: VERSION, messages: messages };
  }

  var api = { exportConversation: exportConversation, importConversation: importConversation };
  if (typeof module === "object" && module && module.exports) {
    module.exports = api;
  } else {
    root.ConversationIO = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
