// チェックポイント保持の計画（keep・delete・kept_bytes）を、報告文（retention_report.py と同じ行の形）の日本語の平文にする純粋な関数。通信・画面の書き換え・ファイルへの作用はない。
// ブラウザでは globalThis.retentionView、Node では module.exports から使える。
(function (root) {
  "use strict";

  // {"責務":{"nameList":"名前の配列を「、」区切りの一行にする"},
  //  "処理":["配列でなければ空の配列として扱う","要素を文字列にして「、」で連結する"],
  //  "引数":{"names":"名前の配列（無い・壊れている時は空として扱う）"},
  //  "戻り値":"連結した文字列（空の配列は空文字）",
  //  "エラー":"例外は投げない",
  //  "副作用":"なし",
  //  "補足":"null や非配列は空として扱い、画面が壊れないようにする"}
  function nameList(names) {
    if (!Array.isArray(names)) { return ""; }
    return names.map(function (name) { return String(name); }).join("、");
  }

  // {"責務":{"bytesLine":"合計バイトを「残す合計: N バイト」の一行にする"},
  //  "処理":["数値（有限）でなければ null を返し、行を出さない","整数に丸めて「残す合計: N バイト」にする"],
  //  "引数":{"bytes":"残す合計のバイト数（無い時は null や undefined）"},
  //  "戻り値":"一行の文字列、または行を出さない時は null",
  //  "エラー":"例外は投げない",
  //  "副作用":"なし",
  //  "補足":"負の値や小数は整数に丸めて表示する。0 は 0 バイトとして出す"}
  function bytesLine(bytes) {
    if (typeof bytes !== "number" || !isFinite(bytes)) { return null; }
    return "残す合計: " + Math.round(bytes) + " バイト";
  }

  // {"責務":{"retentionText":"保持計画を、残す一覧・合計・削除候補の日本語の行にして改行で連結する"},
  //  "処理":["report が null またはオブジェクトでなければ空の計画として扱う","残す一覧を「残す: 」の行にする（空なら「なし」）","kept_bytes が有限の数なら「残す合計」の行を足す","削除候補が有れば「削除候補（実際には消しません）: 」、無ければ「削除候補: なし」の行にする"],
  //  "引数":{"report":"{keep: [名前], delete: [名前], kept_bytes: 数（任意）}"},
  //  "戻り値":"改行で区切った日本語の平文",
  //  "エラー":"例外は投げない（欠けたフィールドは空として扱う）",
  //  "副作用":"なし（ファイルにも画面にも触れない。削除は行わない）",
  //  "補足":"削除候補は表示のみで、実際には消さないことを行に明記する。文字列はエスケープしない"}
  function retentionText(report) {
    var plan = (report !== null && typeof report === "object" && !Array.isArray(report)) ? report : {};
    var keep = Array.isArray(plan.keep) ? plan.keep : [];
    var del = Array.isArray(plan.delete) ? plan.delete : [];

    var lines = [];
    lines.push("残す: " + (keep.length > 0 ? nameList(keep) : "なし"));
    var kept = bytesLine(plan.kept_bytes);
    if (kept !== null) { lines.push(kept); }
    if (del.length > 0) {
      lines.push("削除候補（実際には消しません）: " + nameList(del));
    } else {
      lines.push("削除候補: なし");
    }
    return lines.join("\n");
  }

  // {"責務":{"retentionLine":"学習の EVENT 行の列から checkpoint_retention の最後の出力を探し、保持の一行にする"},
  //  "処理":["events が配列でなければ空として扱う","name が checkpoint_retention で data.keep が有限の数の要素のうち最後のものを選ぶ","該当が無ければ空文字を返す","残す件数 keep と削除候補 delete（数でなければ 0）を「保持: 残す N 件・削除候補 M 件」の形にする","applied が true なら「（削除を適用）」、それ以外は「（削除はしない）」を付ける"],
  //  "引数":{"events":"{name, data} の配列（trainEvents）"},
  //  "戻り値":"一行の日本語の文字列、該当が無ければ空文字",
  //  "エラー":"例外は投げない（壊れた要素は無視する）",
  //  "副作用":"なし（画面にもファイルにも触れない）",
  //  "補足":"同じ実行で複数回出ても最後の値を使う。削除は行わず、表示だけを決める"}
  function retentionLine(events) {
    if (!Array.isArray(events)) { return ""; }
    var last = null;
    events.forEach(function (ev) {
      if (ev && ev.name === "checkpoint_retention" && ev.data && typeof ev.data.keep === "number" && isFinite(ev.data.keep)) { last = ev.data; }
    });
    if (last === null) { return ""; }
    var del = (typeof last.delete === "number" && isFinite(last.delete)) ? last.delete : 0;
    var mode = last.applied === true ? "削除を適用" : "削除はしない";
    return "保持: 残す " + last.keep + " 件・削除候補 " + del + " 件（" + mode + "）";
  }

  var api = { retentionText: retentionText, retentionLine: retentionLine };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.retentionView = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
