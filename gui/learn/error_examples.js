// 誤りの例の抽出（純粋な部品）。評価の結果から、指定の (正解, 予測) の組に合う記録を先頭から最大 limit 件だけ返す。
// 通信・DOM・ファイルには触れない。画面（将来の呼び出し側）と試験（tools/gui/test_error_examples.js）の両方から使う。
// 記録は {"input","pred","gold"} の形、組は [gold, pred] の二つ組である。
(function (root) {
  "use strict";

  // {"責務":"引数の型を検査し、誤りになる形の入力を拒否する","処理":["records が配列でなければ例外を投げる","records の各要素が null でない辞書（配列以外）でなければ例外を投げる","pairs が配列でなければ例外を投げる","pairs の各要素が長さ 2 の配列でなければ例外を投げる","limit が undefined でなければ、0 以上の整数であることを確かめる"],"引数":{"records":"評価の記録の配列","pairs":"照合する [gold, pred] の二つ組の配列","limit":"返す件数の上限（省略時は 5）"},"戻り値":"なし（問題が無ければ何も返さない）","副作用":"なし","エラー":"型や値が不正な時は日本語のメッセージで Error を投げる"}
  function assertArgs(records, pairs, limit) {
    if (!Array.isArray(records)) {
      throw new Error("records は配列で指定してください");
    }
    for (var i = 0; i < records.length; i++) {
      var r = records[i];
      if (r === null || typeof r !== "object" || Array.isArray(r)) {
        throw new Error("records[" + i + "] は辞書（input・pred・gold を持つオブジェクト）で指定してください");
      }
    }
    if (!Array.isArray(pairs)) {
      throw new Error("pairs は配列で指定してください");
    }
    for (var j = 0; j < pairs.length; j++) {
      var p = pairs[j];
      if (!Array.isArray(p) || p.length !== 2) {
        throw new Error("pairs[" + j + "] は [gold, pred] の長さ 2 の配列で指定してください");
      }
    }
    if (limit !== undefined) {
      if (typeof limit !== "number" || !isFinite(limit) || Math.floor(limit) !== limit || limit < 0) {
        throw new Error("limit は 0 以上の整数で指定してください");
      }
    }
  }

  // {"責務":"記録の (gold, pred) が指定の組のどれかに一致するかを判定する","処理":["pairs を先頭から順に見る","組の gold と pred が記録の gold と pred に等しい（厳密比較）組があれば真を返す","無ければ偽を返す"],"引数":{"gold":"記録の正解","pred":"記録の予測","pairs":"[gold, pred] の二つ組の配列（検査済み）"},"戻り値":"一致すれば true、しなければ false","副作用":"なし","エラー":"なし（例外を投げない）"}
  function matchesAnyPair(gold, pred, pairs) {
    for (var k = 0; k < pairs.length; k++) {
      if (pairs[k][0] === gold && pairs[k][1] === pred) {
        return true;
      }
    }
    return false;
  }

  // {"責務":"評価の記録から、指定の (正解, 予測) の組に合う誤りの例を先頭から最大 limit 件返す","処理":["引数を検査する（不正なら例外）","limit が省略されたら 5 とする","records を元の順序のまま見て、gold と pred が pairs のどれかに一致する記録を集める","集めた件数が limit に達したら打ち切る","各記録を {input, pred, gold} の新しい辞書にして返す（元の記録は変えない）"],"引数":{"records":"{input, pred, gold} の記録の配列","pairs":"照合する [gold, pred] の二つ組の配列","limit":"返す件数の上限（省略時 5、0 なら空の配列）"},"戻り値":"一致した記録を元の順序で並べた {input, pred, gold} の配列（最大 limit 件）","副作用":"なし（入力を書き換えない）","エラー":"records・pairs・limit の型や値が不正な時は日本語のメッセージで Error を投げる"}
  function topErrorExamples(records, pairs, limit) {
    assertArgs(records, pairs, limit);
    var max = limit === undefined ? 5 : limit;
    var out = [];
    for (var i = 0; i < records.length && out.length < max; i++) {
      var r = records[i];
      if (matchesAnyPair(r.gold, r.pred, pairs)) {
        out.push({ input: r.input, pred: r.pred, gold: r.gold });
      }
    }
    return out;
  }

  var api = { topErrorExamples: topErrorExamples };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OllErrorExamples = api; }
})(typeof self !== "undefined" ? self : (typeof globalThis !== "undefined" ? globalThis : this));
