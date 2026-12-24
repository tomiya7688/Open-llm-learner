// 長い処理（学習・評価・比較・取得・Task 学習）の進捗と取り消しの表示文字列を作る純粋な部品（N301）。
// 通信・DOM・タイマーには触れない。画面（app.js・tasks.js）と試験（tools/gui/test_progress_view.js）の両方から使う。
(function (root) {
  "use strict";

  // {"責務":"数が有限で 0 以上かを確かめる","引数":{"v":"確かめる値"},"戻り値":"条件を満たせば真"}
  function isNonNegativeNumber(v) {
    return typeof v === "number" && isFinite(v) && v >= 0;
  }

  // {"責務":"NDJSON の EVENT 一件（{name, data}）を進捗の一行にする。progress 以外・読めない形は空文字","処理":["name が progress で data があるかを確かめる","step（と steps）があれば「step 3 / 10」の形にする","loss が有限の数なら小数 4 桁で足す","何も無ければ空文字を返す"],"引数":{"ev":"EVENT 一件（name・data）"},"戻り値":"表示する一行（無ければ空文字）","副作用":"なし","エラー":"例外は投げない（形が違えば空文字）"}
  function progressLineText(ev) {
    if (!ev || ev.name !== "progress" || !ev.data || typeof ev.data !== "object") { return ""; }
    var d = ev.data;
    var parts = [];
    if (isNonNegativeNumber(d.step)) {
      parts.push(isNonNegativeNumber(d.steps) && d.steps > 0 ? "step " + d.step + " / " + d.steps : "step " + d.step);
    }
    if (typeof d.loss === "number" && isFinite(d.loss)) { parts.push("loss " + d.loss.toFixed(4)); }
    return parts.join("　");
  }

  // {"責務":"EVENT の列から、いちばん新しい進捗の一行を作る","処理":["後ろから順に progressLineText を試す","最初に空でない文字を返す"],"引数":{"events":"EVENT の配列（無い時は空の扱い）"},"戻り値":"進捗の一行（無ければ空文字）","副作用":"なし","エラー":"配列でなければ空文字"}
  function lastProgressText(events) {
    if (!Array.isArray(events)) { return ""; }
    for (var i = events.length - 1; i >= 0; i--) {
      var t = progressLineText(events[i]);
      if (t !== "") { return t; }
    }
    return "";
  }

  // {"責務":"実行中の経過時間を「<名前>の実行中です（経過 N 秒）」の一行にする","処理":["開始と現在の時刻（ミリ秒）から経過の秒を切り捨てで出す","負や数でない時は 0 秒として扱う"],"引数":{"label":"処理の名前（例: 評価）","startMs":"開始時刻（ミリ秒）","nowMs":"現在時刻（ミリ秒）"},"戻り値":"表示する一行","副作用":"なし","エラー":"例外は投げない"}
  function elapsedText(label, startMs, nowMs) {
    var sec = isNonNegativeNumber(nowMs - startMs) ? Math.floor((nowMs - startMs) / 1000) : 0;
    return label + "の実行中です（経過 " + sec + " 秒）";
  }

  // {"責務":"取り消しの後の文を作る。サーバー側の処理は止まらない場合があることを必ず添える（正直な表示）","引数":{"label":"取り消した処理の名前"},"戻り値":"表示する一行","副作用":"なし"}
  function cancelledText(label) {
    return label + "を取り消しました。画面の待ちをやめただけで、サーバー側の処理は止まらない場合があります。";
  }

  // {"責務":"実行中かどうかから、開始と取り消しのボタンの可否を決める。取り消しは取り消せる処理の実行中だけ押せる","引数":{"running":"実行中なら真","cancellable":"この処理を取り消せるなら真"},"戻り値":"{startDisabled, cancelDisabled}","副作用":"なし"}
  function controlState(running, cancellable) {
    return { startDisabled: !!running, cancelDisabled: !(running && cancellable) };
  }

  // {"責務":"完了数と総数から「進捗: 3/10 件」の一行を作る。総数が 0 か null の時は総数が不明と添える","処理":["done と total が 0 以上の数かを確かめ、違えば日本語の Error を投げる","total が null か 0 なら「進捗: N 件（総数が不明）」の形にする","それ以外は「進捗: done/total 単位」の形にする"],"引数":{"done":"完了した数（0 以上の数）","total":"総数（0 以上の数。不明は null か 0）","unit":"単位（例: 件。省略可）"},"戻り値":"表示する一行","副作用":"なし","エラー":"done または total が 0 以上の有限の数でなければ Error を投げる"}
  function progressLine(done, total, unit) {
    if (!isNonNegativeNumber(done)) { throw new Error("完了数は 0 以上の数で指定してください"); }
    if (total !== null && !isNonNegativeNumber(total)) { throw new Error("総数は 0 以上の数か null で指定してください"); }
    var u = typeof unit === "string" && unit !== "" ? " " + unit : "";
    if (total === null || total === 0) {
      return "進捗: " + done + u + "（総数が不明）";
    }
    return "進捗: " + done + "/" + total + u;
  }

  // {"責務":"経過時間と進み具合から「残り約 N 分」の見積もりの一行を作る。進みが無い時は見積もれない","処理":["elapsedSec・done・total を確かめ、違えば Error を投げる","done が 0 か total が不明（null・0）なら「見積もり中」を返す","1 件あたりの時間から残りの秒を出し、分に切り上げて「残り約 N 分」にする","残りが負なら 0 分とする"],"引数":{"elapsedSec":"ここまでの経過秒（0 以上の数）","done":"完了した数（0 以上の数）","total":"総数（0 以上の数。不明は null か 0）"},"戻り値":"見積もりの一行","副作用":"なし","エラー":"引数が 0 以上の有限の数（total は null も可）でなければ Error を投げる"}
  function etaText(elapsedSec, done, total) {
    if (!isNonNegativeNumber(elapsedSec)) { throw new Error("経過秒は 0 以上の数で指定してください"); }
    if (!isNonNegativeNumber(done)) { throw new Error("完了数は 0 以上の数で指定してください"); }
    if (total !== null && !isNonNegativeNumber(total)) { throw new Error("総数は 0 以上の数か null で指定してください"); }
    if (done === 0 || total === null || total === 0) { return "見積もり中"; }
    var remainSec = elapsedSec * (total - done) / done;
    if (remainSec < 0) { remainSec = 0; }
    return "残り約 " + Math.ceil(remainSec / 60) + " 分";
  }

  // {"責務":"実行の状態を、画面に出す停止の文にする","処理":["state が running・stopping・stopped のどれかを確かめる","running は「実行中」、stopping は「停止を要求しました」、stopped は「停止しました」を返す","それ以外は Error を投げる"],"引数":{"state":"実行の状態（running・stopping・stopped のどれか）"},"戻り値":"表示する一行","副作用":"なし","エラー":"state が三つのどれでもなければ Error を投げる"}
  function stopStatusText(state) {
    if (state === "running") { return "実行中"; }
    if (state === "stopping") { return "停止を要求しました"; }
    if (state === "stopped") { return "停止しました"; }
    throw new Error("実行の状態は running・stopping・stopped のどれかで指定してください");
  }

  var api = {
    progressLineText: progressLineText,
    lastProgressText: lastProgressText,
    elapsedText: elapsedText,
    cancelledText: cancelledText,
    controlState: controlState,
    progressLine: progressLine,
    etaText: etaText,
    stopStatusText: stopStatusText
  };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OllProgressView = api; }
})(typeof window !== "undefined" ? window : (typeof self !== "undefined" ? self : undefined));
