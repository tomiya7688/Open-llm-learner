// 最小限の Markdown 変換。外部のライブラリを使わず、入力はすべて先にエスケープしてから許可したタグだけを足す。
// 対応: 見出し（#〜###）・箇条書き・番号つき・コードブロック（```）・インラインコード・太字・斜体・段落。リンクと画像は解釈しない。
(function (root) {
  "use strict";

  // {"責務":"HTML の特殊文字をエスケープする","引数":{"s":"文字列"},"戻り値":"エスケープ済みの文字列"}
  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  // {"責務":"強調（太字・斜体）を、エスケープ済みの文字列に適用する","引数":{"s":"エスケープ済みの文字列"},"戻り値":"タグ付きの文字列"}
  function emphasis(s) {
    return s.replace(/\*\*([^*\n]+)\*\*/g, "<strong>$1</strong>").replace(/(^|[^*])\*([^*\n]+)\*/g, "$1<em>$2</em>");
  }

  // {"責務":"一行内の書式（インラインコード・強調）を HTML にする","処理":["バッククォートで区切り、コードは中身だけをエスケープする","それ以外はエスケープしてから強調を適用する"],"引数":{"s":"生の文字列"},"戻り値":"HTML の文字列"}
  function inline(s) {
    return s.split(/(`[^`\n]+`)/).map(function (part) {
      if (/^`[^`\n]+`$/.test(part)) { return "<code>" + escapeHtml(part.slice(1, -1)) + "</code>"; }
      return emphasis(escapeHtml(part));
    }).join("");
  }

  // {"責務":"Markdown を安全な HTML の文字列にする","処理":["行ごとに読み、コードブロック・見出し・リスト・段落に分ける","本文はすべてエスケープしてから許可したタグだけを足す"],
  //  "引数":{"src":"Markdown の文字列"},"戻り値":"HTML の文字列","補足":"言語名は英数字と + - _ だけを class に使う。閉じていないコードブロックは最後までをコードにする"}
  function render(src) {
    var lines = String(src).replace(/\r\n?/g, "\n").split("\n");
    var out = [];
    var para = [];
    var list = null; // {tag, items}
    var i = 0;

    function flushPara() {
      if (para.length) { out.push("<p>" + para.map(inline).join("<br>") + "</p>"); para = []; }
    }
    function flushList() {
      if (list) {
        out.push("<" + list.tag + ">" + list.items.map(function (t) { return "<li>" + inline(t) + "</li>"; }).join("") + "</" + list.tag + ">");
        list = null;
      }
    }
    while (i < lines.length) {
      var line = lines[i];
      var fence = /^```([A-Za-z0-9_+-]*)\s*$/.exec(line);
      if (fence) {
        flushPara(); flushList();
        var code = [];
        i++;
        while (i < lines.length && !/^```\s*$/.test(lines[i])) { code.push(lines[i]); i++; }
        i++; // 閉じの ``` を読み飛ばす（無ければ終端）
        var cls = fence[1] ? ' class="language-' + fence[1] + '"' : "";
        out.push("<pre><code" + cls + ">" + escapeHtml(code.join("\n")) + "</code></pre>");
        continue;
      }
      var head = /^(#{1,3})\s+(.*)$/.exec(line);
      var ul = /^\s*[-*]\s+(.*)$/.exec(line);
      var ol = /^\s*\d+[.)]\s+(.*)$/.exec(line);
      if (head) {
        flushPara(); flushList();
        var level = head[1].length + 2; // h3〜h5（ページの h1 より下に置く）
        out.push("<h" + level + ">" + inline(head[2]) + "</h" + level + ">");
      } else if (ul || ol) {
        flushPara();
        var tag = ul ? "ul" : "ol";
        if (list && list.tag !== tag) { flushList(); }
        if (!list) { list = { tag: tag, items: [] }; }
        list.items.push((ul || ol)[1]);
      } else if (line.trim() === "") {
        flushPara(); flushList();
      } else {
        flushList();
        para.push(line);
      }
      i++;
    }
    flushPara(); flushList();
    return out.join("");
  }

  var api = { render: render, escapeHtml: escapeHtml };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.OllMarkdown = api;
})(typeof window !== "undefined" ? window : globalThis);
