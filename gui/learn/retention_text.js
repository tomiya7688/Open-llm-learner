// チェックポイント保持の結果（checkpoint_retention.plan_retention の戻り値と任意の付加項目）を、学習画面に出す日本語の平文にする純粋な関数。通信・画面の書き換え・ファイルへの作用はない。
// ブラウザでは globalThis.retentionText、Node では module.exports から使える。
(function (root) {
  "use strict";

  // {"責務":{"isCount":"件数や上限として使える有限の整数かを判定する"},
  //  "処理":["数（有限・0 以上）でなければ false を返す","整数なら true を返す"],
  //  "引数":{"value":"判定する値（何でも可）"},
  //  "戻り値":"件数として使えれば true、そうでなければ false",
  //  "エラー":"例外は投げない",
  //  "副作用":"なし",
  //  "補足":"小数や負の値、文字列は false にして行を出さない"}
  function isCount(value) {
    return typeof value === "number" && isFinite(value) && value >= 0 && Math.floor(value) === value;
  }

  // {"責務":{"formatBytes":"バイト数を「N バイト」の表示文字列にする"},
  //  "処理":["数（有限・0 以上）でなければ null を返す","整数に丸めて「N バイト」の形にする"],
  //  "引数":{"bytes":"バイト数（無い時は null や undefined）"},
  //  "戻り値":"「N バイト」の文字列、または表示しない時は null",
  //  "エラー":"例外は投げない",
  //  "副作用":"なし",
  //  "補足":"小数は四捨五入して整数にする。0 は「0 バイト」として出す"}
  function formatBytes(bytes) {
    if (typeof bytes !== "number" || !isFinite(bytes) || bytes < 0) { return null; }
    return Math.round(bytes) + " バイト";
  }

  // {"責務":{"retentionSummaryText":"保持結果を「保存する数」「上限」「削除の予定」の日本語の行にして改行で連結する"},
  //  "処理":["result が null・配列・非オブジェクトなら空の結果として扱う","keep が配列なら「保存する数: N 件」の行を出す（無ければ行を出さない）","max_count が件数なら「上限: N 件」、max_bytes が数なら「上限: N バイト」の行を出す","delete が配列なら「削除の予定: M 件」の行を出し、delete_bytes があれば「（N バイト）」を付ける。無ければ行を出さない"],
  //  "引数":{"result":"{keep: [名前], delete: [名前], max_count: 件数（任意）, max_bytes: バイト数（任意）, delete_bytes: バイト数（任意）}"},
  //  "戻り値":"改行で区切った日本語の平文（出せる行が無ければ空文字）",
  //  "エラー":"例外は投げない（欠けたフィールドや壊れた値は行を出さない）",
  //  "副作用":"なし（ファイルにも画面にも触れない。削除は行わない）",
  //  "補足":"削除の予定は表示のみで、実際には消さないことを文面にしない。上限の行は max_count と max_bytes の両方を並べる"}
  function retentionSummaryText(result) {
    var plan = (result !== null && typeof result === "object" && !Array.isArray(result)) ? result : {};
    var lines = [];

    if (Array.isArray(plan.keep)) {
      lines.push("保存する数: " + plan.keep.length + " 件");
    }

    var limits = [];
    if (isCount(plan.max_count)) { limits.push(plan.max_count + " 件"); }
    var maxBytes = formatBytes(plan.max_bytes);
    if (maxBytes !== null) { limits.push(maxBytes); }
    if (limits.length > 0) {
      lines.push("上限: " + limits.join("、"));
    }

    if (Array.isArray(plan.delete)) {
      var size = formatBytes(plan.delete_bytes);
      var sizeText = size !== null ? "（" + size + "）" : "";
      lines.push("削除の予定: " + plan.delete.length + " 件" + sizeText);
    }

    return lines.join("\n");
  }

  var api = { retentionSummaryText: retentionSummaryText };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.retentionText = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
