// 学習の損失の傾きを一行の文字にする（U3306）。画面に既にある損失の列（progress の loss）だけを使う純粋な関数で、通信・画面の書き換えはしない。
// 判定の規則は core/cmd/mods/train/loss_trend.py の judge_loss_trend と同じ（直近 window 個の平均と、その前 window 個の平均を比べる）。utility_loss_trend の op は呼ばない。
(function (root) {
  "use strict";

  // {"責務":{"WINDOW":"傾きを見る平均の個数（既定 5）","FLAT_RATIO":"止まったとみなす相対変化の上限（既定 0.01）","LABELS":"判定と表示の文言の対応"},
  //  "補足":"表示に使うのはこの既定値だけ。判定の規則を変える時は loss_trend.py と合わせる"}
  var WINDOW = 5;
  var FLAT_RATIO = 0.01;
  var LABELS = { down: "下がっている", flat: "止まった", up: "上がっている", insufficient: "データ不足" };
  // 0 除算を避けるための小さな数（loss_trend.py の _EPS と同じ）
  var EPS = 1e-12;

  // {"責務":{"isFiniteNumber":"値が有限の数（bool を除く）かどうかを判定する"},
  //  "処理":["typeof が number で、有限かどうかを返す"],
  //  "引数":{"v":"判定する値"},"戻り値":"有限の数なら true、それ以外は false","エラー":"なし（判定のみ）"}
  function isFiniteNumber(v) {
    return typeof v === "number" && isFinite(v);
  }

  // {"責務":{"judgeTrend":"損失の列の直近 window 個の平均と、その前 window 個の平均を比べ、傾向の判定を返す"},
  //  "処理":["入力を確かめ、不正なら insufficient を返す","列の長さが window の 2 倍に届かなければ insufficient","相対変化が flatRatio 以下なら flat","直近の平均が前より小さければ down、そうでなければ up"],
  //  "引数":{"losses":"損失の数の配列","window":"平均を取る個数（1 以上の整数）","flatRatio":"止まったとみなす相対変化の上限（0 より大きい有限の数）"},
  //  "戻り値":"判定の文字列（down・flat・up・insufficient のどれか）",
  //  "エラー":"例外は投げない。入力が不正な時は insufficient を返す",
  //  "補足":"相対変化は |直近 - 前| / max(|前|, EPS)"}
  function judgeTrend(losses, window, flatRatio) {
    if (!Array.isArray(losses) || !Number.isInteger(window) || window < 1) { return "insufficient"; }
    if (!isFiniteNumber(flatRatio) || flatRatio <= 0) { return "insufficient"; }
    var values = losses.filter(isFiniteNumber);
    // 直近と、その前の区間が両方そろわない時はデータ不足
    if (values.length < window * 2) { return "insufficient"; }
    var recent = values.slice(-window);
    var prev = values.slice(-2 * window, -window);
    var recentMean = recent.reduce(function (a, b) { return a + b; }, 0) / window;
    var prevMean = prev.reduce(function (a, b) { return a + b; }, 0) / window;
    var relative = Math.abs(recentMean - prevMean) / Math.max(Math.abs(prevMean), EPS);
    if (relative <= flatRatio) { return "flat"; }
    return recentMean < prevMean ? "down" : "up";
  }

  // {"責務":{"lossSeries":"EVENT 行の列から損失の数の列を取り出す（data.loss が有限の数の行だけ。OllLearnOps.lossPoints と同じ条件）"},
  //  "処理":["各行の data.loss が有限の数なら、その値を順に残す"],
  //  "引数":{"events":"{name, data} の配列"},"戻り値":"損失の数の配列（無ければ空）","エラー":"例外は投げない（配列でなければ空）"}
  function lossSeries(events) {
    var out = [];
    (Array.isArray(events) ? events : []).forEach(function (ev) {
      var d = ev && ev.data;
      if (d && isFiniteNumber(d.loss)) { out.push(d.loss); }
    });
    return out;
  }

  // {"責務":{"labelFor":"判定の文字列から「損失: 〜」の一行の文言を作る"},
  //  "処理":["判定に対応する文言を LABELS から引く","知らない判定は データ不足 にする"],
  //  "引数":{"verdict":"judgeTrend の戻り値"},"戻り値":"「損失: 下がっている」などの文字列","エラー":"例外は投げない"}
  function labelFor(verdict) {
    var word = Object.prototype.hasOwnProperty.call(LABELS, verdict) ? LABELS[verdict] : LABELS.insufficient;
    return "損失: " + word;
  }

  // {"責務":{"trendText":"EVENT 行の列から、損失の傾きの一行の文言を作る（画面の進み具合の行に足す）"},
  //  "処理":["lossSeries で損失の列を作る","WINDOW と FLAT_RATIO で judgeTrend を呼ぶ","labelFor で文言にする"],
  //  "引数":{"events":"trainEvents（{name, data} の配列）"},"戻り値":"「損失: 下がっている」などの文字列","エラー":"例外は投げない"}
  function trendText(events) {
    return labelFor(judgeTrend(lossSeries(events), WINDOW, FLAT_RATIO));
  }

  var api = {
    WINDOW: WINDOW,
    FLAT_RATIO: FLAT_RATIO,
    LABELS: LABELS,
    judgeTrend: judgeTrend,
    lossSeries: lossSeries,
    labelFor: labelFor,
    trendText: trendText,
  };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.LossTrendLabel = api;
})(typeof window !== "undefined" ? window : globalThis);
