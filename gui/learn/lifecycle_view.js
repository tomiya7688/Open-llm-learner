// 成果物の段階の操作（utility_artifact_lifecycle_op）の結果を、日本語の平文の行にする純粋な関数。通信・画面の書き換え・ファイルへの作用はない。
// ブラウザでは globalThis.lifecycleView、Node では module.exports から使える。
(function (root) {
  "use strict";

  // 削除候補の一覧で画面に出す最大の行数（これを超えた分は「ほか N 件」にまとめる）
  var MAX_LINES = 20;

  // {"責務":{"unwrapResult":"操作の戻り値 {result: 値} から中の値を取り出す"},
  //  "処理":["値が null またはオブジェクトでなければ null を返す","result というキーのオブジェクトがあれば、その中身を返す","無ければ値そのものを返す"],
  //  "引数":{"result":"操作の戻り値（{result: 値} または値そのもの）"},
  //  "戻り値":"中身のオブジェクト、または取り出せない時は null",
  //  "副作用":"なし",
  //  "エラー":"例外は投げない",
  //  "補足":"utility の戻り値は {result: ...} に包まれるため、包まれていない形も受け付ける"}
  function unwrapResult(result) {
    if (result === null || typeof result !== "object" || Array.isArray(result)) { return null; }
    if (result.result !== null && typeof result.result === "object" && !Array.isArray(result.result)) {
      return result.result;
    }
    return result;
  }

  // {"責務":{"stringItems":"一覧の各項目を文字列にして、文字列でない項目は除く"},
  //  "処理":["一覧でなければ空の一覧として扱う","文字列の項目だけを残す"],
  //  "引数":{"list":"任意の値（一覧が期待される）"},
  //  "戻り値":"文字列の一覧（無ければ空の配列）",
  //  "副作用":"なし",
  //  "エラー":"例外は投げない",
  //  "補足":"壊れた結果でも画面が落ちないよう、欠けた項目は無視する"}
  function stringItems(list) {
    if (!Array.isArray(list)) { return []; }
    return list.filter(function (x) { return typeof x === "string"; });
  }

  // {"責務":{"fileLines":"削除候補の一覧を、最大 20 行の本文と「ほか N 件」の行にする"},
  //  "処理":["一覧を文字列の項目だけにする","先頭から最大 20 件を一行ずつにする","21 件以上なら残りの件数を「ほか N 件」の行にする"],
  //  "引数":{"files":"削除候補のパス（文字列の一覧）"},
  //  "戻り値":"行の配列（候補が無ければ空の配列）",
  //  "副作用":"なし",
  //  "エラー":"例外は投げない",
  //  "補足":"表示だけを決め、ファイルには触れない"}
  function fileLines(files) {
    var items = stringItems(files);
    var lines = items.slice(0, MAX_LINES);
    if (items.length > MAX_LINES) { lines.push("ほか " + (items.length - MAX_LINES) + " 件"); }
    return lines;
  }

  // {"責務":{"promoteLines":"昇格の結果を、新しい正本の名前（昇格したファイル）の行にする"},
  //  "処理":["promoted の一覧を文字列の項目だけにする","ファイル名を「、」で連結して「新しい正本:」の行にする（空なら「なし」）","退避した一覧（backed_up）が空でなければ「退避先に元の正本を N 件残しました」の行を足す"],
  //  "引数":{"r":"unwrapResult で取り出した昇格の結果（promoted・backed_up を持つ）"},
  //  "戻り値":"行の配列",
  //  "副作用":"なし",
  //  "エラー":"例外は投げない",
  //  "補足":"promoted は相対パスの一覧なので、名前は一覧の内容をそのまま示す。空なら「なし」"}
  function promoteLines(r) {
    var names = stringItems(r.promoted);
    var lines = ["新しい正本: " + (names.length > 0 ? names.join("、") : "なし")];
    var backed = stringItems(r.backed_up);
    if (backed.length > 0) { lines.push("退避先に元の正本を " + backed.length + " 件残しました"); }
    return lines;
  }

  // {"責務":{"rollbackLines":"巻き戻しの結果を、戻した後の正本の名前（戻したファイル）の行にする"},
  //  "処理":["restored の一覧を文字列の項目だけにする","ファイル名を「、」で連結して「新しい正本:」の行にする","空なら「戻したファイルはありません」の行にする"],
  //  "引数":{"r":"unwrapResult で取り出した巻き戻しの結果（restored を持つ）"},
  //  "戻り値":"行の配列",
  //  "副作用":"なし",
  //  "エラー":"例外は投げない",
  //  "補足":"退避先は変えないため、その旨は表示しない（設計書 9 の規則）"}
  function rollbackLines(r) {
    var names = stringItems(r.restored);
    if (names.length === 0) { return ["戻したファイルはありません"]; }
    return ["新しい正本: " + names.join("、")];
  }

  // {"責務":{"gcPlanLines":"整理の計画を、削除候補の件数と一覧（最大 20 行）の行にする"},
  //  "処理":["delete の一覧を文字列の項目だけにする","0 件なら「削除候補: なし」の一行にする","1 件以上なら件数の行（実際には消しません）を出し、fileLines で一覧を足す"],
  //  "引数":{"r":"unwrapResult で取り出した計画（delete・keep・protected を持つ）"},
  //  "戻り値":"行の配列",
  //  "副作用":"なし",
  //  "エラー":"例外は投げない",
  //  "補足":"計画は読むだけで、削除は gc_apply が行うことを件数の行に明記する"}
  function gcPlanLines(r) {
    var files = stringItems(r.delete);
    if (files.length === 0) { return ["削除候補: なし"]; }
    return ["削除候補: " + files.length + " 件（実際には消しません）"].concat(fileLines(files));
  }

  // {"責務":{"gcApplyLines":"整理の実行の結果を、消した件数の行にする"},
  //  "処理":["deleted の一覧の件数を数える","「削除: N 件」の一行にする"],
  //  "引数":{"r":"unwrapResult で取り出した実行の結果（deleted を持つ）"},
  //  "戻り値":"行の配列",
  //  "副作用":"なし（実際の削除は行わない。表示だけ）",
  //  "エラー":"例外は投げない",
  //  "補足":"deleted が一覧でなければ 0 件として扱う"}
  function gcApplyLines(r) {
    return ["削除: " + stringItems(r.deleted).length + " 件"];
  }

  // {"責務":{"lifecycleText":"成果物の段階の操作の結果を、日本語の行を改行で連結した平文にする"},
  //  "処理":["unwrapResult で中身を取り出し、取れなければ「結果がありません」を返す","restored があれば巻き戻し、promoted があれば昇格の行にする","delete と keep のどちらかがあれば整理の計画、deleted があれば整理の実行の行にする","どれにも当てはまらなければ「結果を読めませんでした」を返す"],
  //  "引数":{"result":"utility_artifact_lifecycle_op の戻り値（{result: {...}}、または中身だけ）"},
  //  "戻り値":"改行で区切った日本語の平文",
  //  "副作用":"なし（ファイルにも画面にも触れない）",
  //  "エラー":"例外は投げない（空の入力や形の違う結果は、説明の文を返す）",
  //  "補足":"結果の形（promoted・restored・delete・deleted）で操作を判定する。promote と rollback は同じ「新しい正本」の行の形にする"}
  function lifecycleText(result) {
    var r = unwrapResult(result);
    if (r === null) { return "結果がありません"; }
    var lines = null;
    if (Object.prototype.hasOwnProperty.call(r, "restored")) {
      lines = rollbackLines(r);
    } else if (Object.prototype.hasOwnProperty.call(r, "promoted")) {
      lines = promoteLines(r);
    } else if (Object.prototype.hasOwnProperty.call(r, "delete") || Object.prototype.hasOwnProperty.call(r, "keep")) {
      lines = gcPlanLines(r);
    } else if (Object.prototype.hasOwnProperty.call(r, "deleted")) {
      lines = gcApplyLines(r);
    }
    if (lines === null) { return "結果を読めませんでした"; }
    return lines.join("\n");
  }

  var api = { lifecycleText: lifecycleText };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.lifecycleView = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
