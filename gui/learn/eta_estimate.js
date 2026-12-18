// 学習の残り時間の推定（W38）を一行の文字にする純粋な関数。経過時間と進んだ割合（step / steps）から残りを見込む。
// 通信・DOM・ファイルには触れない。画面（app.js）と試験（tools/gui/test_eta_estimate.js）の両方から使う。
(function (root) {
  "use strict";

  // 表示の単位（分）。残りが 1 秒でもあれば 1 分と言うように切り上げる
  var SECONDS_PER_MINUTE = 60;

  // {"責務":"値が有限の数で、下限以上かを確かめる","引数":{"v":"確かめる値","min":"許される下限"},"戻り値":"条件を満たせば真、そうでなければ偽"}
  function isNumberAtLeast(v, min) {
    return typeof v === "number" && isFinite(v) && v >= min;
  }

  // {"責務":"経過時間と進んだ割合から、残りの秒数を見込む（直線の見込み: 残り = 経過 × (1 − 割合) ÷ 割合）","処理":["経過時間が 0 以上の有限の数かを確かめる","step が 0 以上、steps が 1 以上の有限の数かを確かめる。外れたら null","割合（step ÷ steps）が 0 なら見込めないので null","割合が 1 を超えるなら 1 に丸める。完了なら残りは 0 秒","残り = 経過 × (1 − 割合) ÷ 割合 を返す"],"引数":{"elapsedSec":"経過時間の秒","step":"進んだ step 数","steps":"総 step 数"},"戻り値":"残りの秒（0 以上の数）。見込めない時は null","副作用":"なし","エラー":"例外は投げない"}
  function estimateRemainingSeconds(elapsedSec, step, steps) {
    if (!isNumberAtLeast(elapsedSec, 0) || !isNumberAtLeast(step, 0) || !isNumberAtLeast(steps, 1)) {
      return null;
    }
    var fraction = Math.min(step / steps, 1);
    if (fraction <= 0) { return null; }
    return elapsedSec * (1 - fraction) / fraction;
  }

  // {"責務":"残り時間を画面の一行にする。見込めれば「残り 約 N 分」、見込めなければ「残り時間は推定できません」","処理":["estimateRemainingSeconds で残りの秒を求める","null なら「残り時間は推定できません」を返す","残りを分に直し、1 秒でもあれば 1 分として切り上げる","「残り 約 N 分」を返す"],"引数":{"elapsedSec":"経過時間の秒","step":"進んだ step 数","steps":"総 step 数"},"戻り値":"表示する文字列（例: 残り 約 12 分、残り時間は推定できません）","副作用":"なし","エラー":"例外は投げない"}
  function remainingText(elapsedSec, step, steps) {
    var sec = estimateRemainingSeconds(elapsedSec, step, steps);
    if (sec === null) { return "残り時間は推定できません"; }
    var minutes = Math.ceil(sec / SECONDS_PER_MINUTE);
    return "残り 約 " + minutes + " 分";
  }

  var api = { estimateRemainingSeconds: estimateRemainingSeconds, remainingText: remainingText };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OllEtaEstimate = api; }
})(typeof window !== "undefined" ? window : (typeof self !== "undefined" ? self : undefined));
