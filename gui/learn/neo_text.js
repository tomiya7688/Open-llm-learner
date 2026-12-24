// Neo の学習操作 neo_call の結果（core/cmd/mods/train/neo_call_op.py の neo_call の戻り値）を、学習画面に出す日本語の平文にする純粋な関数。通信・画面の書き換え・ファイルへの作用はない。
// ブラウザでは globalThis.neoText、Node では module.exports から使える。
(function (root) {
  "use strict";

  // 結果の表示に使う固定の文言。
  var NONE_TEXT = "結果はありません";
  var LABEL_OK = "成功";
  var LABEL_NG = "失敗";
  var DETAIL_NONE = "なし";

  // {"責務":{"toDisplay":"結果の値や説明を、画面に出せる文字列にする"},
  //  "処理":["文字列ならそのまま返す","null・undefined なら「なし」を返す","それ以外は JSON 文字列にする（変換できなければ String で文字列にする）"],
  //  "引数":{"value":"表示する値（何でも可）"},
  //  "戻り値":"表示用の文字列",
  //  "エラー":"例外は投げない（JSON にできない値は String で表す）",
  //  "副作用":"なし",
  //  "補足":"neo_call の value は関数の戻り値で、文字列とは限らないため JSON にして出す"}
  function toDisplay(value) {
    if (value === null || value === undefined) { return DETAIL_NONE; }
    if (typeof value === "string") { return value; }
    try {
      var text = JSON.stringify(value);
      return text === undefined ? String(value) : text;
    } catch (err) {
      return String(value);
    }
  }

  // {"責務":{"hasResultKeys":"neo_call の結果として扱えるキーを持つかを判定する"},
  //  "処理":["ok・value・error・message のどれかを持てば true を返す","どれも無ければ false を返す"],
  //  "引数":{"result":"判定する辞書（オブジェクト）"},
  //  "戻り値":"結果として表示できるキーを持てば true、空の辞書なら false",
  //  "エラー":"例外は投げない",
  //  "副作用":"なし",
  //  "補足":"空の辞書 {} は結果なしとして扱うために使う"}
  function hasResultKeys(result) {
    return ["ok", "value", "error", "message"].some(function (key) {
      return Object.prototype.hasOwnProperty.call(result, key);
    });
  }

  // {"責務":{"neoCallText":"neo_call の結果を「種類」「結果の要点」の日本語の行にして改行で連結する"},
  //  "処理":["result が null・undefined、または表示できるキーを持たない空の辞書なら「結果はありません」を返す","result が配列や数などのオブジェクト以外なら Error を投げる","ok が真なら「種類: 成功」と value を、偽なら「種類: 失敗（error）」と message を要点にする"],
  //  "引数":{"result":"neo_call の戻り値の辞書。キー ok（真偽）、value（成功時の戻り値）、error（失敗の種類）、message（失敗の説明）を使う"},
  //  "戻り値":"改行で区切った日本語の平文",
  //  "エラー":"result が非オブジェクト（配列を含む）の時は「neo_call の結果はオブジェクトで指定してください」という Error を投げる",
  //  "副作用":"なし（ファイルにも画面にも触れない）",
  //  "補足":"neo_call の戻り値の実キーは ok・value・error・message（neo_call_op.py の _error と成功時の形）。value が無い時は「なし」と出す。配列は非オブジェクトとして扱う"}
  function neoCallText(result) {
    if (result === null || result === undefined) { return NONE_TEXT; }
    if (typeof result !== "object" || Array.isArray(result)) {
      throw new Error("neo_call の結果はオブジェクトで指定してください");
    }
    if (!hasResultKeys(result)) { return NONE_TEXT; }

    var lines = [];
    if (result.ok) {
      lines.push("種類: " + LABEL_OK);
      lines.push("結果の要点: " + toDisplay(result.value));
    } else {
      var kind = (result.error === undefined || result.error === null) ? DETAIL_NONE : String(result.error);
      lines.push("種類: " + LABEL_NG + "（" + kind + "）");
      lines.push("結果の要点: " + toDisplay(result.message));
    }
    return lines.join("\n");
  }

  var api = { neoCallText: neoCallText };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.neoText = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
