// 資源の上限（CPU・VRAM・時間帯）の日本語の表示文を作る純粋な部品（Z215）。
// 通信・DOM・タイマーには触れない。画面（app.js）と試験（tools/gui/test_resource_limit_text.js）の両方から使う。
(function (root) {
  "use strict";

  // {"責務":"HH:MM 形式の時刻（00:00〜23:59）かを確かめる","処理":["文字列かを確かめる","HH:MM の形に合うかを正規表現で確かめる","時と分の範囲を確かめる"],"引数":{"v":"確かめる値"},"戻り値":"HH:MM として正しければ真","副作用":"なし","エラー":"例外は投げない（違えば偽）"}
  function isHHMM(v) {
    if (typeof v !== "string") { return false; }
    var m = /^(\d{2}):(\d{2})$/.exec(v);
    if (!m) { return false; }
    return Number(m[1]) <= 23 && Number(m[2]) <= 59;
  }

  // {"責務":"資源の上限の値を確かめ、表示に使う一行ずつの文にする","処理":["limits がオブジェクトで、cpu_percent が 1〜100 の整数かを確かめる","vram_gb が 0 より大きい有限の数かを確かめる","window の start・end が HH:MM かを確かめる","三行の文を作って改行で結ぶ"],"引数":{"limits":"{cpu_percent: 1〜100 の整数, vram_gb: 0 より大きい数, window: {start: \"HH:MM\", end: \"HH:MM\"}}"},"戻り値":"改行で結んだ日本語の文（三行）","副作用":"なし","エラー":"値が範囲外・型違いの時は日本語の Error を投げる"}
  function resourceLimitText(limits) {
    if (!limits || typeof limits !== "object") { throw new Error("資源の上限はオブジェクトで指定してください"); }
    var cpu = limits.cpu_percent;
    if (typeof cpu !== "number" || !Number.isInteger(cpu) || cpu < 1 || cpu > 100) {
      throw new Error("CPU の上限は 1〜100 の整数で指定してください");
    }
    var vram = limits.vram_gb;
    if (typeof vram !== "number" || !isFinite(vram) || vram <= 0) {
      throw new Error("VRAM の上限は 0 より大きい数で指定してください");
    }
    var win = limits.window;
    if (!win || typeof win !== "object" || !isHHMM(win.start) || !isHHMM(win.end)) {
      throw new Error("時間帯は HH:MM 形式の開始と終了で指定してください");
    }
    return [
      "CPU は " + cpu + "% まで",
      "VRAM は " + vram + " GB まで",
      "時間帯: " + win.start + "〜" + win.end
    ].join("\n");
  }

  var api = {
    resourceLimitText: resourceLimitText
  };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OllResourceLimitText = api; }
})(typeof window !== "undefined" ? window : (typeof self !== "undefined" ? self : undefined));
