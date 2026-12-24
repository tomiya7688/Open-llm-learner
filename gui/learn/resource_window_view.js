// 資源の時間帯（開始と終了の HH:MM）と現在時刻から、画面に出す一行を作る純粋な部品（Z205）。
// 通信・DOM・タイマーには触れない。画面（app.js・tasks.js）と試験（tools/gui/test_resource_window_view.js）の両方から使う。
// 終了が開始より前の時間帯は日をまたぐ（夜間）として扱う。終了は含まず、開始は含む。
(function (root) {
  "use strict";

  // {"責務":"HH:MM の文字列を、0 時 0 分からの分（整数）にする","処理":["HH:MM の形（時 00-23・分 00-59）かを正規表現で確かめる","時を 60 倍して分を足す"],"引数":{"text":"HH:MM の文字列","name":"エラー文に出す項目名（例: 開始）"},"戻り値":"0 から 1439 の整数（分）","副作用":"なし","エラー":"形が違えば日本語の Error を投げる"}
  function parseHHMM(text, name) {
    var m = typeof text === "string" ? /^([01]\d|2[0-3]):([0-5]\d)$/.exec(text) : null;
    if (!m) { throw new Error(name + "は HH:MM（時 00-23、分 00-59）の形で指定してください"); }
    return Number(m[1]) * 60 + Number(m[2]);
  }

  // {"責務":"現在時刻の時と分を確かめ、0 時 0 分からの分（整数）にする","処理":["hour が 0-23 の整数か、minute が 0-59 の整数かを確かめる","時を 60 倍して分を足す"],"引数":{"now":"{hour, minute} の現在時刻"},"戻り値":"0 から 1439 の整数（分）","副作用":"なし","エラー":"now が無い・整数でない・範囲外なら日本語の Error を投げる"}
  function nowToMinutes(now) {
    if (!now || typeof now !== "object") { throw new Error("現在時刻は {hour, minute} の形で指定してください"); }
    if (!Number.isInteger(now.hour) || now.hour < 0 || now.hour > 23) {
      throw new Error("時は 0 から 23 の整数で指定してください");
    }
    if (!Number.isInteger(now.minute) || now.minute < 0 || now.minute > 59) {
      throw new Error("分は 0 から 59 の整数で指定してください");
    }
    return now.hour * 60 + now.minute;
  }

  // {"責務":"現在時刻が時間帯の中かを判定する。終了が開始より前なら夜間（日をまたぐ）として扱う","処理":["開始と終了を分にする","開始が終了以下なら、開始以上かつ終了未満かを返す","開始が終了より後なら、開始以上または終了未満かを返す（夜間）"],"引数":{"startMin":"開始（0 から 1439 の分）","endMin":"終了（0 から 1439 の分）","nowMin":"現在時刻（0 から 1439 の分）"},"戻り値":"時間帯の中なら真","副作用":"なし","エラー":"例外は投げない（呼び出し側で値を確かめてから使う）"}
  function isInsideMinutes(startMin, endMin, nowMin) {
    if (startMin <= endMin) { return nowMin >= startMin && nowMin < endMin; }
    return nowMin >= startMin || nowMin < endMin;
  }

  // {"責務":"資源の時間帯と現在時刻から「時間帯の内です（HH:MM〜HH:MM）」または「時間帯の外です。次は HH:MM に始まります」の一行を作る","処理":["window の start・end を HH:MM として確かめる","now の時と分を確かめる","現在時刻が時間帯の中かを判定する","中なら内の文、外なら次の開始（start）を添えた外の文を返す"],"引数":{"window":"{start: \"HH:MM\", end: \"HH:MM\"}（end が start より前なら夜間）","now":"{hour: 0-23 の整数, minute: 0-59 の整数}"},"戻り値":"表示する日本語の一行","副作用":"なし","エラー":"window や now の形・範囲が不正なら日本語の Error を投げる"}
  function windowStatusText(window, now) {
    if (!window || typeof window !== "object") { throw new Error("時間帯は {start, end} の形で指定してください"); }
    var startMin = parseHHMM(window.start, "開始");
    var endMin = parseHHMM(window.end, "終了");
    var nowMin = nowToMinutes(now);
    if (isInsideMinutes(startMin, endMin, nowMin)) {
      return "時間帯の内です（" + window.start + "〜" + window.end + "）";
    }
    return "時間帯の外です。次は " + window.start + " に始まります";
  }

  var api = {
    windowStatusText: windowStatusText
  };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OllResourceWindowView = api; }
})(typeof window !== "undefined" ? window : (typeof self !== "undefined" ? self : undefined));
