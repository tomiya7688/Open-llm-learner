// チャット画面の文脈の予算の表示（G11）。core/cmd/mods/train/chat_context_budget.py の trim_context と同じ規則で、
// 会話の発言が予算に収まる範囲を求める。トークン数は文字数から求める目安で、正確な数ではない（tokenizer は配信側にある）。
// 通信や DOM に触れない純粋な関数だけを持つ。画面（app.js）と試験（tools/gui/test_chat_image_budget.js）の両方から使う。
(function (root) {
  "use strict";

  var DEFAULT_BUDGET_TOKENS = 4096; // 画面の既定の予算（トークン・目安）。配信の CONTEXT_BUDGET_TOKENS とは別の表示用の値

  // {"責務":"発言の文字列の目安のトークン数を返す（文字数。1 文字を 1 トークンとみなす保守的な目安）","処理":["文字列でなければ 0 にする","コードポイントの数を数える（サロゲートペアを 1 文字として扱う）"],
  //  "引数":{"text":"発言の本文"},"戻り値":"目安のトークン数（0 以上の整数）","副作用":"なし"}
  function estimateTokens(text) {
    if (typeof text !== "string") { return 0; }
    return Array.from(text).length;
  }

  // {"責務":"文脈の予算の引数を確かめる（trim_context の検査と同じ規則）","処理":["messages が配列で、各要素が role と text を持つか確かめる","budgetTokens が 1 以上の整数か確かめる"],
  //  "引数":{"messages":"古い順の発言の配列","budgetTokens":"予算（トークン）"},"戻り値":"なし","副作用":"なし","エラー":"規則に外れた時は Error を投げる"}
  function validateInputs(messages, budgetTokens) {
    if (!Array.isArray(messages)) { throw new Error("messages は配列で指定してください"); }
    messages.forEach(function (m, i) {
      if (!m || typeof m !== "object" || typeof m.role !== "string" || typeof m.text !== "string") {
        throw new Error("messages[" + i + "] は role と text を持つ必要があります");
      }
    });
    if (typeof budgetTokens !== "number" || !Number.isInteger(budgetTokens) || budgetTokens < 1) {
      throw new Error("budgetTokens は 1 以上の整数で指定してください");
    }
  }

  // {"責務":"会話の発言を新しい順に読み、予算に収まる発言だけを残す（trim_context と同じ規則）","処理":["引数を確かめる","末尾（最新）から順に、合計が予算以下に収まる限り発言を選ぶ","最新の 1 件は予算を超えても必ず残す","残す番号を古い順に並べ直し、残りの予算を計算する"],
  //  "引数":{"messages":"古い順の発言の配列（role と text を持つ）","budgetTokens":"予算（1 以上の整数）"},
  //  "戻り値":"{kept: 残した番号の配列（昇順）, dropped: 落とした件数, totalTokens: 残した合計の目安, budgetTokens: 予算, remainTokens: 残り（0 以上）}",
  //  "副作用":"引数は書き換えない","エラー":"引数が規則に外れた時は Error を投げる"}
  function contextUsage(messages, budgetTokens) {
    validateInputs(messages, budgetTokens);
    var selected = [];
    var total = 0;
    for (var i = messages.length - 1; i >= 0; i--) {
      var tokens = estimateTokens(messages[i].text);
      var isLatest = i === messages.length - 1;
      // 収まらない発言が出た時点で止める。これより古い発言は全部落とす（会話を途中で飛ばさない）
      if (!isLatest && total + tokens > budgetTokens) { break; }
      selected.push(i);
      total += tokens;
    }
    var kept = selected.slice().sort(function (a, b) { return a - b; });
    return {
      kept: kept,
      dropped: messages.length - kept.length,
      totalTokens: total,
      budgetTokens: budgetTokens,
      remainTokens: Math.max(0, budgetTokens - total)
    };
  }

  // {"責務":"文脈の予算の結果を、画面に出す一行の文にする（目安である旨を含む）","処理":["発言が無ければ、予算だけの文にする","残り・使用の目安と、落ちた件数（あれば）を並べる"],
  //  "引数":{"usage":"contextUsage の戻り値"},"戻り値":"表示の文（文字列）","副作用":"なし"}
  function describeBudget(usage) {
    var head = "文脈の予算（目安・文字数で数えています）: ";
    if (!usage || usage.kept.length === 0) {
      return head + "会話はまだありません（予算 " + (usage ? usage.budgetTokens : DEFAULT_BUDGET_TOKENS) + " トークン）。";
    }
    var text = head + "使用 " + usage.totalTokens + " / " + usage.budgetTokens + " トークン、残り " + usage.remainTokens + " トークン。";
    if (usage.dropped > 0) { text += " 古い " + usage.dropped + " 件は予算の外です。"; }
    return text;
  }

  // {"責務":"配信から受け取った文脈の予算の値を、画面の上限に使う値にする（配信の値が正の整数ならそれ、無ければ画面の既定）","処理":["値が 1 以上の整数ならそのまま返す","null・未定義・整数でない・1 未満は既定の 4096 を返す"],
  //  "引数":{"value":"GET /v1/models の context_budget_tokens（無い時は undefined か null）"},"戻り値":"予算（トークン・1 以上の整数）","副作用":"なし"}
  function resolveBudget(value) {
    if (typeof value === "number" && Number.isInteger(value) && value >= 1) { return value; }
    return DEFAULT_BUDGET_TOKENS;
  }

  var api = {
    estimateTokens: estimateTokens,
    contextUsage: contextUsage,
    describeBudget: describeBudget,
    resolveBudget: resolveBudget,
    DEFAULT_BUDGET_TOKENS: DEFAULT_BUDGET_TOKENS
  };

  // 画面（ブラウザ）では window に置き、app.js から使う
  if (root) { root.OLLContextBudget = api; }
  // 試験（node）から require する口
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
})(typeof window !== "undefined" ? window : null);
