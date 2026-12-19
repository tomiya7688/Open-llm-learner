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

  // {"責務":"発言の列を、「利用者:」「モデル:」の見出し付きのテキストにする（書き出し用。画像の中身は書かない）","処理":["messages が列か確かめる（列でなければ拒否する）","role が user の発言は「利用者:」、bot の発言は「モデル:」の見出しにする（他の role は捨てる）","kind が image の利用者の発言は本文を「[画像]」にする","発言ごとに見出し・本文・空行の順に並べ、改行で連ねる"],"引数":{"messages":"発言の列。各要素は {role, content, kind} を持つ辞書"},"戻り値":"テキストの文字列","副作用":"なし","エラー":"messages が列でない時は Error を投げる"}
  function conversationToText(messages) {
    if (!Array.isArray(messages)) {
      throw new Error("発言は列で渡してください");
    }
    var blocks = [];
    messages.forEach(function (m) {
      var item = m && typeof m === "object" ? m : {};
      var label = item.role === "user" ? "利用者:" : (item.role === "bot" ? "モデル:" : null);
      if (!label) { return; }
      var body = item.kind === "image" && item.role === "user" ? "[画像]" : String(item.content == null ? "" : item.content);
      blocks.push(label + "\n" + body + "\n");
    });
    return blocks.join("\n");
  }

  // 会話ごとの指示と生成設定（W48）の保存先。発言の保存キー oll.chat.history.v1 とは別のキーに置く（発言の形を変えないため）
  var SETTINGS_KEY = "oll.chat.settings.v1";
  var SYSTEM_MAX = 2000; // 指示（システムプロンプト）の上限（文字）
  var TEMP_MIN = 0; // 温度の下限
  var TEMP_MAX = 2; // 温度の上限
  var TOKENS_MIN = 1; // 最大トークンの下限
  var TOKENS_MAX = 512; // 最大トークンの上限（配信の package_run と同じ）

  // {"責務":"欄の値や保存の値を有限の数に直す（文字列の数も読む）","処理":["数の値は有限かを確かめる","文字列は空でなければ数として読む","それ以外は null"],"引数":{"v":"任意の値"},"戻り値":"数、または読めない時は null","副作用":"なし"}
  function toNumber(v) {
    var n = null;
    if (typeof v === "number") { n = v; }
    else if (typeof v === "string" && v.trim() !== "") { n = Number(v); }
    return typeof n === "number" && isFinite(n) ? n : null;
  }

  // {"責務":"会話の指示と生成設定の値を、決まった形（system_prompt・temperature・max_new_tokens）に直す（範囲外・型違いは捨てる）","処理":["system_prompt は文字列なら前後の空白を除いて 2000 文字までにする（それ以外は空文字）","temperature は 0 以上 2 以下の数の時だけ残す（それ以外は null）","max_new_tokens は 1 以上 512 以下の整数の時だけ残す（それ以外は null）"],"引数":{"raw":"欄の値や保存の値の辞書（無い・壊れた値は既定の空として扱う）"},"戻り値":"{system_prompt, temperature, max_new_tokens} の辞書","副作用":"なし"}
  function normalizeSettings(raw) {
    var src = raw && typeof raw === "object" ? raw : {};
    var sys = typeof src.system_prompt === "string" ? src.system_prompt.trim().slice(0, SYSTEM_MAX) : "";
    var t = toNumber(src.temperature);
    var n = toNumber(src.max_new_tokens);
    return {
      system_prompt: sys,
      temperature: t !== null && t >= TEMP_MIN && t <= TEMP_MAX ? t : null,
      max_new_tokens: n !== null && n % 1 === 0 && n >= TOKENS_MIN && n <= TOKENS_MAX ? n : null
    };
  }

  // {"責務":"会話の指示と生成設定を、次の応答の要求に足す項目だけの辞書にする（空や範囲外の項目は足さない）","処理":["normalizeSettings で値を直す","system_prompt は空でなければ入れる","temperature と max_new_tokens は null でなければ入れる（0 は有効な値）"],"引数":{"settings":"欄の値や保存の値の辞書"},"戻り値":"要求に足す項目の辞書（無ければ空の辞書）","副作用":"なし"}
  function settingsToRequest(settings) {
    var s = normalizeSettings(settings);
    var out = {};
    if (s.system_prompt !== "") { out.system_prompt = s.system_prompt; }
    if (s.temperature !== null) { out.temperature = s.temperature; }
    if (s.max_new_tokens !== null) { out.max_new_tokens = s.max_new_tokens; }
    return out;
  }

  // {"責務":"保存用の JSON の文字列を、直した会話の指示と生成設定にする（壊れていれば既定の空）","処理":["JSON として読む（失敗したら既定の空を返す）","normalizeSettings で値を直す"],"引数":{"text":"localStorage から読んだ文字列（null や空も可）"},"戻り値":"{system_prompt, temperature, max_new_tokens} の辞書","副作用":"なし"}
  function settingsFromJson(text) {
    try {
      return normalizeSettings(JSON.parse(text || "null"));
    } catch (e) {
      return normalizeSettings(null);
    }
  }

  // {"責務":"段階応答の選択（stream）を真偽値に直す（ON は true の時だけ。既定は OFF）","処理":["値が true（真偽値）の時だけ true を返す","それ以外（文字列・数・無し）は false を返す"],"引数":{"v":"任意の値"},"戻り値":"真偽値","副作用":"なし"}
  function normalizeStream(v) {
    // 「途中まで表示」は既定で OFF。文字列などの値は ON とみなさない
    return v === true;
  }

  // {"責務":"会話の指示・生成設定と段階応答の選択を、保存用の JSON の文字列にする（段階応答は ON の時だけ項目を足す。OFF の保存の形は従来どおり）","処理":["normalizeSettings で指示・温度・最大トークンを直す","指示・温度・最大トークンの三つの辞書を作る","stream が ON（true）の時だけ stream: true を足す","JSON の文字列にする"],"引数":{"settings":"会話の指示と生成設定の辞書","stream":"段階応答の選択（真偽値として読む）"},"戻り値":"JSON の文字列","副作用":"なし"}
  function settingsToJson(settings, stream) {
    var s = normalizeSettings(settings);
    var out = { system_prompt: s.system_prompt, temperature: s.temperature, max_new_tokens: s.max_new_tokens };
    if (normalizeStream(stream)) { out.stream = true; }
    return JSON.stringify(out);
  }

  // {"責務":"保存用の JSON の文字列から段階応答の選択を読む（壊れていれば OFF）","処理":["JSON として読む（失敗したら false を返す）","オブジェクトなら stream の項目を normalizeStream で真偽値にする","それ以外は false を返す"],"引数":{"text":"localStorage から読んだ文字列（null や空も可）"},"戻り値":"真偽値","副作用":"なし"}
  function streamFromJson(text) {
    try {
      var o = JSON.parse(text || "null");
      return normalizeStream(o && typeof o === "object" ? o.stream : null);
    } catch (e) {
      return false;
    }
  }

  var api = {
    conversationToJson: conversationToJson, conversationToText: conversationToText,
    normalizeSettings: normalizeSettings, settingsToRequest: settingsToRequest, settingsFromJson: settingsFromJson,
    normalizeStream: normalizeStream, settingsToJson: settingsToJson, streamFromJson: streamFromJson,
    SETTINGS_KEY: SETTINGS_KEY
  };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OLLChatSave = api; }
})(typeof window !== "undefined" ? window : (typeof self !== "undefined" ? self : undefined));
