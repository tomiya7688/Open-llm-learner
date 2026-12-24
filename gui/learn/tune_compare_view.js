// 学習率の探索（tune）の試行結果を、比較の表示文字列（日本語の行の配列）にする純粋な部品（Z202）。
// 通信・DOM・タイマーには触れない。画面と試験（tools/gui/test_tune_compare_view.js）の両方から使う。
(function (root) {
  "use strict";

  // {"責務":"検証値が有限の数かを確かめる","引数":{"v":"確かめる値"},"戻り値":"有限の数なら真"}
  function hasVal(v) {
    return typeof v === "number" && isFinite(v);
  }

  // {"責務":"試行の一件を、比較の一行にする（失敗は「失敗: <error>」、成功は学習率と検証値）","処理":["error が有るなら「失敗: 」の形にする","検証値が有限の数なら学習率と検証値（小数 4 桁）を足す","どちらでもなければ検証値なしの形にする"],"引数":{"t":"試行の一件（candidate・lr・val・error）"},"戻り値":"表示する一行","副作用":"なし","エラー":"例外は投げない（形が違えば空の候補名で扱う）"}
  function trialLine(t) {
    var name = t && typeof t.candidate === "string" ? t.candidate : "";
    if (t && t.error !== null && t.error !== undefined && t.error !== "") {
      return name + "　失敗: " + String(t.error);
    }
    var lr = t && typeof t.lr === "number" && isFinite(t.lr) ? String(t.lr) : "-";
    if (t && hasVal(t.val)) {
      var shown = typeof t.shown === "number" ? t.shown : t.val;
      return name + "　" + (typeof t.shown === "number" ? "損失 " : "検証 ") + shown.toFixed(4);
    }
    return name + "　学習率 " + lr + "　検証なし";
  }

  // {"責務":"試行の並び順を決める（検証値の大きい順、検証値なしは後ろ、同じなら元の順）","処理":["検証値の有無で先に分ける","両方に値があれば大きい方を前にする","同じなら元の並びの位置で決める"],"引数":{"a":"試行 A（index を持つ）","b":"試行 B（index を持つ）"},"戻り値":"並べ替えの比較値（負なら a が前）","副作用":"なし","エラー":"例外は投げない"}
  function compareTrials(a, b) {
    var av = hasVal(a.trial.val);
    var bv = hasVal(b.trial.val);
    if (av !== bv) { return av ? -1 : 1; }
    if (av && a.trial.val !== b.trial.val) { return b.trial.val - a.trial.val; }
    return a.index - b.index;
  }

  // {"責務":"試行の列から、比較の表示行（候補ごとの行と最後の結論の行）の配列を作る","処理":["配列でなければ空の列として扱う","試行を元の位置とともに包み、並べ替える","並んだ順に一行ずつ作る","検証値が有る試行のうち最大のものを選び、結論の行を足す","有る試行が無ければ「良い候補はありません」を返す"],"引数":{"trials":"試行の配列（candidate・lr・val・error を持つ）"},"戻り値":"日本語の行の配列（最後の行が結論）","副作用":"なし","エラー":"例外は投げない（配列でなければ結論だけの配列）"}
  function tuneCompareText(trials) {
    var list = Array.isArray(trials) ? trials : [];
    var wrapped = list.map(function (t, i) { return { trial: t || {}, index: i }; });
    wrapped.sort(compareTrials);
    var lines = wrapped.map(function (w) { return trialLine(w.trial); });
    var best = null;
    list.forEach(function (t) {
      if (t && hasVal(t.val) && (best === null || t.val > best.val)) { best = t; }
    });
    if (best === null) {
      lines.push("良い候補はありません");
    } else {
      lines.push("最良の候補: " + best.candidate);
    }
    return lines;
  }

  var api = {
    tuneCompareText: tuneCompareText
  };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OllTuneCompareView = api; }
})(typeof window !== "undefined" ? window : (typeof self !== "undefined" ? self : undefined));
