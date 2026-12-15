// 補助機能の結果の書き出し（U3307）の純粋関数。表（列名と行）を CSV と Markdown の表の文字列にする。
// core/cmd/mods/train/utility_export.py と同じ規則で作る（列名は空でない文字列、行は列名と同じ長さ、セルは文字列か整数か null）。
// 通信・DOM・ファイルには触れない。画面（utility_panel.js）と試験（tools/gui/test_utility_export.js）の両方から使う。
(function (root) {
  "use strict";

  // {"責務":"表の形（列名と行）を検査し、列名と行の配列に整える","処理":["列名が空でない文字列の一覧かを確かめる","各行が列名と同じ長さの配列かを確かめる","各セルを文字列にする（null は空文字、整数は十進の文字列）"],"引数":{"columns":"列名の配列（空でない文字列）","rows":"行の配列（各行は columns と同じ長さ）"},"戻り値":"{columns, rows} の組（rows は文字列の配列）","副作用":"なし","エラー":"形が合わない時は Error を投げる"}
  function checkTable(columns, rows) {
    // 列名は配列に限り、空の列名や空白だけの列名は拒否する
    if (!Array.isArray(columns)) { throw new Error("列名は配列で渡してください"); }
    if (columns.length === 0) { throw new Error("列名を一つ以上入れてください"); }
    columns.forEach(function (c) {
      if (typeof c !== "string" || c.trim() === "") { throw new Error("列名は空でない文字列で入れてください"); }
    });
    if (!Array.isArray(rows)) { throw new Error("行は配列で渡してください"); }
    var out = rows.map(function (row, i) {
      // 行は配列に限り、列名と同じ長さでなければならない
      if (!Array.isArray(row)) { throw new Error("行 " + (i + 1) + " は配列で渡してください"); }
      if (row.length !== columns.length) { throw new Error("行 " + (i + 1) + " の長さが列名の数と合いません"); }
      return row.map(function (v) { return cellText(v, i + 1); });
    });
    return { columns: columns.slice(), rows: out };
  }

  // {"責務":"1 個のセルの値を文字列にする（null は空文字、整数は十進の文字列。小数・真偽値・他の型は拒否する）","処理":["null なら空文字にする","整数なら文字列にする","文字列ならそのまま返す","それ以外は Error を投げる"],"引数":{"v":"セルの値","rowNo":"行の番号（1 から。エラーの文言に使う）"},"戻り値":"文字列","副作用":"なし","エラー":"小数・真偽値・その他の型は Error"}
  function cellText(v, rowNo) {
    if (v === null) { return ""; }
    if (typeof v === "string") { return v; }
    if (typeof v === "number" && Number.isInteger(v)) { return String(v); }
    throw new Error("行 " + rowNo + " のセルは文字列か整数で渡してください");
  }

  // {"責務":"CSV の 1 個の欄を引用符で囲むかを決め、必要なら囲む（csv モジュールと同じ規則）","処理":["カンマ・引用符・CR・LF を含むなら囲み、中の引用符を二重にする","行が 1 欄だけで空の欄なら \"\" にする"],"引数":{"s":"欄の文字列","onlyEmpty":"行が 1 欄で、その欄が空の時は真"},"戻り値":"CSV の欄の文字列","副作用":"なし","エラー":"なし"}
  function csvField(s, onlyEmpty) {
    if (onlyEmpty && s === "") { return '""'; }
    if (/[",\r\n]/.test(s)) { return '"' + s.replace(/"/g, '""') + '"'; }
    return s;
  }

  // {"責務":"表を CSV の文字列にする（引用符・改行を正しく扱う。改行は LF、末尾に改行あり）","処理":["checkTable で形を確かめる","列名を 1 行目に書く","各行を欄ごとに csvField で整えて並べる"],"引数":{"columns":"列名の配列（空でない文字列）","rows":"行の配列（各行は columns と同じ長さ）"},"戻り値":"CSV の文字列","副作用":"なし","エラー":"形が合わない時は Error を投げる"}
  function tableToCsv(columns, rows) {
    var t = checkTable(columns, rows);
    var lines = [t.columns].concat(t.rows).map(function (cells) {
      return cells.map(function (c) { return csvField(c, cells.length === 1); }).join(",");
    });
    return lines.join("\n") + "\n";
  }

  // {"責務":"セル 1 個を Markdown の表に入れられる文字にする（| は \\| にし、改行は空白にする）","処理":["\\r\\n・\\r・\\n を空白 1 個にする","| を \\| にする"],"引数":{"text":"セルの文字列"},"戻り値":"Markdown の表のセルの文字列","副作用":"なし","エラー":"なし"}
  function mdCell(text) {
    // 改行は先に空白にする（\r\n を二つの空白にしないため、\r\n を先に置き換える）
    var flat = text.replace(/\r\n/g, " ").replace(/\r/g, " ").replace(/\n/g, " ");
    return flat.replace(/\|/g, "\\|");
  }

  // {"責務":"表を Markdown の表の文字列にする（見出し行・区切り行（---）・本文の行を作る）","処理":["checkTable で形を確かめる","見出し行を作る","区切り行（---）を列の数だけ作る","各行をセルごとに mdCell で整えて並べる"],"引数":{"columns":"列名の配列（空でない文字列）","rows":"行の配列（各行は columns と同じ長さ）"},"戻り値":"Markdown の表の文字列（末尾に改行あり）","副作用":"なし","エラー":"形が合わない時は Error を投げる"}
  function tableToMarkdown(columns, rows) {
    var t = checkTable(columns, rows);
    var lines = ["| " + t.columns.map(mdCell).join(" | ") + " |"];
    lines.push("| " + t.columns.map(function () { return "---"; }).join(" | ") + " |");
    t.rows.forEach(function (cells) {
      lines.push("| " + cells.map(mdCell).join(" | ") + " |");
    });
    return lines.join("\n") + "\n";
  }

  var api = { tableToCsv: tableToCsv, tableToMarkdown: tableToMarkdown };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OllUtilityExport = api; }
})(typeof window !== "undefined" ? window : (typeof self !== "undefined" ? self : undefined));
