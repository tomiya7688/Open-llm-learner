// チャット画面の応答の注記（W15）。応答の文から Markdown の警告（W09 の「[表示の注意]」行）を分け、
// 注記の位置（W10 の utility_annotation_position の items）と並べて、本文の下に出す行の列を作る。
// 本文は変えない（警告の行を外した残りを、そのまま返す）。通信や DOM に触れない純粋な関数だけを置く。
// 画面（app.js）と試験（tools/gui/test_response_notes.js）の両方から使う。
(function (root) {
  "use strict";

  // serve_openai.add_markdown_warning が付ける区切り（空行と見出し）。これより後ろを警告とみなす
  var WARNING_MARK = "\n\n[表示の注意] ";
  var WARNING_LABEL = "表示の注意: "; // 画面に出す警告の前置き
  var POSITION_LABEL = "注記の位置: "; // 画面に出す注記の前置き

  // {"責務":"値が 0 以上の整数かを確かめる","引数":{"x":"検査する値"},"戻り値":"真偽"}
  function isNonNegativeInteger(x) {
    return typeof x === "number" && isFinite(x) && Math.floor(x) === x && x >= 0;
  }

  // {"責務":"応答の文から末尾の Markdown 警告を分ける。本文は警告より前の文をそのまま返す","処理":["文字列でなければ、本文を空・警告を空にして返す","警告の区切りの最後の出現を探す","見つかれば、前を本文、後ろ（区切りを除く）を警告とする","見つからなければ、本文は元の文、警告は空文字列とする"],"引数":{"text":"応答の文"},"戻り値":"{body: 本文, warning: 警告の文（無ければ空文字列）}","副作用":"なし","エラー":"なし（型が違う時は空の本文を返す）"}
  function splitMarkdownWarning(text) {
    if (typeof text !== "string") {
      return { body: "", warning: "" };
    }
    // 本文の中に同じ区切りがあっても、付け足された最後の警告を採る
    var at = text.lastIndexOf(WARNING_MARK);
    if (at < 0) {
      return { body: text, warning: "" };
    }
    return { body: text.slice(0, at), warning: text.slice(at + WARNING_MARK.length) };
  }

  // {"責務":"注記の位置の一件（term・position）が正しいかを確かめ、正しければ表示用の文にする。正しくなければ null","処理":["辞書であることを確かめる","term は空でない文字列であることを確かめる","position は 0 以上の整数で、本文の字数以下であることを確かめる","表示の文を作る（語の後ろの位置を示す）"],"引数":{"item":"注記の位置の一件 {term, position}","bodyLength":"本文の字数（コードポイント数）"},"戻り値":"表示の文、または不正な時は null","副作用":"なし","エラー":"なし（不正な一件は null にして、呼び出し側で除く）"}
  function positionLine(item, bodyLength) {
    if (!item || typeof item !== "object" || Array.isArray(item)) { return null; }
    if (typeof item.term !== "string" || item.term.trim() === "") { return null; }
    if (!isNonNegativeInteger(item.position) || item.position > bodyLength) { return null; }
    return POSITION_LABEL + "「" + item.term + "」の後ろ（先頭から " + item.position + " 字）";
  }

  // {"責務":"本文の下に出す注記の行の列を作る。警告の行を先に、注記の位置の行を後に並べる","処理":["本文の字数をコードポイントで数える（W10 の position と同じ単位）","警告の文があれば、その行を先頭に置く","注記の位置は列の一件ずつ検査し、正しいものだけ行にする","不正な一件は除き、残りは与えられた順に並べる"],"引数":{"body":"本文（警告を除いた文）","warning":"警告の文（空文字列なら行を作らない）","positions":"W10 の items の列 [{term, position}]（無ければ空の列）"},"戻り値":"表示する行の文字列の列","副作用":"なし","エラー":"なし（型が違う時は、その部分の行を作らない）"}
  function noteLines(body, warning, positions) {
    var lines = [];
    if (typeof warning === "string" && warning !== "") {
      lines.push(WARNING_LABEL + warning);
    }
    if (!Array.isArray(positions)) { return lines; }
    var bodyLength = typeof body === "string" ? Array.from(body).length : 0;
    for (var i = 0; i < positions.length; i++) {
      var line = positionLine(positions[i], bodyLength);
      if (line !== null) { lines.push(line); }
    }
    return lines;
  }

  // {"責務":"応答の文と注記の位置から、画面に出す本文と注記の行をまとめて作る","処理":["splitMarkdownWarning で本文と警告を分ける","noteLines で注記の行を作る","本文は変えずに返す"],"引数":{"text":"応答の文（警告の行を含みうる）","positions":"W10 の items の列（無ければ空の列）"},"戻り値":"{body: 本文, lines: 注記の行の列}","副作用":"なし","エラー":"なし"}
  function buildResponseNotes(text, positions) {
    var parts = splitMarkdownWarning(text);
    return { body: parts.body, lines: noteLines(parts.body, parts.warning, positions) };
  }

  var api = {
    splitMarkdownWarning: splitMarkdownWarning,
    noteLines: noteLines,
    buildResponseNotes: buildResponseNotes
  };

  // 画面（ブラウザ）では window に置き、app.js から使う
  if (root) { root.OllResponseNotes = api; }
  // 試験（node）から require する口
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
})(typeof window !== "undefined" ? window : null);
