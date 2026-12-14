// チャット画面。送信のたびに POST /package へ {"kind":"text","text":...} を送り、返答を表示する。
// 通信は同じ origin の /package（と /resources）だけ。会話履歴は localStorage に保存する（件数の上限あり）。
(function () {
  "use strict";
  var log = document.getElementById("log");
  var form = document.getElementById("form");
  var input = document.getElementById("input");
  var send = document.getElementById("send");
  var stop = document.getElementById("stop");
  var regen = document.getElementById("regen");
  var clear = document.getElementById("clear");
  var status = document.getElementById("status");
  var model = document.getElementById("model");
  var modelSwitch = document.getElementById("model-switch");
  var modelSelect = document.getElementById("model-select");
  var tokenBox = document.getElementById("token-box"); // トークンの入力欄（401 の時だけ出す）
  var tokenInput = document.getElementById("token-input");
  var token = ""; // 認証に使うトークン。メモリだけに持ち、保存しない（localStorage にも入れない）

  // ---- 文字の大きさ（U1409）。学習画面と同じキー・同じ倍率。学習の部品を読み込まないので、ここに同じ値を置く ----
  var TEXT_SIZE_KEY = "oll.textsize.v1"; // 保存先（端末の localStorage。段階の名前だけを入れる）
  var TEXT_SCALES = { standard: 1, large: 1.25, xlarge: 1.5 }; // 三段階と倍率。既定は standard
  var textSizeSel = document.getElementById("text-size");

  // {"責務":"文字の大きさの段階を決め、文書のルートの --text-scale に倍率を入れる（U1409）","処理":["値が三段階の名前と一致する時だけ、その段階を使う（不正・無しは標準に戻す）","倍率を documentElement の --text-scale に入れる"],"引数":{"raw":"localStorage から読んだ値（無ければ null）"},"戻り値":"採用した段階の名前","副作用":"文書のルートの CSS 変数を書き換える"}
  function applyTextSize(raw) {
    var known = typeof raw === "string" && Object.prototype.hasOwnProperty.call(TEXT_SCALES, raw);
    var key = known ? raw : "standard";
    document.documentElement.style.setProperty("--text-scale", String(TEXT_SCALES[key]));
    return key;
  }

  // {"責務":"端末に保存された文字の大きさで欄を初期化し、欄を変えた時に保存する（U1409）","処理":["localStorage から段階を読み、applyTextSize で適用して欄に入れる","欄が変わったら適用して localStorage に保存する（保存できなくても動かす）"],"副作用":"localStorage の読み書き・欄の値・文書のルートの CSS 変数"}
  function initTextSize() {
    if (!textSizeSel) { return; }
    var raw = null;
    try { raw = window.localStorage.getItem(TEXT_SIZE_KEY); } catch (e) { raw = null; } // 使えない端末では既定で動かす
    textSizeSel.value = applyTextSize(raw);
    textSizeSel.addEventListener("change", function () {
      var key = applyTextSize(textSizeSel.value);
      try { window.localStorage.setItem(TEXT_SIZE_KEY, key); } catch (e) { /* 保存できなくても動かす */ }
    });
  }
  initTextSize();

  // ---- 暗い表示（U1501）。学習画面と同じキー・同じ検査。切り替えの欄はこの画面には置かず、学習画面の設定をそのまま使う ----
  var DARK_KEY = "oll.darkmode.v1"; // 保存先（端末の localStorage。"on" か "off" を入れる）

  // {"責務":"保存された暗い表示の値を検査し、文書のルートに class dark を付け外しする（U1501）","処理":["値が文字列で \"on\" と一致する時だけ暗い表示にする（不正・無しは明るい表示）","on なら文書のルートに class dark を付け、そうでなければ外す"],"引数":{"raw":"localStorage から読んだ値（無ければ null）"},"戻り値":"採用した値（\"on\" か \"off\"）","副作用":"文書のルートの class を変える"}
  function applyDarkMode(raw) {
    var mode = raw === "on" ? "on" : "off";
    document.documentElement.classList.toggle("dark", mode === "on");
    return mode;
  }

  // {"責務":"端末に保存された暗い表示の値を読み、適用する（U1501）","処理":["localStorage から読む（使えない端末では既定の明るい表示）","applyDarkMode で適用する"],"副作用":"localStorage の読み出しと文書のルートの class"}
  function initDarkMode() {
    var raw = null;
    try { raw = window.localStorage.getItem(DARK_KEY); } catch (e) { raw = null; } // 使えない端末では既定で動かす
    applyDarkMode(raw);
  }
  initDarkMode();

  // ---- 縦書き（U1703）。学習画面と同じキー・同じ検査。切り替えの欄はこの画面には置かず、学習画面の設定をそのまま使う ----
  var VERTICAL_KEY = "oll.vertical.v1"; // 保存先（端末の localStorage。"on" か "off" を入れる）

  // {"責務":"保存された縦書きの値を検査し、文書のルートに class vertical を付け外しする（U1703）","処理":["値が文字列で \"on\" と一致する時だけ縦書きにする（不正・無しは横書き）","on なら文書のルートに class vertical を付け、そうでなければ外す"],"引数":{"raw":"localStorage から読んだ値（無ければ null）"},"戻り値":"採用した値（\"on\" か \"off\"）","副作用":"文書のルートの class を変える"}
  function applyVerticalMode(raw) {
    var mode = raw === "on" ? "on" : "off";
    document.documentElement.classList.toggle("vertical", mode === "on");
    return mode;
  }

  // {"責務":"端末に保存された縦書きの値を読み、適用する（U1703）","処理":["localStorage から読む（使えない端末では既定の横書き）","applyVerticalMode で適用する"],"副作用":"localStorage の読み出しと文書のルートの class"}
  function initVerticalMode() {
    var raw = null;
    try { raw = window.localStorage.getItem(VERTICAL_KEY); } catch (e) { raw = null; } // 使えない端末では既定で動かす
    applyVerticalMode(raw);
  }
  initVerticalMode();
  var authNeeded = false; // 直近の要求が 401 だったか（画像の機能の理由の文に使う）

  var HISTORY_KEY = "oll.chat.history.v1";
  var MAX_HISTORY = 50; // 保存する発言の上限（古いものから捨てる）
  var MAX_TEXT = 8000; // 一つの発言の保存する長さの上限（文字）
  var history = []; // [{role: "user"|"bot", text}]
  var busy = false;
  var controller = null; // 進行中の要求の AbortController

  // {"責務":"localStorage から会話履歴を読む","処理":["JSON を読み、形と件数を確かめる","使えない・壊れている時は空にする"],"戻り値":"発言の配列","副作用":"なし"}
  function loadHistory() {
    try {
      var list = JSON.parse(window.localStorage.getItem(HISTORY_KEY) || "[]");
      if (!Array.isArray(list)) { return []; }
      return list.filter(function (m) {
        return m && (m.role === "user" || m.role === "bot") && typeof m.text === "string";
      }).map(function (m) {
        return m.kind === "image" || m.kind === "gen" ? m : { role: m.role, text: m.text };
      }).slice(-MAX_HISTORY);
    } catch (e) {
      return [];
    }
  }

  // {"責務":"会話履歴を上限内にして localStorage へ保存する","処理":["末尾 MAX_HISTORY 件に切る","長い発言は MAX_TEXT 文字に切る","保存できない時は黙って続ける"],"副作用":"localStorage に書く"}
  function saveHistory() {
    history = history.slice(-MAX_HISTORY);
    try {
      window.localStorage.setItem(HISTORY_KEY, JSON.stringify(history.map(function (m) {
        var item = { role: m.role, text: m.text.slice(0, MAX_TEXT) };
        if (m.kind) { item.kind = m.kind; }
        return item;
      })));
    } catch (e) { /* 容量超過・無効化は無視する */ }
  }

  // {"責務":"発言の配列から、指定の位置の発言を除いた新しい配列を返す（U1406）","処理":["元の配列を複製する","位置が 0 以上の整数で範囲内の時だけ、その一件を外す","範囲外・整数でない位置は複製をそのまま返す"],"引数":{"list":"発言の配列（変えない）","index":"消す位置（0 から数える）"},"戻り値":"新しい配列","副作用":"なし（元の配列は変えない）"}
  function withoutAt(list, index) {
    var copy = list.slice();
    if (typeof index !== "number" || index % 1 !== 0 || index < 0 || index >= copy.length) { return copy; }
    copy.splice(index, 1);
    return copy;
  }

  var SNIPPETS_KEY = "oll.snippets.v1"; // 定型文の保存先（端末の localStorage。名前と本文の配列を入れる）
  var SNIPPET_MAX_COUNT = 50; // 定型文の一覧の上限（件）
  var SNIPPET_MAX_TEXT = 4000; // 定型文の一件の本文の上限（文字）

  // {"責務":"保存値の文字列を読み、名前と本文が文字列の定型文だけの配列にする（U1801）","処理":["文字列でなければ空の配列を返す","JSON として読み、配列でなければ空の配列を返す","要素のうち、名前と本文が空でない文字列のものだけ残す","上限の件数までに切る"],"引数":{"raw":"localStorage から読んだ値（無ければ null）"},"戻り値":"{name, text} の配列（壊れた値は空の配列）","副作用":"なし"}
  function parseSnippets(raw) {
    if (typeof raw !== "string") { return []; }
    var list;
    try { list = JSON.parse(raw); } catch (e) { return []; } // JSON でない値は壊れた値として空にする
    if (!Array.isArray(list)) { return []; }
    return list.filter(function (s) {
      return s && typeof s.name === "string" && typeof s.text === "string"
        && s.name.trim() !== "" && s.text.trim() !== "";
    }).slice(0, SNIPPET_MAX_COUNT).map(function (s) {
      return { name: s.name, text: s.text };
    });
  }

  // {"責務":"定型文を一件追加する。同じ名前があれば本文を置き換える（U1801）","処理":["名前と本文が空でないことを確かめる","本文が 4000 文字を超えたら拒否する","同じ名前があれば、その本文を置き換える（件数は増えない）","同じ名前が無く一覧が 50 件以上なら拒否する","それ以外は末尾に足す"],"引数":{"list":"定型文の配列（変えない）","name":"名前","text":"本文"},"戻り値":"{list, error}。error は拒否の理由の文（成功時は null）。list は新しい配列（拒否時は元の内容の複製）"}
  function addSnippet(list, name, text) {
    var copy = list.slice();
    if (typeof name !== "string" || name.trim() === "") { return { list: copy, error: "名前を入れてください" }; }
    if (typeof text !== "string" || text.trim() === "") { return { list: copy, error: "保存する本文が空です" }; }
    if (text.length > SNIPPET_MAX_TEXT) { return { list: copy, error: "本文は " + SNIPPET_MAX_TEXT + " 文字までです" }; }
    var key = name.trim();
    var at = -1;
    for (var i = 0; i < copy.length; i++) { if (copy[i].name === key) { at = i; break; } }
    if (at >= 0) {
      copy[at] = { name: key, text: text };
      return { list: copy, error: null };
    }
    if (copy.length >= SNIPPET_MAX_COUNT) { return { list: copy, error: "定型文は " + SNIPPET_MAX_COUNT + " 件までです。消してから保存してください" }; }
    copy.push({ name: key, text: text });
    return { list: copy, error: null };
  }

  // {"責務":"名前が一致する定型文を一件外した新しい配列を返す（U1801）","処理":["元の配列を複製する","名前が一致するものを外す（無ければ内容は変わらない）"],"引数":{"list":"定型文の配列（変えない）","name":"消す定型文の名前"},"戻り値":"新しい配列","副作用":"なし（元の配列は変えない）"}
  function removeSnippet(list, name) {
    return list.filter(function (s) { return s.name !== name; });
  }

  // {"責務":"端末に保存された定型文を読む（U1801）","処理":["localStorage から読む（使えない端末では空）","parseSnippets で検査して返す"],"戻り値":"定型文の配列","副作用":"localStorage の読み出し"}
  function loadSnippets() {
    var raw = null;
    try { raw = window.localStorage.getItem(SNIPPETS_KEY); } catch (e) { raw = null; } // 使えない端末では空で動かす
    return parseSnippets(raw);
  }

  // {"責務":"定型文の一覧を localStorage へ保存する（U1801）","処理":["JSON にして書く","保存できなくても黙って続ける（画面は動く）"],"引数":{"list":"定型文の配列"},"戻り値":"保存できたら true","副作用":"localStorage に書く"}
  function saveSnippets(list) {
    try {
      window.localStorage.setItem(SNIPPETS_KEY, JSON.stringify(list));
      return true;
    } catch (e) { return false; } // 容量超過・無効化は無視する（この画面の中では使える）
  }

  // {"責務":"一つの発言を表示する。発言ごとに「消す」ボタンを付ける（U1406）","処理":["発言を包む行の要素を作り、その中に発言の要素を置く","利用者の発言は textContent で入れる","返答は Markdown を安全な HTML にして入れる","「消す」ボタンを発言の下に付ける（送信中は押せない）"],"引数":{"role":"user か bot","text":"発言","index":"履歴の中の位置（ボタンが消す位置）"},"戻り値":"発言の要素（.msg。行の要素ではない）"}
  function renderMsg(role, text, index) {
    var row = document.createElement("div");
    row.className = "msg-row " + role;
    var side = role === "user" ? "flex-end" : "flex-start"; // 利用者は右、返答は左に寄せる（style.css を変えずに揃える）
    row.style.cssText = "display:flex;flex-direction:column;max-width:85%;align-self:" + side + ";align-items:" + side + ";";
    var div = document.createElement("div");
    div.className = "msg " + role;
    div.style.maxWidth = "100%"; // 幅の上限は行の 85% に任せる
    if (role === "bot") { div.innerHTML = window.OllMarkdown.render(text); } else { div.textContent = text; }
    row.appendChild(div);
    var del = document.createElement("button");
    del.type = "button";
    del.className = "secondary small msg-del";
    del.textContent = "消す";
    del.setAttribute("aria-label", "この発言を消す");
    del.disabled = busy;
    del.addEventListener("click", function () { removeAt(index); });
    row.appendChild(del);
    log.appendChild(row);
    log.scrollTop = log.scrollHeight;
    return div;
  }

  // {"責務":"発言を履歴と画面に足す","引数":{"role":"user か bot","text":"発言","kind":"image（画像の送信）か gen（画像の生成）。通常は省略"},"戻り値":"発言の要素","副作用":"履歴を保存する"}
  function add(role, text, kind) {
    history.push(kind ? { role: role, text: text, kind: kind } : { role: role, text: text });
    saveHistory();
    return renderMsg(role, text, history.length - 1);
  }

  // {"責務":"履歴から会話の画面を作り直す","副作用":"会話の表示を入れ替える"}
  function renderAll() {
    log.textContent = "";
    history.forEach(function (m, i) { renderMsg(m.role, m.text, i); });
    regen.disabled = !canRegen();
  }

  // {"責務":"一つの発言を履歴から消し、保存し直して画面を作り直す（U1406）。確認は挟まない","処理":["送信中は何もしない","withoutAt でその一件を外す","保存し直して画面を作り直す"],"引数":{"index":"消す発言の位置"},"副作用":"履歴の保存・画面の更新・状態欄の文を変える"}
  function removeAt(index) {
    if (busy) { return; }
    history = withoutAt(history, index);
    saveHistory();
    renderAll();
    status.textContent = "発言を消しました。";
  }

  // {"責務":"最後の利用者の発言を返す","戻り値":"発言の項目。無ければ null"}
  function lastUser() {
    for (var i = history.length - 1; i >= 0; i--) { if (history[i].role === "user") { return history[i]; } }
    return null;
  }

  var lastImageBody = null; // 最後に送った画像の説明の要求（再読込の後は無いので、その時は再生成できない）

  // {"責務":"最後の利用者の発言を、もう一度送る要求にする","戻り値":"{body, kind}。送り直せない時は null","補足":"画像の送信は、このページで送った画素が残っている時だけ"}
  function regenRequest() {
    var u = lastUser();
    if (!u) { return null; }
    if (u.kind === "image") { return lastImageBody ? { body: lastImageBody, kind: "image" } : null; }
    if (u.kind === "gen") { return { body: { kind: "image_generate", text: u.text }, kind: "gen" }; }
    return { body: { kind: "text", text: u.text }, kind: null };
  }

  // {"責務":"再生成できるかを返す","戻り値":"真偽"}
  function canRegen() { return !busy && regenRequest() !== null; }

  // {"責務":"送信中の表示と操作の可否を切り替える","引数":{"on":"送信中なら true"}}
  function setBusy(on) {
    busy = on;
    send.disabled = on;
    regen.disabled = !canRegen();
    clear.disabled = on;
    stop.hidden = !on;
    log.querySelectorAll(".msg-del").forEach(function (b) { b.disabled = on; }); // 送信中は一件消しも止める（U1406）
  }

  var resText = document.getElementById("resource-text");
  var hint = document.getElementById("resource-hint");
  var hintMsg = document.getElementById("resource-msg");
  var choices = document.getElementById("resource-choices");
  var LOW_BYTES = 2 * 1024 * 1024 * 1024; // これ未満なら少ないとみなす（2 GiB）

  // バイト数を GiB の文字列にする。取れない（null）時は「不明」
  function fmt(bytes) {
    return typeof bytes === "number" ? (bytes / 1073741824).toFixed(1) + " GiB" : "不明";
  }

  // アイドル監視の状態（U515）を表示用の文字にする。キーが無い従来の応答・null は何も足さない
  function idleText(m) {
    if (!m || typeof m !== "object") { return ""; }
    if (!m.running) { return " / アイドル監視: 停止中"; }
    var last = m.last && typeof m.last === "object" ? (m.last.run ? "走行可（" : "停止（") + String(m.last.reason) + "）" : "判定待ち";
    return " / アイドル監視: 動作中 " + last;
  }

  // 資源の表示を更新する。少ない時は小さいモデルの候補をボタンで出す（自動では切り替えない）
  function showResources(doc) {
    resText.textContent = "空き RAM: " + fmt(doc.ram_free_bytes) + " / 空き VRAM: " + fmt(doc.vram_free_bytes) + idleText(doc.idle_monitor);
    var low = (typeof doc.ram_free_bytes === "number" && doc.ram_free_bytes < LOW_BYTES) ||
      (typeof doc.vram_free_bytes === "number" && doc.vram_free_bytes < LOW_BYTES);
    var alts = Array.isArray(doc.alternatives) ? doc.alternatives : [];
    choices.textContent = "";
    if (!low || alts.length === 0) { hint.hidden = true; return; }
    hintMsg.textContent = "資源が少なくなっています。より小さいモデルに切り替えられます（選んだ時だけ切り替わります）。";
    alts.forEach(function (alt) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "secondary small";
      b.textContent = alt.id;
      b.title = alt.purpose || "";
      b.addEventListener("click", function () {
        model.value = alt.id;
        status.textContent = "モデルの候補を選びました: " + alt.id;
      });
      choices.appendChild(b);
    });
    hint.hidden = false;
  }

  // GET /resources を取って表示する。失敗しても画面は止めず「不明」と出す
  function refreshResources() {
    fetch("/resources").then(function (res) { return res.json(); }).then(showResources).catch(function () {
      showResources({ ram_free_bytes: null, vram_free_bytes: null, alternatives: [] });
    });
  }
  refreshResources();

  // {"責務":"401 の時に、トークンの入力欄を出す","処理":["入力欄を表示する","案内を一行出す"],"副作用":"入力欄の表示と状態欄の文を変える"}
  function askToken() {
    authNeeded = true;
    tokenBox.hidden = false;
    status.textContent = "認証が必要です。トークンを入力してください。";
    tokenInput.focus();
  }

  // {"責務":"POST /package の JSON 応答を取る","処理":["JSON を送る（トークンがあれば Authorization: Bearer を付ける）","401 なら入力欄を出して例外にする","応答の本文を読み、ok でなければ error を例外にする"],
  //  "引数":{"body":"送る辞書","signal":"AbortSignal"},"戻り値":"Promise（応答の辞書）","エラー":"通信の失敗・中止・HTTP の失敗は例外"}
  function post(body, signal) {
    var headers = { "Content-Type": "application/json" };
    if (token) { headers.Authorization = "Bearer " + token; }
    return fetch("/package", {
      method: "POST",
      headers: headers,
      body: JSON.stringify(body),
      signal: signal
    }).then(function (res) {
      return res.json().then(function (doc) { return { ok: res.ok, status: res.status, doc: doc }; });
    }).then(function (r) {
      if (r.status === 401) { askToken(); throw new Error("認証が必要です。トークンを入力してください"); }
      if (!r.ok) {
        var failure = new Error(r.doc.error || "エラーです");
        if (typeof r.doc.hint === "string") { failure.hint = r.doc.hint; } // 符号ごとの対処文（U950）
        throw failure;
      }
      authNeeded = false;
      tokenBox.hidden = true;
      return r.doc;
    });
  }

  // {"責務":"トークンを受け取り、メモリに置いて機能の取得をやり直す","処理":["入力欄の値を読み、欄を空にする","空なら何もしない","機能の取得をやり直す"],"副作用":"メモリのトークンを変える。保存はしない"}
  tokenBox.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var value = tokenInput.value.trim();
    tokenInput.value = "";
    if (!value) { return; }
    token = value;
    status.textContent = "トークンを設定しました。送り直してください。";
    loadCaps();
  });

  var capsPromise = null; // 機能の取得（モデルの切り替えと画像で共有する）。loadCaps で作り直す

  // {"責務":"capabilities を取り直し、モデルの切り替えと画像の機能の表示に使う","副作用":"capsPromise を作り、表示を更新する"}
  function loadCaps() {
    capsPromise = post({ kind: "capabilities" });
    initModels();
    capsPromise.then(function (caps) {
      applyImageCaps({
        image_describe: caps.image_describe === true, image_generate: caps.image_generate === true,
        image_channels: caps.image_channels, image_patch: caps.image_patch, image_size: caps.image_size
      });
    }).catch(function () { applyImageCaps(null); });
    capsPromise.then(applyResourceCaps).catch(function () { applyResourceCaps(null); }); // 資源の設定欄（U488・U490）
  }

  // {"責務":"モデルの切り替えを、配信が複数のモデルを持つ時だけ表示する","処理":["POST /package の capabilities を取る","models が 2 件以上の時だけ選択欄を出す","失敗した時は何も出さない"],"副作用":"選択欄の表示を変える"}
  function initModels() {
    capsPromise.then(function (caps) {
      var models = Array.isArray(caps.models) ? caps.models : [];
      modelSwitch.hidden = true;
      modelSelect.textContent = "";
      if (models.length < 2) { return; }
      models.forEach(function (m) {
        var o = document.createElement("option");
        o.value = m.id;
        o.textContent = m.id;
        modelSelect.appendChild(o);
      });
      modelSwitch.hidden = false;
    }).catch(function () { /* 機能が無い配信では表示しない */ });
  }

  // {"責務":"一回分の要求を送り、返答を表示する","処理":["fresh なら利用者の発言を履歴に足す","AbortController つきで POST する","onDoc で返答を表示する。中止された時は理由を出す"],
  //  "引数":{"body":"POST の本文","userText":"履歴に足す利用者の発言（fresh の時だけ）","kind":"履歴の kind（image・gen・null）","fresh":"新しい発言なら true（再生成は false）","onDoc":"応答の辞書を表示する関数","previewUrl":"送った画像の表示用 URL（省略可。fresh の時だけ利用者の発言の下に img で出す）"},
  //  "副作用":"通信・履歴の保存・画面の更新"}
  function exchange(body, userText, kind, fresh, onDoc, previewUrl) {
    if (fresh) {
      var userEl = add("user", userText, kind);
      if (previewUrl) { userEl.appendChild(sentImage(previewUrl)); log.scrollTop = log.scrollHeight; }
    }
    setBusy(true);
    showFailureHint(null);
    status.textContent = "送信中…（「停止」で止められます）";
    controller = new AbortController();
    if (!modelSwitch.hidden && modelSelect.value) { body.model = modelSelect.value; } // models が 2 件以上の時、選んだ model を付ける（U452）
    return post(body, controller.signal).then(function (doc) {
      onDoc(doc);
      refreshResources();
    }).catch(function (err) {
      status.textContent = err && err.name === "AbortError" ? "停止しました。" : "失敗しました: " + err.message;
      showFailureHint(err && err.hint); // 失敗の対処文（U950）
    }).then(function () {
      controller = null;
      setBusy(false);
      input.focus();
    });
  }

  // {"責務":"失敗の対処文を欄に出す・隠す（U950）。学習画面の showHint（U542）と同じ規則","引数":{"text":"対処文。文字列でなければ空として隠す"},"戻り値":"なし","副作用":"chat-hint 欄の表示を変える（textContent で入れる）"}
  function showFailureHint(text) {
    var el = document.getElementById("chat-hint");
    if (!el) { return; }
    el.textContent = typeof text === "string" ? text : "";
    el.hidden = !el.textContent;
  }

  // {"責務":"会話の返答（text）を表示し、速さを状態欄に出す","引数":{"doc":"応答の辞書"},"副作用":"履歴と画面に返答を足す"}
  function showText(doc) {
    add("bot", doc.text !== undefined ? String(doc.text) : JSON.stringify(doc));
    var tps = doc.tokens_per_second;
    var speed = typeof tps === "number" ? "速さ: " + tps.toFixed(1) + " トークン/秒" : "速さ: 不明";
    status.textContent = (model.value ? "モデル: " + model.value + " / " : "") + speed + tokenNote(doc);
  }

  // {"責務":"返答のトークン数の表示文を作る（U555）","処理":"token_source が tokenizer の時だけ実測、それ以外（無い・fallback）は「概算」と付ける","引数":{"doc":"応答の辞書"},"戻り値":"表示文字列（tokens が数でなければ空）"}
  function tokenNote(doc) {
    if (typeof doc.tokens !== "number") { return ""; }
    var real = doc.token_source === "tokenizer";
    return " / トークン数: " + doc.tokens + (real ? "" : "（概算・トークナイザー未使用）");
  }

  // {"責務":"種類に合わせて返答を表示する関数を返す","引数":{"kind":"image・gen・null"},"戻り値":"関数"}
  function shower(kind) {
    return kind === "gen" ? showGenerated : (kind === "image" ? showDescription : showText);
  }

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var text = input.value.trim();
    if (!text || busy) { return; }
    input.value = "";
    exchange({ kind: "text", text: text }, text, null, true, showText);
  });

  stop.addEventListener("click", function () { if (controller) { controller.abort(); } });

  // 再生成: 最後の返答を履歴と画面から外し、最後の利用者の発言をもう一度送る
  regen.addEventListener("click", function () {
    var req = regenRequest();
    if (!req || busy) { return; }
    if (history.length && history[history.length - 1].role === "bot") { history.pop(); saveHistory(); renderAll(); }
    exchange(req.body, null, req.kind, false, shower(req.kind));
  });

  // 「履歴を消す」: 件数を示して確認し、了承された時だけ空にして保存し直す（U1406）
  clear.addEventListener("click", function () {
    var n = history.length;
    if (n === 0) { status.textContent = "消す履歴はありません。"; return; }
    if (!window.confirm("会話 " + n + " 件を消します。よろしいですか")) { return; }
    history = [];
    saveHistory();
    renderAll();
    status.textContent = "履歴を消しました。";
  });

  // ---- 定型文（U1801）。入力欄の近くに置き、名前で保存・呼び出し・削除する。文は textContent で出す ----
  var snippetName = document.getElementById("snippet-name");
  var snippetSave = document.getElementById("snippet-save");
  var snippetList = document.getElementById("snippet-list");
  var snippetStatus = document.getElementById("snippet-status");
  var snippets = loadSnippets(); // [{name, text}]

  // {"責務":"定型文の一覧を画面に描き直す。名前のボタンで入力欄へ入れ、「消す」で一件消す（U1801）","処理":["一覧の中身を空にする","各定型文について、名前のボタンと「消す」ボタンを作る","文は textContent で入れる（HTML として解釈しない）"],"副作用":"定型文の一覧の画面を変える"}
  function renderSnippets() {
    snippetList.textContent = "";
    if (snippets.length === 0) {
      var empty = document.createElement("span");
      empty.className = "status";
      empty.textContent = "定型文はまだありません。";
      snippetList.appendChild(empty);
      return;
    }
    snippets.forEach(function (s) {
      var row = document.createElement("span");
      row.className = "snippet-row";
      var use = document.createElement("button");
      use.type = "button";
      use.className = "secondary small";
      use.textContent = s.name;
      use.title = s.text; // 押すと入力欄へ入る。本文は title（重ねて出る説明）で見られる
      use.addEventListener("click", function () {
        input.value = s.text;
        input.focus();
        snippetStatus.textContent = "定型文「" + s.name + "」を入力欄に入れました。";
      });
      var del = document.createElement("button");
      del.type = "button";
      del.className = "secondary small";
      del.textContent = "消す";
      del.setAttribute("aria-label", "定型文「" + s.name + "」を消す");
      del.addEventListener("click", function () { deleteSnippet(s.name); });
      row.appendChild(use);
      row.appendChild(del);
      snippetList.appendChild(row);
    });
  }

  // {"責務":"名前の定型文を一覧から消し、保存し直して描き直す（U1801）","処理":["removeSnippet で一件外す","保存し直す（保存できなければ、その旨を出す）","一覧を描き直す"],"引数":{"name":"消す定型文の名前"},"副作用":"定型文の一覧・保存・状態欄を変える"}
  function deleteSnippet(name) {
    snippets = removeSnippet(snippets, name);
    var ok = saveSnippets(snippets);
    renderSnippets();
    snippetStatus.textContent = ok ? "定型文「" + name + "」を消しました。" : "定型文を消しましたが、この端末には保存できませんでした。";
  }

  // 「保存」: 入力欄の文を、名前を付けて定型文にする。拒否の理由は状態欄に出す（U1801）
  snippetSave.addEventListener("click", function () {
    var r = addSnippet(snippets, snippetName.value, input.value);
    if (r.error) { snippetStatus.textContent = r.error; return; }
    snippets = r.list;
    var ok = saveSnippets(snippets);
    renderSnippets();
    snippetName.value = "";
    snippetStatus.textContent = ok ? "定型文を保存しました。" : "定型文を保存しましたが、この端末には保存できませんでした。画面では使えます。";
  });

  renderSnippets();

  // ---- 画像（U395）。画像の機能は capabilities で使える時だけ表示する ----
  var imageBar = document.getElementById("image-bar");
  var imageNote = document.getElementById("image-note");
  var fileInput = document.getElementById("image-file");
  var pickBtn = document.getElementById("image-pick");
  var genBtn = document.getElementById("image-gen");
  var DEFAULT_IMAGE_SIDE = 32; // 画像を送る時の既定の一辺（画素）。patch の倍数で、本文の上限（64 KiB）に収まる大きさ
  var imageSide = DEFAULT_IMAGE_SIDE; // 画像を送る時の一辺。capabilities の image_size があればそれに合わせる（U454）
  var MAX_IMAGE_FILE = 10 * 1024 * 1024; // 読み込む画像ファイルの上限（バイト）
  var imageCaps = { image_describe: false, image_generate: false, image_channels: 1, image_patch: 4 };

  // {"責務":"capabilities の image_size から、画像を送る時の一辺（画素）を決める","処理":["image_size が 1〜256 の整数で、image_patch の倍数の時はそれを使う","それ以外（無い・不正・null）は既定の 32 にする"],"引数":{"caps":"capabilities の辞書（null 可）"},"戻り値":"一辺（画素）"}
  function sideOf(caps) {
    var s = caps ? caps.image_size : undefined;
    var patch = caps && typeof caps.image_patch === "number" && caps.image_patch > 0 ? caps.image_patch : 1;
    var ok = typeof s === "number" && s % 1 === 0 && s > 0 && s <= 256 && s % patch === 0;
    return ok ? s : DEFAULT_IMAGE_SIDE;
  }

  // {"責務":"画像の機能の表示を、使える機能だけにする","処理":["使えるボタンだけを出す","使えない機能があれば、理由を一行出す"],"引数":{"caps":"capabilities の辞書。null なら配信が画像に対応していない"},"副作用":"画像の操作欄の表示を変える"}
  function applyImageCaps(caps) {
    imageCaps = caps || imageCaps;
    imageSide = sideOf(caps);
    pickBtn.hidden = !(caps && caps.image_describe);
    genBtn.hidden = !(caps && caps.image_generate);
    var reason = "";
    if (!caps && authNeeded) { reason = "画像の機能は、トークンを入れると使えます。"; }
    else if (!caps) { reason = "画像の機能は使えません: この配信は画像に対応していません。"; }
    else if (!caps.image_describe && !caps.image_generate) { reason = "画像の機能は使えません: モデルのパッケージに画像の役割がありません。"; }
    else if (!caps.image_describe) { reason = "画像の送信は使えません: 画像説明（img2txt）の役割がありません。"; }
    else if (!caps.image_generate) { reason = "画像の生成は使えません: 画像生成（txt2img）の役割がありません。"; }
    imageNote.textContent = reason;
    imageBar.hidden = pickBtn.hidden && genBtn.hidden && reason === "";
  }

  // {"責務":"画像ファイルを縮小し、POST できる画素の配列にする","処理":["ビットマップに読み、imageSide 四方の canvas に白地へ描く","channels が 3 なら H×W×3、1 なら H×W の濃淡にする"],
  //  "引数":{"file":"File","channels":"1 か 3"},"戻り値":"Promise（画素の配列）","エラー":"画像として読めない時は例外"}
  function imagePixels(file, channels) {
    return createImageBitmap(file).then(function (bmp) {
      var side = imageSide;
      var c = document.createElement("canvas");
      c.width = side; c.height = side;
      var ctx = c.getContext("2d");
      ctx.fillStyle = "#fff";
      ctx.fillRect(0, 0, side, side);
      ctx.drawImage(bmp, 0, 0, side, side);
      var d = ctx.getImageData(0, 0, side, side).data;
      var rows = [];
      for (var y = 0; y < side; y++) {
        var row = [];
        for (var x = 0; x < side; x++) {
          var k = (y * side + x) * 4;
          row.push(channels === 3 ? [d[k], d[k + 1], d[k + 2]] : Math.round(0.299 * d[k] + 0.587 * d[k + 1] + 0.114 * d[k + 2]));
        }
        rows.push(row);
      }
      return rows;
    });
  }

  // {"責務":"PGM（P2）・PPM（P3）の文字列を canvas にする","処理":["空白で区切って読み、形と画素数を確かめる","maxval で 0〜255 に直して ImageData に入れる"],
  //  "引数":{"pgm":"P2 か P3 の文字列"},"戻り値":"canvas。読めない時は null","補足":"画素数は 256×256 まで"}
  function pgmCanvas(pgm) {
    var t = String(pgm).split(/\s+/).filter(Boolean);
    var color = t[0] === "P3";
    var w = parseInt(t[1], 10), h = parseInt(t[2], 10), max = parseInt(t[3], 10);
    if ((t[0] !== "P2" && !color) || !(w > 0 && h > 0 && max > 0) || w > 256 || h > 256) { return null; }
    var per = color ? 3 : 1;
    if (t.length < 4 + w * h * per) { return null; }
    var c = document.createElement("canvas");
    c.width = w; c.height = h;
    var img = c.getContext("2d").createImageData(w, h);
    for (var i = 0; i < w * h; i++) {
      var v = function (j) { return Math.max(0, Math.min(255, Math.round(parseInt(t[4 + i * per + j], 10) * 255 / max))) || 0; };
      img.data[i * 4] = v(0);
      img.data[i * 4 + 1] = color ? v(1) : v(0);
      img.data[i * 4 + 2] = color ? v(2) : v(0);
      img.data[i * 4 + 3] = 255;
    }
    c.getContext("2d").putImageData(img, 0, 0);
    c.style.width = Math.max(1, Math.floor(256 / Math.max(w, h))) * Math.max(w, h) + "px";
    c.setAttribute("role", "img");
    return c;
  }

  // {"責務":"送った画像を表示する img を作る","引数":{"url":"画像の URL（blob）"},"戻り値":"img 要素","補足":"大きさは CSS（.msg img）で画面幅に収める。画像は履歴に保存しない"}
  function sentImage(url) {
    var im = document.createElement("img");
    im.src = url;
    im.alt = "送った画像";
    return im;
  }

  // {"責務":"画像の説明（image_describe の応答）を表示する","引数":{"doc":"応答の辞書"},"副作用":"履歴と画面に説明を足す"}
  function showDescription(doc) {
    add("bot", "画像の説明: " + String(doc.text !== undefined ? doc.text : ""));
    status.textContent = "画像を説明しました。";
  }

  // {"責務":"生成した画像（image_generate の応答）を表示する","処理":["指示文を履歴に足し、画面では指示文の下に画像を出す","画像は履歴に保存しない（再表示では指示文だけ）"],"引数":{"doc":"prompt と pgm を持つ応答の辞書"},"副作用":"履歴と画面に足す"}
  function showGenerated(doc) {
    var el = add("bot", "画像の指示文: " + String(doc.prompt || ""));
    var c = pgmCanvas(doc.pgm);
    if (c) { c.setAttribute("aria-label", "生成した画像"); el.appendChild(c); log.scrollTop = log.scrollHeight; }
    status.textContent = c ? "画像を生成しました。" : "画像の形式を読めませんでした。";
  }

  pickBtn.addEventListener("click", function () { if (!busy) { fileInput.click(); } });
  fileInput.addEventListener("change", function () {
    var file = fileInput.files && fileInput.files[0];
    fileInput.value = "";
    if (!file || busy) { return; }
    if (!/^image\//.test(file.type) || file.size > MAX_IMAGE_FILE) {
      status.textContent = "画像ファイル（10 MB 以下）を選んでください。";
      return;
    }
    imagePixels(file, imageCaps.image_channels === 3 ? 3 : 1).then(function (pixels) {
      lastImageBody = { kind: "image_describe", pixels: pixels };
      return exchange(lastImageBody, "（画像を送りました: " + file.name.slice(0, 60) + "）", "image", true, showDescription, URL.createObjectURL(file));
    }).catch(function () { status.textContent = "画像を読めませんでした。"; });
  });

  // 画像の生成: 入力欄の文を会話モデルが指示文にし、その文で画像を作る
  genBtn.addEventListener("click", function () {
    var text = input.value.trim();
    if (busy) { return; }
    if (!text) { status.textContent = "作りたい画像の内容を入力欄に書いてください。"; input.focus(); return; }
    input.value = "";
    exchange({ kind: "image_generate", text: text }, text, "gen", true, showGenerated);
  });

  // ---- 資源の設定（U488）。値は gui/chat の既定で、resource_modes.DEFAULTS（serve_mode 等）と同じ。チャットの送信には含めない ----
  var RESOURCE_DEFAULTS = {"serve_mode": "limited", "busy_nice": 0, "busy_threads": 0, "idle_nice": 10, "idle_threads": 1, "yield_when_gpu_busy": false, "gpu_busy_min_mb": 256};
  var RESOURCE_RANGES = { busy_nice: [0, 19], busy_threads: [0, 1024], idle_nice: [0, 19], idle_threads: [1, 1024], gpu_busy_min_mb: [1, 1048576] };
  var RESOURCE_FIELDS = { serve_mode: "rs-serve-mode", busy_nice: "rs-busy-nice", busy_threads: "rs-busy-threads", idle_nice: "rs-idle-nice", idle_threads: "rs-idle-threads", yield_when_gpu_busy: "rs-yield", gpu_busy_min_mb: "rs-gpu-mb" };
  var RESOURCE_LABELS = { serve_mode: "serve_mode", busy_nice: "busy_nice", busy_threads: "busy_threads", idle_nice: "idle_nice", idle_threads: "idle_threads", yield_when_gpu_busy: "yield_when_gpu_busy", gpu_busy_min_mb: "gpu_busy_min_mb" };
  var settingsBox = document.getElementById("settings");
  var settingsRef = document.getElementById("settings-ref");
  var settingsError = document.getElementById("settings-error");
  var settingsJson = document.getElementById("settings-json");
  var resState = Object.assign({}, RESOURCE_DEFAULTS); // 検査を通った値だけを持つ（送らない。起動時の設定の表示に使う）

  // {"責務":"資源の設定の一つの値を検査する","処理":["serve_mode は limited か full の語だけ","yield_when_gpu_busy は真偽の値だけ","数の項目は、整数の文字列で範囲内だけ（小数・空・範囲外は拒否）"],
  //  "引数":{"key":"設定名","raw":"入力欄の値（チェック欄は真偽）"},"戻り値":{"ok":"検査を通ったか","value":"検査した値（ok の時だけ意味がある）"}}
  function checkResource(key, raw) {
    if (key === "serve_mode") { return { ok: raw === "limited" || raw === "full", value: raw }; }
    if (key === "yield_when_gpu_busy") { return { ok: typeof raw === "boolean", value: raw }; }
    var s = String(raw).trim();
    if (!/^-?\d+$/.test(s)) { return { ok: false, value: null }; }
    var n = Number(s);
    var r = RESOURCE_RANGES[key];
    return { ok: n >= r[0] && n <= r[1], value: n };
  }

  // {"責務":"設定欄の全項目を検査し、通った値だけを状態に入れて表示を更新する","処理":["各項目を checkResource で検査する","誤りの項目は aria-invalid を付け、状態には入れない（直前の正しい値を保つ）","起動時の設定の JSON を、状態の値だけで作り直す"],
  //  "副作用":"設定欄の aria-invalid・状態欄・JSON の表示を変える"}
  function syncResources() {
    var msgs = [];
    Object.keys(RESOURCE_FIELDS).forEach(function (key) {
      var el = document.getElementById(RESOURCE_FIELDS[key]);
      var c = checkResource(key, el.type === "checkbox" ? el.checked : el.value);
      if (c.ok) { resState[key] = c.value; el.removeAttribute("aria-invalid"); }
      else { el.setAttribute("aria-invalid", "true"); msgs.push(RESOURCE_LABELS[key] + " の値が正しくありません"); }
    });
    settingsError.textContent = msgs.length ? msgs.join(" / ") + "（表示は直前の正しい値です）" : "";
    settingsJson.textContent = JSON.stringify(resState, null, 2);
  }

  // {"責務":"既定の値を設定欄に入れる（HTML の値に頼らず、既定を一か所にする）","副作用":"設定欄の値を変える"}
  function fillResourceDefaults() {
    Object.keys(RESOURCE_FIELDS).forEach(function (key) {
      var el = document.getElementById(RESOURCE_FIELDS[key]);
      if (el.type === "checkbox") { el.checked = RESOURCE_DEFAULTS[key]; } else { el.value = String(RESOURCE_DEFAULTS[key]); }
    });
  }

  // {"責務":"capabilities に resource_modes があれば資源の設定欄を出す。無い従来の配信では隠す（U490）","処理":["resource_modes が辞書の時だけ欄を出し、目安の文を出す","無い・取れなかった時は欄を隠す（従来の画面と同じ）"],
  //  "引数":{"caps":"capabilities の辞書（null 可）"},"副作用":"設定欄の表示と目安の文を変える"}
  function applyResourceCaps(caps) {
    var rm = caps && caps.resource_modes && typeof caps.resource_modes === "object" ? caps.resource_modes : null;
    settingsBox.hidden = rm === null;
    if (rm) { settingsRef.textContent = "この機の目安: 空き RAM " + fmt(rm.ram_free_bytes) + " / 空き VRAM " + fmt(rm.vram_free_bytes); }
  }

  // {"責務":"検査を通った資源の設定を POST /ops/resource_set で走行中の配信へ送り、結果を状態欄に出す（U712）","処理":["誤りの欄がある時は送らない","トークンがあれば Bearer を付ける","401 は入力欄を出す。404 は起動時に資源の設定が無い配信として案内する","成功時は適用できなかった内容（warnings）を添える"],
  //  "副作用":"通信・表示。値は保存しない（resource_modes の update が実際の反映を行う）"}
  function applyResources() {
    var out = document.getElementById("rs-apply-status");
    if (settingsError.textContent) { out.textContent = "正しくない値があるため、反映しません。"; return; }
    var headers = { "Content-Type": "application/json" };
    if (token) { headers.Authorization = "Bearer " + token; }
    out.textContent = "反映しています…";
    fetch("/ops/resource_set", { method: "POST", headers: headers, body: JSON.stringify(resState) }).then(function (res) {
      return res.json().catch(function () { return {}; }).then(function (doc) {
        if (res.status === 401) { askToken(); out.textContent = "認証が必要です。"; return; }
        if (res.status === 404) { out.textContent = "この配信は、起動時に資源の設定が無いため、走行中は変えられません。下の JSON を起動時の設定に入れてください。"; return; }
        if (!res.ok) { out.textContent = "反映できません: " + (doc.error || res.status); return; }
        var w = Array.isArray(doc.warnings) && doc.warnings.length ? "（" + doc.warnings.join(" / ") + "）" : "";
        out.textContent = "反映しました。" + w;
      });
    }).catch(function () { out.textContent = "接続できないため、反映できませんでした。"; });
  }
  document.getElementById("rs-apply").addEventListener("click", applyResources);

  Object.keys(RESOURCE_FIELDS).forEach(function (key) {
    var el = document.getElementById(RESOURCE_FIELDS[key]);
    el.addEventListener("input", syncResources);
    el.addEventListener("change", syncResources);
  });
  fillResourceDefaults();
  syncResources();

  loadCaps();

  history = loadHistory();
  renderAll();

  // 試験（tools/gui）から純粋な関数を取り出すための口。ブラウザでは module が無いので何もしない
  if (typeof module !== "undefined" && module.exports) {
    module.exports = { withoutAt: withoutAt, parseSnippets: parseSnippets, addSnippet: addSnippet, removeSnippet: removeSnippet };
  }
})();
