// 学習の評価結果（loss・perplexity）の履歴（W31）。評価のたびに localStorage へ残し、直近の件数だけを画面に並べる。
// 保存できない時（容量の上限・壊れた値・storage が無い）は履歴を空として扱い、例外で画面を止めない。通信はしない。
(function (root) {
  "use strict";

  // {"責務":{"KEY":"localStorage のキー","MAX":"保存する最大件数"},
  //  "補足":"キーと件数は仕様（docs/design/wiring-round-4.md の W31）に合わせる。変える時は試験も合わせる"}
  var KEY = "oll.learn.eval.history.v1";
  var MAX = 20;

  // {"責務":{"isFiniteNumber":"値が有限の数（bool を除く）かどうかを判定する"},
  //  "処理":["typeof が number で、有限かどうかを返す"],
  //  "引数":{"v":"判定する値"},"戻り値":"有限の数なら true、それ以外は false","エラー":"なし（判定のみ）"}
  function isFiniteNumber(v) {
    return typeof v === "number" && isFinite(v);
  }

  // {"責務":{"normalize":"一件の履歴を、保存と表示に使える形に整える"},
  //  "処理":["オブジェクトでなければ null を返す","loss が有限の数でなければ null（評価の値が無い行は残さない）","perplexity・tokens・at は有限の数の時だけ入れ、それ以外は null"],
  //  "引数":{"e":"履歴の一件（任意の値）"},"戻り値":"整えた {at, loss, perplexity, tokens} または null",
  //  "エラー":"例外は投げない"}
  function normalize(e) {
    if (!e || typeof e !== "object") { return null; }
    if (!isFiniteNumber(e.loss)) { return null; }
    return {
      at: isFiniteNumber(e.at) ? e.at : null,
      loss: e.loss,
      perplexity: isFiniteNumber(e.perplexity) ? e.perplexity : null,
      tokens: isFiniteNumber(e.tokens) ? e.tokens : null
    };
  }

  // {"責務":{"parse":"保存された文字列を履歴の配列にする。壊れていれば空の配列"},
  //  "処理":["文字列でなければ空の配列","JSON として読めなければ空の配列","配列でなければ空の配列","各要素を normalize し、有効なものだけを新しい順の先頭から MAX 件まで残す"],
  //  "引数":{"raw":"localStorage から読んだ文字列（null も可）"},"戻り値":"履歴の配列（新しい順）",
  //  "エラー":"例外は投げない。壊れた値は空として扱う"}
  function parse(raw) {
    if (typeof raw !== "string") { return []; }
    var data;
    try { data = JSON.parse(raw); } catch (err) { return []; }
    if (!Array.isArray(data)) { return []; }
    var out = [];
    for (var i = 0; i < data.length && out.length < MAX; i++) {
      var n = normalize(data[i]);
      if (n) { out.push(n); }
    }
    return out;
  }

  // {"責務":{"add":"新しい評価の結果を履歴の先頭に足し、件数の上限を守る"},
  //  "処理":["一件を normalize する。評価の値が無ければ履歴をそのまま返す","先頭に足し、MAX を超えた古い分を落とす"],
  //  "引数":{"list":"今の履歴（新しい順）","entry":"評価の結果 {loss, perplexity, tokens}","now":"記録時刻（ミリ秒。省略時は現在時刻）"},
  //  "戻り値":"新しい履歴の配列（list は変えない）","エラー":"例外は投げない"}
  function add(list, entry, now) {
    var base = Array.isArray(list) ? list : [];
    var e = entry && typeof entry === "object" ? Object.assign({}, entry, { at: isFiniteNumber(now) ? now : Date.now() }) : null;
    var n = normalize(e);
    if (!n) { return base.slice(0, MAX); }
    return [n].concat(base).slice(0, MAX);
  }

  // {"責務":{"load":"localStorage から履歴を読む。読めなければ空"},
  //  "処理":["storage が無ければ空の配列","getItem を try で呼び、例外なら空の配列","結果を parse する"],
  //  "引数":{"storage":"localStorage 相当（getItem を持つ）"},"戻り値":"履歴の配列（新しい順）",
  //  "エラー":"例外は投げない"}
  function load(storage) {
    if (!storage || typeof storage.getItem !== "function") { return []; }
    try { return parse(storage.getItem(KEY)); } catch (err) { return []; }
  }

  // {"責務":{"save":"履歴を localStorage に書く。書けなければ false を返す"},
  //  "処理":["storage が無ければ false","JSON にして setItem を try で呼ぶ","例外（容量の上限など）は false にして、画面は続ける"],
  //  "引数":{"storage":"localStorage 相当（setItem を持つ）","list":"保存する履歴の配列"},
  //  "戻り値":"保存できたら true、できなければ false","エラー":"例外は投げない",
  //  "副作用":"storage の KEY の値を書き換える"}
  function save(storage, list) {
    if (!storage || typeof storage.setItem !== "function") { return false; }
    try {
      storage.setItem(KEY, JSON.stringify(Array.isArray(list) ? list.slice(0, MAX) : []));
      return true;
    } catch (err) {
      return false;
    }
  }

  // {"責務":{"describe":"履歴の一件を画面に出す一行の文字にする"},
  //  "処理":["loss を必ず出し、perplexity と tokens は値がある時だけ足す","時刻があれば先頭に、ローカルの時刻（時:分:秒）を付ける"],
  //  "引数":{"e":"履歴の一件"},"戻り値":"表示用の文字列（一件が不正なら空文字）","エラー":"例外は投げない"}
  function describe(e) {
    var n = normalize(e);
    if (!n) { return ""; }
    var parts = [];
    if (n.at !== null) {
      var d = new Date(n.at);
      var pad = function (x) { return (x < 10 ? "0" : "") + x; };
      parts.push(pad(d.getHours()) + ":" + pad(d.getMinutes()) + ":" + pad(d.getSeconds()));
    }
    parts.push("loss " + n.loss.toFixed(4));
    if (n.perplexity !== null) { parts.push("perplexity " + n.perplexity.toFixed(4)); }
    if (n.tokens !== null) { parts.push("tokens " + n.tokens); }
    return parts.join(" / ");
  }

  var api = { KEY: KEY, MAX: MAX, parse: parse, add: add, load: load, save: save, describe: describe };
  root.EvalHistory = api;
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
})(typeof window !== "undefined" ? window : globalThis);
