// GPU の退避記録（utility_vram_record_op の結果）を、資源の欄に出す日本語の行に変える（N313）。
// 純粋な関数だけを持ち、通信・画面の書き換えはしない。結果の形は core/cmd/mods/train/wire_vram_record_check.py の run と同じ。
(function (root) {
  "use strict";

  // {"責務":{"isObject":"値が null でない dict（オブジェクト）かを判定する"},
  //  "処理":["typeof が object で null でなく、配列でもなければ true"],
  //  "引数":{"v":"判定する値"},"戻り値":"オブジェクトなら true","エラー":"なし（判定のみ）"}
  function isObject(v) {
    return typeof v === "object" && v !== null && !Array.isArray(v);
  }

  // {"責務":{"evictText":"退避候補の名前の列を、読みやすい一行の文字にする"},
  //  "処理":["配列でなければ「なし」にする","要素を「、」でつなぐ"],
  //  "引数":{"evict":"退避候補の名前の配列"},"戻り値":"例: a、b。無ければ「なし」","エラー":"例外は投げない"}
  function evictText(evict) {
    if (!Array.isArray(evict) || evict.length === 0) { return "なし"; }
    return evict.map(function (name) { return String(name); }).join("、");
  }

  // {"責務":{"summaryLines":"summarize の結果を、件数と末尾の記録の行にする"},
  //  "処理":["件数・足りなかった件数を一行にする","末尾の記録があれば、その要求者・要求量・退避候補・解放量を一行にする","末尾が無ければ記録が無い旨を一行にする"],
  //  "引数":{"result":"summarize の結果（action・count・shortage_count・last を持つ dict）"},
  //  "戻り値":"表示する行の配列","エラー":"例外は投げない（欠けた値は 0 や「なし」として扱う）"}
  function summaryLines(result) {
    var count = typeof result.count === "number" ? result.count : 0;
    var shortage = typeof result.shortage_count === "number" ? result.shortage_count : 0;
    var lines = ["退避の記録: " + count + " 件（足りなかった " + shortage + " 件）"];
    var last = result.last;
    if (!isObject(last)) {
      lines.push("直近の記録: なし");
      return lines;
    }
    lines.push("直近の記録: " + recordLine(last));
    return lines;
  }

  // {"責務":{"recordLine":"一件の記録を、要求者・要求量・退避候補・解放量の一行にする"},
  //  "処理":["要求者と要求量を並べる","退避候補と解放量を並べる","足りたかどうかを「足りた」「足りない」で添える"],
  //  "引数":{"record":"記録の dict（requester・need_mb・evict・freed_mb・enough を持つ）"},
  //  "戻り値":"一行の文字列","エラー":"例外は投げない"}
  function recordLine(record) {
    var verdict = record.enough === true ? "足りた" : "足りない";
    return (record.requester || "不明") + "・必要 " + (record.need_mb || 0) + " MB・退避 " +
      evictText(record.evict) + "・解放 " + (record.freed_mb || 0) + " MB（" + verdict + "）";
  }

  // {"責務":{"planLines":"plan の結果（記録一件）を、結果と注記の行にする"},
  //  "処理":["記録の一行を作る","記録の注記（note）があれば、その行を添える"],
  //  "引数":{"result":"plan の結果（record を持つ dict）"},
  //  "戻り値":"表示する行の配列","エラー":"例外は投げない（record が無ければ記録なしの一行）"}
  function planLines(result) {
    if (!isObject(result.record)) { return ["退避の計画: 記録がありません"]; }
    var lines = ["退避の計画: " + recordLine(result.record)];
    if (typeof result.record.note === "string" && result.record.note !== "") {
      lines.push("注記: " + result.record.note);
    }
    return lines;
  }

  // {"責務":{"vramRecordText":"GPU の退避記録の op の結果を、資源の欄に出す日本語の行の配列にする"},
  //  "処理":["結果が dict でなければ「結果がありません」の一行","action が summarize なら summaryLines、plan なら planLines","知らない action は「未対応の操作」の一行"],
  //  "引数":{"result":"utility_vram_record_op の結果（action を持つ dict）"},
  //  "戻り値":"表示する行の配列","エラー":"例外は投げない（不正な入力は一行の案内にする）"}
  function vramRecordText(result) {
    if (!isObject(result)) { return ["GPU の退避の記録: 結果がありません"]; }
    if (result.action === "summarize") { return summaryLines(result); }
    if (result.action === "plan") { return planLines(result); }
    return ["GPU の退避の記録: 未対応の操作です"];
  }

  var api = {
    vramRecordText: vramRecordText,
    evictText: evictText,
  };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.VramText = api;
})(typeof window !== "undefined" ? window : globalThis);
