// チャット画面。送信のたびに POST /package へ {"kind":"text","text":...} を送り、返答を表示する。
// 通信は同じ origin の /package（と /resources・/v1/models（予算の値の取得）。補助の二つは /ops/<名前>）だけ。会話履歴は localStorage に保存する（件数の上限あり）。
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
    updateBudget();
  }

  var contextBudgetTokens = null; // 配信の文脈の予算（GET /v1/models の context_budget_tokens）。取れない・無い時は null（画面の既定を使う）

  // {"責務":"会話の文脈の予算の目安を、欄の下の一行に出す（G11）。送るのは一回の文なので、配信の文脈の刈り込みと同じ規則の目安である","処理":["予算の純粋な関数（OLLContextBudget）が無ければ何もしない","配信の予算を resolveBudget で上限にする（無ければ画面の既定）","発言を文字の列にして contextUsage で残る範囲を求める","describeBudget の文を textContent で出す"],"副作用":"文脈の予算の欄の文を変える","エラー":"引数の検査で誤りが出た時は、欄に理由を出して何もしない"}
  function updateBudget() {
    var el = document.getElementById("context-budget");
    var api = window.OLLContextBudget;
    if (!el || !api) { return; }
    try {
      var usage = api.contextUsage(history, api.resolveBudget(contextBudgetTokens));
      el.textContent = api.describeBudget(usage);
    } catch (e) {
      el.textContent = "文脈の予算を計算できませんでした: " + e.message;
    }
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

  // {"責務":"一つの発言を表示する。発言ごとに「コピー」（W45）と「消す」（U1406）のボタンを付ける","処理":["発言を包む行の要素を作り、その中に発言の要素を置く","利用者の発言は textContent で入れる","返答は Markdown を安全な HTML にして入れる","「コピー」ボタンで本文をクリップボードに入れる（HTML は入れない）","「消す」ボタンを発言の下に付ける（送信中は押せない）"],"引数":{"role":"user か bot","text":"発言","index":"履歴の中の位置（ボタンが消す位置）"},"戻り値":"発言の要素（.msg。行の要素ではない）"}
  // {"責務":"履歴の一件を画面の一行として描く（返答は Markdown で、利用者の文は文字として出す）","処理":["行と本文の枠を作る","返答は Markdown 警告を分けて本文だけを描き、注記（警告・注記の位置）を本文の下に小さく足す（W15）","操作の部品（読み上げ・コピー・消す）を付ける"],"引数":{"role":"user または bot","text":"発言の文","index":"履歴の位置","positions":"注記の位置の列 [{term, position}]（無ければ省く）"},"戻り値":"作った行の要素","副作用":"画面の行を一つ足す","エラー":"なし"}
  function renderMsg(role, text, index, positions) {
    var row = document.createElement("div");
    row.className = "msg-row " + role;
    var side = role === "user" ? "flex-end" : "flex-start"; // 利用者は右、返答は左に寄せる（style.css を変えずに揃える）
    row.style.cssText = "display:flex;flex-direction:column;max-width:85%;align-self:" + side + ";align-items:" + side + ";";
    var div = document.createElement("div");
    div.className = "msg " + role;
    div.style.maxWidth = "100%"; // 幅の上限は行の 85% に任せる
    // 返答は Markdown 警告を本文から分け、本文は変えずに警告と注記の位置を本文の下に小さく出す（W15）
    var notes = role === "bot" ? window.OllResponseNotes.buildResponseNotes(text, positions) : null;
    if (role === "bot") { div.innerHTML = window.OllMarkdown.render(notes.body); } else { div.textContent = text; }
    row.appendChild(div);
    if (notes && notes.lines.length) {
      var noteBox = document.createElement("div");
      noteBox.className = "msg-notes";
      noteBox.style.cssText = "font-size:0.8em;opacity:0.75;max-width:100%;margin-top:4px;";
      notes.lines.forEach(function (line) {
        var p = document.createElement("div");
        p.textContent = line; // 注記は文字として入れる（HTML として解釈しない）
        noteBox.appendChild(p);
      });
      row.appendChild(noteBox);
    }
    if (role === "bot") { appendSpeech(row, text); } // 返答には読み上げと停止を付ける（U1917）。対応しない環境では何も足さない
    var copy = document.createElement("button");
    copy.type = "button";
    copy.className = "secondary small msg-copy";
    copy.textContent = "コピー";
    copy.setAttribute("aria-label", "この発言をコピーする");
    copy.addEventListener("click", function () {
      // 本文の文字列をそのまま渡す（HTML にはしない）。結果はボタンの文字に出す
      var body = window.OllCopyText.copyTextFor(text);
      window.OllCopyText.writeClipboard(body, navigator.clipboard).then(function (ok) {
        copy.textContent = ok ? "コピーしました" : "コピーできません";
        setTimeout(function () { copy.textContent = "コピー"; }, 1500);
      });
    });
    row.appendChild(copy);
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
    history.forEach(function (m, i) { renderMsg(m.role, m.text, i, m.positions); }); // 注記の位置は履歴の項目があれば使う（W15）
    regen.disabled = !canRegen();
    updateBudget();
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

  var altSelect = document.getElementById("alt-count"); // 返答の案の数（U2010）

  // {"責務":"画面で選んだ案の数を返す（1〜3。選べない時は 1）","戻り値":"整数"}
  function altCountNow() {
    var n = altSelect ? parseInt(altSelect.value, 10) : 1;
    return altBodyCount(n);
  }

  var lastImageBody = null; // 最後に送った画像の説明の要求（再読込の後は無いので、その時は再生成できない）

  // {"責務":"最後の利用者の発言を、もう一度送る要求にする","戻り値":"{body, kind}。送り直せない時は null","補足":"画像の送信は、このページで送った画素が残っている時だけ"}
  function regenRequest() {
    var u = lastUser();
    if (!u) { return null; }
    if (u.kind === "image") { return lastImageBody ? { body: lastImageBody, kind: "image" } : null; }
    if (u.kind === "gen") { return { body: { kind: "image_generate", text: u.text }, kind: "gen" }; }
    return { body: altBody(u.text, altCountNow()), kind: null };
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

  // {"責務":"POST /package の応答を取る。段階応答（NDJSON）なら一片ごとに onPiece へ本文の全体を渡す（Z102）","処理":["JSON を送る（トークンがあれば Authorization: Bearer を付ける）","NDJSON の応答なら readPieces で行を読み、最後の done の辞書を返す","それ以外は応答の本文を JSON として読む","401 なら入力欄を出して例外にする。ok でなければ error を例外にする"],"引数":{"body":"送る辞書","signal":"AbortSignal","onPiece":"(全文)=>なし。段階応答の時だけ使う（省略可）"},"戻り値":"Promise（応答の辞書）","エラー":"通信の失敗・中止・HTTP の失敗は例外。中止の時は onPiece で渡し済みの本文が画面に残る"}
  function post(body, signal, onPiece) {
    var headers = { "Content-Type": "application/json" };
    if (token) { headers.Authorization = "Bearer " + token; }
    return fetch("/package", {
      method: "POST",
      headers: headers,
      body: JSON.stringify(body),
      signal: signal
    }).then(function (res) {
      var ctype = res.headers.get("Content-Type") || "";
      if (res.ok && onPiece && ctype.indexOf("application/x-ndjson") === 0 && res.body && res.body.getReader) {
        return readPieces(res.body.getReader(), onPiece).then(function (doc) { return { ok: true, status: res.status, doc: doc }; });
      }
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

  // {"責務":"段階応答の NDJSON を一行ずつ読み、text の行で本文を伸ばして onPiece へ渡す（Z102）","処理":["チャンクを UTF-8 として読み、改行で行に切る（途中の行は次のチャンクへ回す）","text の行は本文に足して全文を onPiece へ渡す","done の行で読み終え、本文と done の数を辞書にして返す","done の無いまま終わったら途中で切れたとして例外にする（それまでの本文は onPiece で渡し済み）"],"引数":{"reader":"ReadableStream のリーダー","onPiece":"(全文)=>なし"},"戻り値":"Promise（{text, done:true, pieces}）","エラー":"done が無いまま切れた時・行の形が違う時は例外。中止（AbortError）はそのまま伝える"}
  function readPieces(reader, onPiece) {
    var dec = new TextDecoder();
    var buf = "";
    var full = "";
    var finished = false;
    var doneCount = 0;
    // {"責務":"一行を読み、text なら本文を伸ばし、done なら完了を記録する","引数":{"line":"NDJSON の一行"},"副作用":"full・finished・doneCount を変え、onPiece を呼ぶ","エラー":"JSON として読めない行は例外"}
    function handle(line) {
      if (!line.trim()) { return; }
      var item;
      try { item = JSON.parse(line); } catch (e) { throw new Error("段階応答の形が正しくありません"); }
      if (typeof item.error === "string") { throw new Error(item.error); }
      if (typeof item.text === "string") { full += item.text; onPiece(full); return; }
      if (item.done === true) { finished = true; doneCount = typeof item.pieces === "number" ? item.pieces : 0; }
    }
    // {"責務":"読み込みを一片ずつ進める","戻り値":"Promise（完了の時に {text, done:true, pieces}）","副作用":"buf と本文を変える"}
    function pump() {
      return reader.read().then(function (chunk) {
        if (chunk.done) {
          buf += dec.decode();
          if (buf) { handle(buf); buf = ""; }
          if (!finished) { throw new Error("応答が途中で切れました"); }
          return { text: full, done: true, pieces: doneCount };
        }
        buf += dec.decode(chunk.value, { stream: true });
        var lines = buf.split("\n");
        buf = lines.pop();
        lines.forEach(handle);
        return pump();
      });
    }
    return pump();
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

  // {"責務":"一回分の要求を送り、返答を表示する。段階応答は届いた本文を都度画面と履歴に出し、停止しても残す（Z102）","処理":["fresh なら利用者の発言を履歴に足す","AbortController つきで POST する。stream の時は一片ごとに本文を画面と履歴へ反映する","段階応答で本文が出ていれば、完了の表示だけ出す。出ていなければ onDoc で返答を表示する","中止された時は理由を出す（届いた本文は消さない）。段階応答の時は画面を作り直して保存する"],"引数":{"body":"POST の本文","userText":"履歴に足す利用者の発言（fresh の時だけ）","kind":"履歴の kind（image・gen・null）","fresh":"新しい発言なら true（再生成は false）","onDoc":"応答の辞書を表示する関数","previewUrl":"送った画像の表示用 URL（省略可。fresh の時だけ利用者の発言の下に img で出す）"},"副作用":"通信・履歴の保存・画面の更新"}
  function exchange(body, userText, kind, fresh, onDoc, previewUrl) {
    if (fresh) {
      var userEl = add("user", userText, kind);
      if (previewUrl) { userEl.appendChild(imageWithAnnotations(previewUrl)); log.scrollTop = log.scrollHeight; }
    }
    setBusy(true);
    showFailureHint(null);
    status.textContent = "送信中…（「停止」で止められます）";
    controller = new AbortController();
    if (!modelSwitch.hidden && modelSelect.value) { body.model = modelSelect.value; } // models が 2 件以上の時、選んだ model を付ける（U452）
    var live = body.stream === true ? { el: null, idx: -1 } : null; // 段階応答の表示の状態（本文が届いた時に一件を作る）
    var onPiece = live ? function (full) { showLive(live, full); } : null;
    return post(body, controller.signal, onPiece).then(function (doc) {
      if (live && live.el) { status.textContent = "段階応答が完了しました。"; } else { onDoc(doc); }
      refreshResources();

  // GET /v1/models から文脈の予算の値を取り、予算の表示を更新する。取れなければ画面の既定のまま（失敗は無視）
  fetch("/v1/models").then(function (res) { return res.json(); }).then(function (doc) {
    contextBudgetTokens = doc && doc.context_budget_tokens !== undefined ? doc.context_budget_tokens : null;
    updateBudget();
  }).catch(function () { updateBudget(); });
  }).catch(function (err) {
      status.textContent = err && err.name === "AbortError" ? "停止しました。" : "失敗しました: " + err.message;
      showFailureHint(err && err.hint); // 失敗の対処文（U950）
    }).then(function () {
      controller = null;
      setBusy(false);
      if (live && live.el) { saveHistory(); renderAll(); } // 操作の部品（コピー・消す）を本文の全文で作り直す
      input.focus();
    });
  }

  // {"責務":"段階応答の届いた本文を、返答の一件として画面と履歴に出す（Z102）","処理":["まだ一件が無ければ bot の発言を足す（履歴にも入る）","一件があれば、履歴の本文と画面の表示を全文に置き換える","表示は末尾へ送る"],"引数":{"live":"表示の状態。el（画面の要素）と idx（履歴の位置）を持つ","full":"ここまでに届いた本文の全文"},"副作用":"履歴・画面を変える（保存はしない。完了か中止の時にまとめて保存する）"}
  function showLive(live, full) {
    if (!live.el) {
      live.el = add("bot", full);
      live.idx = history.length - 1;
    } else {
      history[live.idx].text = full;
      live.el.innerHTML = window.OllMarkdown.render(full);
    }
    log.scrollTop = log.scrollHeight;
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
    var list = altList(doc);
    var el = add("bot", list ? list[0] : (doc.text !== undefined ? String(doc.text) : JSON.stringify(doc)));
    if (list) { addAltSwitch(el, list, history.length - 1); } // 案が二つ以上なら、案を切り替えるボタンを付ける（U2010）
    var tps = doc.tokens_per_second;
    var speed = typeof tps === "number" ? "速さ: " + tps.toFixed(1) + " トークン/秒" : "速さ: 不明";
    status.textContent = (model.value ? "モデル: " + model.value + " / " : "") + speed + tokenNote(doc);
  }

  // {"責務":"返答の案の切替ボタンを発言の下に付ける（U2010）","処理":["案ごとにボタンを作り、押すと発言の表示と履歴の文を入れ替える","押した案の印（aria-pressed）を付け替える","先頭の案を初めの表示にする"],"引数":{"el":"返答の本文の要素（add の戻り値）","list":"案の文の一覧（二つ以上）","index":"履歴の中の位置"},"副作用":"画面に切替ボタンを足し、押されると履歴を保存する"}
  function addAltSwitch(el, list, index) {
    var row = el.parentNode;
    var bar = document.createElement("div");
    bar.className = "alt-switch";
    bar.setAttribute("role", "group");
    bar.setAttribute("aria-label", "案の切替");
    var buttons = [];
    list.forEach(function (text, i) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "secondary small alt-btn";
      b.textContent = "案 " + (i + 1);
      b.setAttribute("aria-pressed", i === 0 ? "true" : "false");
      b.addEventListener("click", function () {
        el.innerHTML = window.OllMarkdown.render(text);
        if (history[index]) { history[index].text = text; saveHistory(); }
        buttons.forEach(function (o, j) { o.setAttribute("aria-pressed", j === i ? "true" : "false"); });
      });
      buttons.push(b);
      bar.appendChild(b);
    });
    row.insertBefore(bar, el.nextSibling);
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
    saveDraft(""); // 送信したので下書きは消す（U2006）
    exchange(altBody(text, altCountNow()), text, null, true, showText);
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

  // {"責務":"現在の会話を JSON のファイルとして端末に保存する（U3906）。通信はしない","処理":["history の発言を role と content の辞書に写す","OLLChatSave.conversationToJson で JSON の文字列にする","Blob を作り、object URL を a 要素の href にして click する（download は conversation.json）","object URL を後で解放する"],"引数":{},"戻り値":"なし","副作用":{"画面":"status の文を更新する","ファイル":"利用者の端末へ JSON を保存する"},"エラー":"保存の失敗は status に文言を出す"}
  function saveConversation() {
    var text;
    try {
      text = window.OLLChatSave.conversationToJson(history.map(function (m) { return { role: m.role, content: m.text }; }));
    } catch (e) { status.textContent = "保存できませんでした: " + e.message; return; }
    var blob = new Blob([text], { type: "application/json;charset=utf-8" });
    var url = URL.createObjectURL(blob);
    var a = document.createElement("a");
    a.href = url;
    a.download = "conversation.json";
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
    status.textContent = "会話を保存しました。";
  }
  document.getElementById("chat-save").addEventListener("click", saveConversation);

  // {"責務":"現在の会話を「利用者:」「モデル:」の見出し付きのテキストとして端末に書き出す。通信はしない","処理":["history を OLLChatSave.conversationToText に渡して文字列にする","Blob を作り、object URL を a 要素の href にして click する（download は conversation.txt）","object URL を後で解放する"],"引数":{},"戻り値":"なし","副作用":{"画面":"status の文を更新する","ファイル":"利用者の端末へテキストを保存する"},"エラー":"書き出しの失敗は status に文言を出す"}
  function exportConversationText() {
    var text;
    try {
      text = window.OLLChatSave.conversationToText(history.map(function (m) { return { role: m.role, content: m.text, kind: m.kind }; }));
    } catch (e) { status.textContent = "書き出せませんでした: " + e.message; return; }
    var blob = new Blob([text], { type: "text/plain;charset=utf-8" });
    var url = URL.createObjectURL(blob);
    var a = document.createElement("a");
    a.href = url;
    a.download = "conversation.txt";
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
    status.textContent = "会話を書き出しました。";
  }
  document.getElementById("chat-text-export").addEventListener("click", exportConversationText);

  // {"責務":"現在の会話を JSON（version 1・画像は参照だけ）のファイルとして端末に書き出す（Z214）。通信はしない","処理":["history を role（bot は assistant）・text・image_ref の列に写す（画像のバイトは持たない）","ConversationIO.exportConversation で JSON の文字列にする","Blob を作り、object URL を a 要素の href にして click する（download は conversation.json）","object URL を後で解放する"],"引数":{},"戻り値":"なし","副作用":{"画面":"status の文を更新する","ファイル":"利用者の端末へ JSON を保存する"},"エラー":"書き出しの失敗は status に日本語の文言を出す"}
  function exportConversationJson() {
    var text;
    try {
      var list = history.map(function (m) {
        return { role: m.role === "bot" ? "assistant" : "user", text: m.text, image_ref: typeof m.image_ref === "string" ? m.image_ref : null };
      });
      text = window.ConversationIO.exportConversation(list);
    } catch (e) { status.textContent = "書き出せませんでした: " + e.message; return; }
    var blob = new Blob([text], { type: "application/json;charset=utf-8" });
    var url = URL.createObjectURL(blob);
    var a = document.createElement("a");
    a.href = url;
    a.download = "conversation.json";
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
    status.textContent = "会話を書き出しました（JSON）。";
  }
  document.getElementById("chat-json-export").addEventListener("click", exportConversationJson);

  // {"責務":"JSON の文字列を検査し、読めた会話で画面の履歴を置き換える（Z214）。不正な内容は読み込まない","処理":["送信中は読み込まない","ConversationIO.importConversation で検査し、不正なら理由を status に出して止まる","assistant と system は bot、user は user に写す","現在の会話が有る時は、置き換えてよいかを確かめる（取り消せば何もしない）","history を置き換えて保存し、画面を作り直す"],"引数":{"text":"読み込んだファイルの文字列"},"戻り値":"なし","副作用":"履歴の保存・画面の作り直し・status の文を変える","エラー":"検査の失敗は status に理由（日本語）を出し、履歴は変えない"}
  function importConversationJson(text) {
    if (busy) { status.textContent = "送信中は読み込めません。"; return; }
    var data;
    try {
      data = window.ConversationIO.importConversation(text);
    } catch (e) { status.textContent = "読み込めませんでした: " + e.message; return; }
    if (history.length && !window.confirm("現在の会話を読み込んだ内容で置き換えます。よろしいですか")) { return; }
    history = data.messages.map(function (m) {
      return { role: m.role === "user" ? "user" : "bot", text: m.text };
    });
    saveHistory();
    renderAll();
    status.textContent = "会話を読み込みました（" + data.messages.length + " 件）。";
  }

  // {"責務":"読み込むファイルを選ぶ欄を開き、選ばれたファイルの文字列を importConversationJson に渡す（Z214）","処理":["読み込みボタンでファイル欄を開く（送信中は開かない）","選ばれたファイルを text() で文字列にする","読めない時は status に日本語の文言を出す","欄の値は空に戻し、同じファイルを再び選べるようにする"],"引数":{},"戻り値":"なし","副作用":"ファイル欄の値を空に戻す。履歴の置き換えは importConversationJson に任せる","エラー":"読み取りの失敗は status に日本語の文言を出す"}
  function pickConversationFile() {
    var fileEl = document.getElementById("chat-json-file");
    if (busy) { status.textContent = "送信中は読み込めません。"; return; }
    fileEl.click();
  }

  // {"責務":"読み込むファイルが選ばれた時に文字列を取り出して取り込む（Z214）","処理":["選ばれたファイルが無ければ何もしない","file.text() で文字列を読む","importConversationJson に渡す","読み取りの失敗は status に出す"],"引数":{"file":"選ばれた File"},"戻り値":"なし","副作用":"履歴と画面の更新（importConversationJson 経由）"}
  function readConversationFile(file) {
    if (!file) { return; }
    file.text().then(function (t) { importConversationJson(t); }).catch(function () { status.textContent = "ファイルを読めませんでした。"; });
  }

  var jsonFileInput = document.getElementById("chat-json-file");
  document.getElementById("chat-json-import").addEventListener("click", pickConversationFile);
  jsonFileInput.addEventListener("change", function () {
    var file = jsonFileInput.files && jsonFileInput.files[0];
    jsonFileInput.value = "";
    readConversationFile(file);
  });

  // ---- 会話の名前の変更（W34）。名前は履歴（oll.chat.history.v1）とは別のキー oll.chat.title.v1 に置く（履歴の形を変えないため） ----
  var TITLE_KEY = "oll.chat.title.v1";
  var TITLE_MAX = 60; // 名前の上限（文字）

  // {"責務":"会話の名前を入力どおりに確かめ、前後の空白を除いた名前を返す（W34）","処理":["文字列でなければ拒否する","前後の空白を除き、空なら拒否する","TITLE_MAX 文字を超えたら拒否する"],"引数":{"raw":"入力された名前"},"戻り値":"{title, error}。error は拒否の理由の文（成功時は null）","副作用":"なし"}
  function checkTitle(raw) {
    if (typeof raw !== "string") { return { title: "", error: "名前を入れてください" }; }
    var t = raw.trim();
    if (t === "") { return { title: "", error: "名前を入れてください" }; }
    if (t.length > TITLE_MAX) { return { title: "", error: "名前は " + TITLE_MAX + " 文字までです" }; }
    return { title: t, error: null };
  }

  // {"責務":"保存されている会話の名前を読む（W34）","処理":["localStorage の値を読む","文字列でなければ空の名前にする"],"戻り値":"名前（無ければ空文字）","副作用":"なし"}
  function loadTitle() {
    try {
      var v = window.localStorage.getItem(TITLE_KEY);
      return typeof v === "string" ? v : "";
    } catch (e) {
      return "";
    }
  }

  // {"責務":"会話の名前を localStorage へ保存する（W34）","処理":["名前を文字列にして書く","保存できなければ false を返す"],"引数":{"title":"保存する名前（確かめ済み）"},"戻り値":"保存できたら true","副作用":"localStorage に書く"}
  function saveTitle(title) {
    try {
      window.localStorage.setItem(TITLE_KEY, String(title));
      return true;
    } catch (e) {
      return false;
    }
  }

  var titleBox = document.getElementById("chat-title-box");
  var titleInput = document.getElementById("chat-title-input");
  var titleStatus = document.getElementById("chat-title-status");
  titleInput.value = loadTitle();

  // {"責務":"名前の変更欄の送信を受け、名前を確かめて保存し、結果の文を出す（W34）","処理":["既定の送信を止める","checkTitle で確かめ、拒否なら理由を出して保存しない","保存し、入力欄と状態欄を更新する"],"引数":{"ev":"送信の出来事"},"副作用":"localStorage と状態欄を変える"}
  titleBox.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var r = checkTitle(titleInput.value);
    if (r.error) { titleStatus.textContent = r.error; return; }
    titleInput.value = r.title;
    titleStatus.textContent = saveTitle(r.title) ? "名前を変えました。" : "名前を保存できませんでした。";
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
        saveDraft(s.text); // 入力欄に入れた文も下書きとして残す（U2006）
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

  // ---- 下書きの自動保存（U2006）。入力欄の文を入力のたびに保存し、送信したら消す。サーバーへは送らない ----
  var DRAFT_KEY = "oll.draft.v1"; // 下書きの保存先（端末の localStorage。入力欄の文字列をそのまま入れる）
  var INPUT_MAX_TEXT = 8000; // 入力欄と下書きの文字数の上限。超えた分は扱わない

  // {"責務":"入力欄や下書きの値を、文字列で上限内の文に整える（U2006・U2007 で共有）","処理":["文字列でなければ空の文字列にする","上限の文字数までに切る"],"引数":{"value":"任意の値（localStorage から読んだ値や入力欄の文字列）"},"戻り値":"整えた文字列（無効な値は空の文字列）","副作用":"なし"}
  function normalizeDraft(value) {
    return typeof value === "string" ? value.slice(0, INPUT_MAX_TEXT) : "";
  }

  // {"責務":"下書きを localStorage から読む（U2006）","処理":["localStorage から読む（使えない端末では空）","normalizeDraft で整える"],"戻り値":"下書きの文字列（無い・壊れた時は空）","副作用":"localStorage の読み出し"}
  function loadDraft() {
    var raw = null;
    try { raw = window.localStorage.getItem(DRAFT_KEY); } catch (e) { raw = null; } // 使えない端末では空で動かす
    return normalizeDraft(raw);
  }

  // {"責務":"入力欄の文を下書きとして localStorage へ保存する。空の文字列なら保存を消す（U2006）","処理":["normalizeDraft で整える","空なら保存した値を消す","文字があれば保存する","保存できなくても黙って続ける（画面は動く）"],"引数":{"text":"入力欄の文字列"},"戻り値":"保存または消去できたら true","副作用":"localStorage に書く"}
  function saveDraft(text) {
    var v = normalizeDraft(text);
    try {
      if (v === "") { window.localStorage.removeItem(DRAFT_KEY); } else { window.localStorage.setItem(DRAFT_KEY, v); }
      return true;
    } catch (e) { return false; } // 容量超過・無効化は無視する
  }

  // 前回の下書きを入力欄に戻し、入力のたびに保存する
  input.value = loadDraft();
  input.addEventListener("input", function () { saveDraft(input.value); });

  // ---- 音声入力（U2007）。ブラウザの音声認識（SpeechRecognition）を使う。サーバーへは送らない。対応しない環境では案内だけ出す ----
  var voiceBtn = document.getElementById("voice-btn"); // 「話す」ボタン（対応する時だけ表示）
  var voiceNote = document.getElementById("voice-note"); // 対応しない時の案内
  var voiceRec = null; // 進行中の認識（無ければ null）

  // {"責務":"ブラウザが音声認識に対応しているかを返す（U2007）","処理":["判定する対象を決める（省略時は window）","SpeechRecognition か webkitSpeechRecognition が関数かを見る"],"引数":{"env":"判定する対象（省略時は window）"},"戻り値":"対応していれば true","副作用":"なし"}
  function voiceSupported(env) {
    var e = env === undefined ? (typeof window !== "undefined" ? window : null) : env;
    if (!e) { return false; }
    return typeof e.SpeechRecognition === "function" || typeof e.webkitSpeechRecognition === "function";
  }

  // {"責務":"認識結果の文を、入力欄の今の文へ足した結果を返す（U2007）","処理":["認識結果が文字列でなければ入力欄の文をそのまま返す","改行と連続する空白を一つの空白にして前後を落とす","入力欄が空なら認識結果だけ、そうでなければ空白を一つ挟んで続ける","上限の文字数で切る"],"引数":{"current":"入力欄の今の文字列","spoken":"認識結果の文字列"},"戻り値":"入力欄に入れる文字列","副作用":"なし"}
  function appendRecognized(current, spoken) {
    var cur = normalizeDraft(current);
    if (typeof spoken !== "string") { return cur; }
    var add = spoken.replace(/\s+/g, " ").trim();
    if (add === "") { return cur; }
    var joined = cur.trim() === "" ? add : cur.replace(/\s+$/, "") + " " + add;
    return joined.slice(0, INPUT_MAX_TEXT);
  }

  // {"責務":"音声認識の結果を入力欄へ足し、下書きとして保存する（U2007）","処理":["appendRecognized で新しい文を作る","変わらなければ認識できなかった旨を出す","変われば入力欄に入れて保存する"],"引数":{"spoken":"認識結果の文字列"},"副作用":"入力欄の値・下書きの保存・状態欄の文を変える"}
  function useRecognized(spoken) {
    var next = appendRecognized(input.value, spoken);
    if (next === input.value) { status.textContent = "音声の文を認識できませんでした。"; return; }
    input.value = next;
    saveDraft(next);
    status.textContent = "音声の文を入力欄に入れました。送信する前に直せます。";
  }

  // {"責務":"ボタンの文字と押した状態を、認識の有無に合わせて変える（U2007）","処理":["認識中なら「止める」、そうでなければ「話す」にする","aria-pressed で押した状態を示す"],"引数":{"on":"認識中なら true"},"副作用":"ボタンの文字と aria-pressed を変える"}
  function setVoiceButton(on) {
    if (!voiceBtn) { return; }
    var lang = document.documentElement.lang === "en" ? "en" : "ja";
    voiceBtn.textContent = tr(lang, on ? "voice.stop" : "voice");
    voiceBtn.setAttribute("aria-pressed", on ? "true" : "false");
  }

  // {"責務":"音声認識を一回始める。認識中に押すと止める（U2007）","処理":["対応しない時は案内を状態欄に出して戻る","認識中なら止めて戻る","SpeechRecognition を作り、日本語で一回の結果を受け取る","始められない時は状態欄に知らせ、例外にしない"],"副作用":"マイクの使用・ボタンの表示・入力欄"}
  function toggleVoice() {
    if (!voiceSupported()) { status.textContent = "この端末のブラウザでは音声入力は使えません。"; return; }
    if (voiceRec) { try { voiceRec.stop(); } catch (e) { /* 止められなくても次の押下で戻す */ } return; }
    var Ctor = window.SpeechRecognition || window.webkitSpeechRecognition;
    var rec;
    try { rec = new Ctor(); } catch (e) { status.textContent = "音声入力を始められませんでした。"; return; }
    rec.lang = "ja-JP";
    rec.interimResults = false;
    rec.continuous = false;
    rec.maxAlternatives = 1;
    rec.onresult = function (ev) {
      var r = ev && ev.results && ev.results[0] && ev.results[0][0];
      useRecognized(r ? String(r.transcript) : "");
    };
    rec.onerror = function (ev) {
      status.textContent = "音声を認識できませんでした（" + (ev && ev.error ? String(ev.error) : "不明") + "）。";
    };
    rec.onend = function () { voiceRec = null; setVoiceButton(false); };
    voiceRec = rec;
    setVoiceButton(true);
    try {
      rec.start();
      status.textContent = "話してください（もう一度押すと止まります）。";
    } catch (e) {
      voiceRec = null;
      setVoiceButton(false);
      status.textContent = "音声入力を始められませんでした。";
    }
  }

  // {"責務":"音声認識に対応する時だけ「話す」ボタンを出し、対応しない時は案内を出す（U2007）","処理":["対応すれば「話す」を表示し、押すと toggleVoice を呼ぶ","対応しなければボタンを隠し、案内を表示する"],"副作用":"ボタンと案内の表示を変える"}
  function initVoice() {
    var ok = voiceSupported();
    if (voiceBtn) {
      voiceBtn.hidden = !ok;
      voiceBtn.addEventListener("click", toggleVoice);
    }
    if (voiceNote) { voiceNote.hidden = ok; }
  }
  initVoice();

  // ---- 画面の言語（U2012）。文言の表で日本語と英語を切り替える。選びは localStorage（キー oll.lang.v1）に保存する ----
  var LANG_KEY = "oll.lang.v1"; // 言語の保存先（端末の localStorage。"ja" か "en" を入れる）
  var LANG_TEXT = {
    ja: {
      "page.title": "Open LLM Learner チャット",
      "h1": "チャット",
      "textsize.label": "文字の大きさ",
      "lang.label": "言語",
      "lang.changed": "言語を日本語に切り替えました。",
      "model.label": "モデルの場所（任意）",
      "input.placeholder": "メッセージを入力",
      "send": "送信",
      "voice": "話す",
      "voice.stop": "止める",
      "voice.note": "音声入力は、この端末のブラウザでは使えません。入力欄に直接書いてください。",
      "stop": "停止",
      "regen": "再生成",
      "clear": "履歴を消す",
      "snippet.title": "定型文",
      "snippet.name": "名前",
      "snippet.save": "保存",
      "image.pick": "画像を送る",
      "image.gen": "画像を生成"
    },
    en: {
      "page.title": "Open LLM Learner Chat",
      "h1": "Chat",
      "textsize.label": "Text size",
      "lang.label": "Language",
      "lang.changed": "Switched to English.",
      "model.label": "Model location (optional)",
      "input.placeholder": "Type a message",
      "send": "Send",
      "voice": "Speak",
      "voice.stop": "Stop",
      "voice.note": "Voice input is not available in this browser. Type your message instead.",
      "stop": "Stop",
      "regen": "Regenerate",
      "clear": "Clear history",
      "snippet.title": "Snippets",
      "snippet.name": "Name",
      "snippet.save": "Save",
      "image.pick": "Send image",
      "image.gen": "Generate image"
    }
  };

  // {"責務":"保存値の言語の名前を、対応する言語（ja か en）に直す（U2012）","処理":["\"en\" と一致する時だけ英語にする","それ以外（無い・不正）は日本語にする"],"引数":{"raw":"localStorage から読んだ値（無ければ null）"},"戻り値":"\"ja\" か \"en\""}
  function parseLang(raw) {
    return raw === "en" ? "en" : "ja";
  }

  // {"責務":"言語と鍵から文言を引く（U2012）","処理":["言語が en なら英語の表、それ以外は日本語の表を見る","その表に鍵があれば文言を返す","無ければ日本語の表を見て、それも無ければ鍵の文字列をそのまま返す"],"引数":{"lang":"ja か en（他は日本語として扱う）","key":"文言の鍵"},"戻り値":"文言の文字列"}
  function tr(lang, key) {
    var table = lang === "en" ? LANG_TEXT.en : LANG_TEXT.ja;
    if (Object.prototype.hasOwnProperty.call(table, key)) { return table[key]; }
    if (Object.prototype.hasOwnProperty.call(LANG_TEXT.ja, key)) { return LANG_TEXT.ja[key]; }
    return key;
  }

  // {"責務":"言語を画面に当てる。data-i18n と data-i18n-placeholder の印の要素の文言を入れ替える（U2012）","処理":["言語を parseLang で決める","html の lang と文書の題名を変える","data-i18n の要素の文字と、data-i18n-placeholder の欄の案内を入れ替える"],"引数":{"raw":"保存された言語の値（無ければ null）"},"戻り値":"当てた言語（ja か en）","副作用":"文書の lang・題名・要素の文字を変える"}
  function applyLang(raw) {
    var lang = parseLang(raw);
    document.documentElement.lang = lang;
    document.title = tr(lang, "page.title");
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      el.textContent = tr(lang, el.getAttribute("data-i18n"));
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach(function (el) {
      el.setAttribute("placeholder", tr(lang, el.getAttribute("data-i18n-placeholder")));
    });
    if (voiceBtn) { voiceBtn.textContent = tr(lang, voiceRec ? "voice.stop" : "voice"); }
    return lang;
  }

  // {"責務":"保存された言語で画面を初期化し、言語の欄を変えた時に当てて保存する（U2012）","処理":["localStorage から読み、applyLang で当てる","欄の値を揃える","欄が変わったら当てて保存する（保存できなくても動かす）"],"副作用":"localStorage の読み書き・画面の文言・言語の欄"}
  function initLang() {
    var raw = null;
    try { raw = window.localStorage.getItem(LANG_KEY); } catch (e) { raw = null; } // 使えない端末では既定の日本語で動かす
    var lang = applyLang(raw);
    var sel = document.getElementById("lang-select");
    if (!sel) { return; }
    sel.value = lang;
    sel.addEventListener("change", function () {
      var next = applyLang(sel.value);
      try { window.localStorage.setItem(LANG_KEY, next); } catch (e) { /* 保存できなくても動かす */ }
      status.textContent = tr(next, "lang.changed");
    });
  }
  initLang();

  // ---- 画像（U395）。画像の機能は capabilities で使える時だけ表示する ----
  var imageBar = document.getElementById("image-bar");
  var imageNote = document.getElementById("image-note");
  var fileInput = document.getElementById("image-file");
  var pickBtn = document.getElementById("image-pick");
  var genBtn = document.getElementById("image-gen");
  var DEFAULT_IMAGE_SIDE = 32; // 画像を送る時の既定の一辺（画素）。patch の倍数で、本文の上限（64 KiB）に収まる大きさ
  var imageSide = DEFAULT_IMAGE_SIDE; // 画像を送る時の一辺。capabilities の image_size があればそれに合わせる（U454）
  var imageCaps = { image_describe: false, image_generate: false, image_channels: 1, image_patch: 4 };
  var capsNote = ""; // 機能の理由の一行（画像の操作欄に出す。添付の検査の理由で一時的に置き換える）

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
    capsNote = reason;
    imageNote.textContent = reason;
    imageBar.hidden = pickBtn.hidden && genBtn.hidden && reason === "";
    updateImageSizeNote(caps);
  }

  // {"責務":"画像生成の寸法（配信の image_size と image_patch）に問題があれば、画像の操作欄の寸法の欄に問題の文を出す（W19）","処理":["寸法の純粋な関数（OLLImageSizeCheck）が無ければ何もしない","生成が使えず image_size が数で無ければ、欄を空にする","image_size を一辺とみなして幅・高さを検査し、問題があれば「、」でつないで出す","検査が例外になった時は、その理由を出す"],"引数":{"caps":"capabilities の辞書（null 可）"},"戻り値":"なし","副作用":"image-size-note の文を書き換える。送信はしない（表示のみ）","エラー":"例外は投げない（検査の失敗は欄に出す）"}
  function updateImageSizeNote(caps) {
    var el = document.getElementById("image-size-note");
    var api = window.OLLImageSizeCheck;
    if (!el || !api) { return; }
    el.textContent = "";
    if (!caps || !caps.image_generate || typeof caps.image_size !== "number") { return; }
    var patch = typeof caps.image_patch === "number" && caps.image_patch >= 1 ? caps.image_patch : 1;
    try {
      var issues = api.checkImageSize(caps.image_size, caps.image_size, api.DEFAULT_MAX_SIDE, patch);
      if (issues.length > 0) { el.textContent = "画像の寸法に問題があります: " + issues.join("、"); }
    } catch (e) {
      el.textContent = "画像の寸法を確かめられませんでした: " + e.message;
    }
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

  var lastLayout = null; // 最後に成功した注釈の配置 {width, height, placements, labels}。画像の上の注釈の描画に使う
  var annotLayers = []; // 画像の上に重ねた注釈の canvas の一覧（配置の結果が出た時に描き直す）

  // {"責務":"送った画像と、その上に重ねる注釈の canvas を一つの枠にする（U2908）","処理":["画像と canvas を annot-stack の枠に入れる（canvas は CSS で画像の上に重ねる）","canvas を一覧に覚え、配置の結果が出た時に描き直せるようにする","描く内容は paintAnnotationLayer に任せる"],"引数":{"url":"画像の URL（blob）"},"戻り値":"枠の要素","副作用":"注釈の canvas を一覧に足す"}
  function imageWithAnnotations(url) {
    var stack = document.createElement("div");
    stack.className = "annot-stack";
    stack.appendChild(sentImage(url));
    var c = document.createElement("canvas");
    c.className = "annot-layer";
    c.setAttribute("aria-hidden", "true");
    annotLayers.push(c);
    stack.appendChild(c);
    paintAnnotationLayer(c);
    return stack;
  }

  // {"責務":"注釈の canvas に、最後の配置の結果を描く（U2908）","処理":["配置の結果が無ければ canvas を隠す","画面の幅・高さを canvas の大きさにし、2D context が無い環境では描かずに戻る","annotationCommands で命令を作り、drawAnnotations で描く","配置できなかった id は描かず、状態の文に「配置できず: id」を textContent で出す"],"引数":{"c":"注釈を描く canvas"},"戻り値":"なし","副作用":"canvas の大きさと中身を変える。配置できなかった時は状態の文を変える","エラー":"命令の作成で誤りが出た時は、状態の文に理由を出して描かない"}
  function paintAnnotationLayer(c) {
    var draw = window.OLLAnnotationDraw;
    if (!lastLayout || !draw) { c.hidden = true; return; }
    c.hidden = false;
    c.width = lastLayout.width;
    c.height = lastLayout.height;
    var ctx = typeof c.getContext === "function" ? c.getContext("2d") : null;
    if (!ctx) { return; }
    var res;
    try {
      res = draw.annotationCommands(lastLayout.width, lastLayout.height, lastLayout.placements, lastLayout.labels);
    } catch (e) {
      status.textContent = "注釈を描けませんでした: " + String(e.message || e);
      return;
    }
    draw.drawAnnotations(ctx, res.commands);
    if (res.unplaced.length > 0) { status.textContent = "配置できず: " + res.unplaced.join(", "); }
  }

  // {"責務":"注釈の一覧（画面に残っている canvas）を、最後の配置の結果で描き直す（U2908）","処理":["外れた canvas を一覧から消す","残りの canvas をそれぞれ paintAnnotationLayer で描く"],"引数":{},"戻り値":"なし","副作用":"canvas の中身を変える"}
  function repaintAnnotationLayers() {
    annotLayers = annotLayers.filter(function (c) { return c.isConnected; });
    annotLayers.forEach(paintAnnotationLayer);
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
    if (c) { c.setAttribute("aria-label", "生成した画像"); el.appendChild(c); addSaveButton(el, c); log.scrollTop = log.scrollHeight; }
    status.textContent = c ? "画像を生成しました。" : "画像の形式を読めませんでした。";
  }

  // {"責務":"生成画像の canvas を PNG として端末へ保存する（W29）。通信はしない","処理":["canvas の toDataURL で image/png の data URL を作る","a 要素の href に入れ、download を generated.png にして click する","作れない時は状態の文に理由を出し、保存しない"],"引数":{"c":"生成画像の canvas"},"戻り値":"なし","副作用":{"画面":"status の文を更新する","ファイル":"利用者の端末へ PNG を保存する"},"エラー":"toDataURL が失敗した時は status に文言を出す"}
  function saveGeneratedPng(c) {
    var url;
    try { url = c.toDataURL("image/png"); } catch (e) { status.textContent = "画像を保存できませんでした: " + e.message; return; }
    var a = document.createElement("a");
    a.href = url;
    a.download = "generated.png";
    document.body.appendChild(a);
    a.click();
    a.remove();
    status.textContent = "画像を保存しました。";
  }

  // {"責務":"生成画像の下に「保存」ボタンを付ける（W29）","処理":["button を作り、文言を「保存」にする","押すと saveGeneratedPng で PNG を保存する"],"引数":{"el":"発言の要素","c":"生成画像の canvas"},"戻り値":"なし","副作用":"発言の要素に button を足す"}
  function addSaveButton(el, c) {
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "image-save";
    btn.textContent = "保存";
    btn.addEventListener("click", function () { saveGeneratedPng(c); });
    el.appendChild(btn);
  }

  pickBtn.addEventListener("click", function () { if (!busy) { fileInput.click(); } });
  fileInput.addEventListener("change", function () {
    var file = fileInput.files && fileInput.files[0];
    fileInput.value = "";
    if (!file || busy) { return; }
    document.getElementById("image-size-note").textContent = window.OLLAttachCheck ? window.OLLAttachCheck.attachCheckText(file.size, 5000000) : ""; // 添付サイズの上限内か即時に表示（N1・上限は image_attach.py の 5,000,000 バイト）
    // 送る前に添付の検査を行う（U3723）。拒否された時は送らず、理由を表示する
    var att = window.OLLImageAttach ? window.OLLImageAttach.checkImageAttach(file.name, file.size, file.type) : { ok: false, reason: "画像の検査を読み込めませんでした。" };
    // 理由は画像の操作欄（添付の近く）と状態欄の両方に出す。送信はしない
    if (!att.ok) {
      imageNote.textContent = "画像を送れません: " + att.reason;
      status.textContent = "画像を送れません: " + att.reason;
      return;
    }
    imageNote.textContent = capsNote; // 検査を通ったら、機能の理由に戻す
    imagePixels(file, imageCaps.image_channels === 3 ? 3 : 1).then(function (pixels) {
      lastImageBody = { kind: "image_describe", pixels: pixels };
      return exchange(lastImageBody, "（画像を送りました: " + file.name.slice(0, 60) + "）", "image", true, showDescription, URL.createObjectURL(file));
    }).catch(function () { status.textContent = "画像を読めませんでした。"; });
  });

  // 画像の生成: 入力欄の文を会話モデルが指示文にし、その文で画像を作る
  genBtn.addEventListener("click", function () {
    var text = input.value.trim();
    if (busy) { return; }
    if (!text) { status.textContent = "画像の指示文を入力してください"; input.focus(); return; } // 入力欄の文を指示文にする（空なら送らない）
    input.value = "";
    saveDraft(""); // 送った文は下書きから消す（U2006）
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

  // ---- 会話ごとの指示（system_prompt）と生成設定（temperature・max_new_tokens）（W48）。保存先は oll.chat.settings.v1（発言の保存キーとは別） ----
  var convRequest = {}; // 次の要求に足す値。空の項目は足さない（altBody が使う）
  var convSystem = document.getElementById("conv-system");
  var convTemp = document.getElementById("conv-temp");
  var convMax = document.getElementById("conv-max");
  var convStream = document.getElementById("conv-stream");
  var convNote = document.getElementById("conv-settings-status");

  // {"責務":"会話の指示・生成設定と段階応答の選択を、次の要求に足す値として保持する（W48・Z91）","処理":["chat_save の規則で値を直す","要求に足す項目（文字列・数）だけを convRequest に入れる","段階応答の選択が ON（true）の時だけ stream を入れる","項目が無ければ convRequest から外す"],"引数":{"raw":"欄の値や保存の値の辞書（stream は任意の項目）"},"戻り値":"なし","副作用":"convRequest を変える"}
  function applyConvRequest(raw) {
    var s = window.OLLChatSave.normalizeSettings(raw);
    var next = {};
    if (typeof s.system_prompt === "string" && s.system_prompt !== "") { next.system_prompt = s.system_prompt; }
    if (typeof s.temperature === "number") { next.temperature = s.temperature; }
    if (typeof s.max_new_tokens === "number") { next.max_new_tokens = s.max_new_tokens; }
    // 既定は OFF。ON の時だけ stream を入れる（Z91）
    if (window.OLLChatSave.normalizeStream(raw && raw.stream)) { next.stream = true; }
    convRequest = next;
  }

  // {"責務":"保存されている会話の指示・生成設定と段階応答の選択を読み、欄に入れて要求の値にする（W48・Z91）","処理":["oll.chat.settings.v1 を読み、壊れていれば既定の空・OFF にする","三つの欄と段階応答の選択に値を入れる","要求の値を作り直す"],"引数":{},"戻り値":"なし","副作用":"欄の表示と convRequest を変える"}
  function loadConvSettings() {
    var s = {};
    var stream = false;
    try {
      var text = window.localStorage.getItem("oll.chat.settings.v1");
      s = window.OLLChatSave.settingsFromJson(text);
      stream = window.OLLChatSave.streamFromJson(text);
    } catch (e) { s = {}; stream = false; }
    if (convSystem) { convSystem.value = typeof s.system_prompt === "string" ? s.system_prompt : ""; }
    if (convTemp) { convTemp.value = typeof s.temperature === "number" ? String(s.temperature) : ""; }
    if (convMax) { convMax.value = typeof s.max_new_tokens === "number" ? String(s.max_new_tokens) : ""; }
    if (convStream) { convStream.checked = stream; }
    applyConvRequest(Object.assign({}, s, { stream: stream }));
  }

  // {"責務":"欄の値を直して保存し、要求の値を更新する（範囲外の値は送らず、欄の下に注意を出す。段階応答の選択も保存する）","処理":["三つの欄と段階応答の選択の値を集める","chat_save の規則で直す","範囲外で空でない値があれば注意の文を出す","直した値と段階応答の選択を localStorage に保存し、要求の値を作り直す"],"引数":{},"戻り値":"なし","副作用":"localStorage に書く・注意の文・convRequest を変える。保存できない時は黙って続ける"}
  function onConvInput() {
    var stream = convStream ? convStream.checked === true : false;
    var s = window.OLLChatSave.normalizeSettings({
      system_prompt: convSystem.value, temperature: convTemp.value, max_new_tokens: convMax.value
    });
    var bad = [];
    if (convTemp.value.trim() !== "" && s.temperature === null) { bad.push("温度（0 から 2）"); }
    if (convMax.value.trim() !== "" && s.max_new_tokens === null) { bad.push("最大トークン（1 から 512）"); }
    convNote.textContent = bad.length ? bad.join("、") + "は範囲外のため、送りません。" : "";
    try {
      window.localStorage.setItem("oll.chat.settings.v1", window.OLLChatSave.settingsToJson(s, stream));
    } catch (e) { /* 容量超過・無効化は無視する */ }
    applyConvRequest(Object.assign({}, s, { stream: stream }));
  }

  convSystem.addEventListener("input", onConvInput);
  convTemp.addEventListener("input", onConvInput);
  convTemp.addEventListener("change", onConvInput);
  convMax.addEventListener("input", onConvInput);
  convMax.addEventListener("change", onConvInput);
  if (convStream) { convStream.addEventListener("change", onConvInput); }
  loadConvSettings();

  history = loadHistory();
  renderAll();

  // ---- 補助（U1910）。単位換算・和暦・伏せ字・表記の検査を、入力の文字列に対して行う。サーバーへは送らない ----

  // 係数で換算する単位の表。キーは種類の名前、値は単位から基準単位への係数（長さは m、質量は g、体積は ml、面積は m2）
  var UNIT_FACTORS = {
    "長さ": { m: 1, cm: 0.01, mm: 0.001, km: 1000, inch: 0.0254, ft: 0.3048, yd: 0.9144, mile: 1609.344 },
    "質量": { g: 1, kg: 1000, lb: 453.59237, oz: 453.59237 / 16 },
    "体積": { ml: 1, l: 1000, cup: 236.5882365, tsp: 4.92892159375, tbsp: 14.78676478125 },
    "面積": { m2: 1, ha: 10000, tatami: 1.62, sqft: 0.09290304 }
  };
  var TEMP_UNITS = ["C", "F", "K"]; // 温度は加算を伴うため係数ではなく K を経由する

  // {"責務":"単位の名前から種類（長さ・質量・体積・面積・温度）を探す","引数":{"unit":"単位の名前（完全一致）"},"戻り値":"種類の名前。無ければ null","副作用":"なし"}
  function unitCategory(unit) {
    if (TEMP_UNITS.indexOf(unit) >= 0) { return "温度"; }
    var names = Object.keys(UNIT_FACTORS);
    for (var i = 0; i < names.length; i++) {
      if (Object.prototype.hasOwnProperty.call(UNIT_FACTORS[names[i]], unit)) { return names[i]; }
    }
    return null;
  }

  // {"責務":"温度を K に直す（C・F・K を K 経由で扱うための一段目）","引数":{"value":"数値","unit":"C・F・K"},"戻り値":"K の値","副作用":"なし"}
  function toKelvin(value, unit) {
    if (unit === "C") { return value + 273.15; }
    if (unit === "F") { return (value - 32) * 5 / 9 + 273.15; }
    return value;
  }

  // {"責務":"K の温度を C・F・K のいずれかへ直す（K 経由の二段目）","引数":{"kelvin":"K の値","unit":"C・F・K"},"戻り値":"換算後の値","副作用":"なし"}
  function fromKelvin(kelvin, unit) {
    if (unit === "C") { return kelvin - 273.15; }
    if (unit === "F") { return (kelvin - 273.15) * 9 / 5 + 32; }
    return kelvin;
  }

  // {"責務":"数値を単位から単位へ換算する（温度は K を経由する）","処理":["両方の単位の種類を探す","未知の単位・種類の違う単位は error を返す","温度は toKelvin と fromKelvin で換算する","それ以外は基準単位への係数で換算する","値が有限の数でなければ error を返す"],"引数":{"value":"数値","src":"元の単位","dst":"換算先の単位"},"戻り値":"{value} か {error}","副作用":"なし"}
  function convertUnitValue(value, src, dst) {
    if (!isFinite(value)) { return { error: "数値が正しくありません" }; }
    var a = unitCategory(src);
    var b = unitCategory(dst);
    if (a === null || b === null) { return { error: "知らない単位があります（" + (a === null ? src : dst) + "）" }; }
    if (a !== b) { return { error: "種類の違う単位は換算できません（" + a + " と " + b + "）" }; }
    if (a === "温度") { return { value: fromKelvin(toKelvin(value, src), dst) }; }
    var table = UNIT_FACTORS[a];
    return { value: value * table[src] / table[dst] };
  }

  // {"責務":"「数値 単位 から 単位」の形の入力を読む（それ以外の形は受けない）","処理":["前後の空白を許して正規表現で読む","数値・元の単位・換算先の単位を取り出す"],"引数":{"text":"入力の文字列"},"戻り値":"{value, src, dst}。形が合わなければ null","副作用":"なし"}
  function parseConvertInput(text) {
    var m = /^\s*(-?\d+(?:\.\d+)?)\s*([A-Za-z0-9]+)\s*から\s*([A-Za-z0-9]+)\s*$/.exec(text);
    if (!m) { return null; }
    return { value: Number(m[1]), src: m[2], dst: m[3] };
  }

  // {"責務":"有効数字 12 桁の表示用の文字列にする","引数":{"x":"数値"},"戻り値":"文字列","副作用":"なし"}
  function fmtNumber(x) {
    return String(Number(x.toPrecision(12)));
  }

  // {"責務":"単位換算の入力から、画面に出す結果の文を作る","処理":["空の入力は何も出さない","形が違えば書き方の例を出す","換算できれば「元 = 結果」の文を、できなければ理由を出す"],"引数":{"text":"入力の文字列"},"戻り値":"画面に出す文（空なら空の文字列）","副作用":"なし"}
  function formatConvert(text) {
    if (String(text).trim() === "") { return ""; }
    var p = parseConvertInput(text);
    if (p === null) { return "「数値 単位 から 単位」の形で入れてください（例: 10 km から m）"; }
    var r = convertUnitValue(p.value, p.src, p.dst);
    if (r.error) { return r.error; }
    return fmtNumber(p.value) + " " + p.src + " = " + fmtNumber(r.value) + " " + p.dst;
  }

  // 元号の表（新しい順）。開始日は YYYY-MM-DD の文字列で持ち、文字列の比べ方で日付を比べる
  var ERAS = [
    { name: "令和", start: "2019-05-01" },
    { name: "平成", start: "1989-01-08" },
    { name: "昭和", start: "1926-12-25" },
    { name: "大正", start: "1912-07-30" },
    { name: "明治", start: "1868-10-23" }
  ];

  // {"責務":"西暦の日付（YYYY-MM-DD）の文字列を読み、実在する日付か確かめる","処理":["正規表現で年・月・日を取り出す","Date で組み立て直し、同じ年月日に戻るか確かめる（2 月 30 日などを外す）"],"引数":{"text":"入力の文字列"},"戻り値":"正規化した YYYY-MM-DD の文字列。不正なら null","副作用":"なし"}
  function normalizeIsoDate(text) {
    var m = /^\s*(\d{4})-(\d{2})-(\d{2})\s*$/.exec(text);
    if (!m) { return null; }
    var y = Number(m[1]);
    var mo = Number(m[2]);
    var d = Number(m[3]);
    var dt = new Date(Date.UTC(y, mo - 1, d));
    if (dt.getUTCFullYear() !== y || dt.getUTCMonth() !== mo - 1 || dt.getUTCDate() !== d) { return null; }
    return m[1] + "-" + m[2] + "-" + m[3];
  }

  // {"責務":"西暦の日付を和暦の文字列にする（例: 2026-12-14 は令和8年12月14日）","処理":["日付を読み、不正なら説明を返す","今日より後・明治より前は説明を返す","開始日以降で最初に当たる元号を選ぶ","元年は「元年」と書く"],"引数":{"text":"入力の文字列（YYYY-MM-DD）","todayIso":"今日の日付（YYYY-MM-DD。未来の判定に使う）"},"戻り値":"画面に出す文（空なら空の文字列）","副作用":"なし"}
  function formatWareki(text, todayIso) {
    if (String(text).trim() === "") { return ""; }
    var iso = normalizeIsoDate(text);
    if (iso === null) { return "YYYY-MM-DD の西暦の日付で入れてください（例: 2026-12-14）"; }
    if (iso > todayIso) { return "未来の日付は和暦に直せません"; }
    for (var i = 0; i < ERAS.length; i++) {
      if (iso >= ERAS[i].start) {
        var year = Number(iso.slice(0, 4)) - Number(ERAS[i].start.slice(0, 4)) + 1;
        var yearText = year === 1 ? "元年" : year + "年";
        return ERAS[i].name + yearText + Number(iso.slice(5, 7)) + "月" + Number(iso.slice(8, 10)) + "日";
      }
    }
    return "明治より前の日付は対象外です";
  }

  // 伏せ字の対象。順に当てる（先に当たったものを優先し、重なる部分は後の規則で伏せない）。電話は郵便番号より先に当てる
  var REDACT_RULES = [
    { kind: "メール", re: /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g },
    { kind: "電話", re: /(?<!\d)0\d{1,4}-\d{1,4}-\d{3,4}(?!\d)|(?<!\d)0\d{9,10}(?!\d)/g },
    { kind: "郵便番号", re: /(?:〒\s?)?(?<!\d)\d{3}-\d{4}(?!\d)/g }
  ];

  // {"責務":"電話・メール・郵便番号の位置と種類を見つける（外部へ送らない）","処理":["各規則で一致を全部集める","先に採った一致と重なるものは捨てる（電話を郵便番号より優先）","開始位置の順に並べる"],"引数":{"text":"文字列"},"戻り値":"[{kind, start, end}]（kind は電話・メール・郵便番号）","副作用":"なし"}
  function findPersonal(text) {
    var found = [];
    REDACT_RULES.forEach(function (rule) {
      rule.re.lastIndex = 0;
      var m;
      while ((m = rule.re.exec(text)) !== null) {
        var s = m.index;
        var e = s + m[0].length;
        var overlap = found.some(function (f) { return s < f.end && f.start < e; });
        if (!overlap) { found.push({ kind: rule.kind, start: s, end: e }); }
      }
    });
    found.sort(function (a, b) { return a.start - b.start; });
    return found;
  }

  // {"責務":"見つかった電話・メール・郵便番号を「＊」で置き換える（一文字につき一つの「＊」）","引数":{"text":"文字列"},"戻り値":"{masked, count}（count は伏せた件数）","副作用":"なし"}
  function maskPersonal(text) {
    var hits = findPersonal(text);
    var out = "";
    var at = 0;
    hits.forEach(function (h) {
      out += text.slice(at, h.start) + "＊";
      at = h.end;
    });
    out += text.slice(at);
    return { masked: out, count: hits.length };
  }

  // {"責務":"伏せ字の結果を画面に出す文にする","処理":["空の入力は何も出さない","件数と伏せた文を一つの文字列にする"],"引数":{"text":"入力の文字列"},"戻り値":"画面に出す文（空なら空の文字列）","副作用":"なし"}
  function formatRedact(text) {
    if (String(text) === "") { return ""; }
    var r = maskPersonal(text);
    return "伏せた件数: " + r.count + " 件\n" + r.masked;
  }

  // {"責務":"利用者が入れた「禁止語,推奨語」の行を読む（既定は空の表）","処理":["行ごとに分ける（CRLF も扱う）","カンマで禁止語と推奨語に分け、両方が空でない行だけ採る"],"引数":{"raw":"テキスト欄の文字列"},"戻り値":"[{ban, prefer}]（無ければ空の配列）","副作用":"なし"}
  function parseTermPairs(raw) {
    if (typeof raw !== "string") { return []; }
    var pairs = [];
    raw.split(/\r?\n/).forEach(function (line) {
      var at = line.indexOf(",");
      if (at < 0) { return; }
      var ban = line.slice(0, at).trim();
      var prefer = line.slice(at + 1).trim();
      if (ban !== "" && prefer !== "") { pairs.push({ ban: ban, prefer: prefer }); }
    });
    return pairs;
  }

  // {"責務":"禁止語が文に出る位置をすべて見つける（大文字小文字は区別しない・重なりも数える）","処理":["文と禁止語を小文字にして比べる","一致する位置を、一つずつずらしながら全部集める"],"引数":{"text":"検査する文","pairs":"parseTermPairs の戻り値"},"戻り値":"[{start, end, ban, prefer}]（開始位置の順）","副作用":"なし"}
  function findTerms(text, pairs) {
    var lower = String(text).toLowerCase();
    var out = [];
    pairs.forEach(function (p) {
      var word = p.ban.toLowerCase();
      var at = lower.indexOf(word);
      while (at >= 0) {
        out.push({ start: at, end: at + word.length, ban: p.ban, prefer: p.prefer });
        at = lower.indexOf(word, at + 1);
      }
    });
    out.sort(function (a, b) { return a.start - b.start; });
    return out;
  }

  // {"責務":"表記の検査の結果を画面に出す文にする","処理":["対の表が空なら、入れ方を案内する","文が空なら何も出さない","見つからなければその旨を、見つかれば一件ごとに禁止語と推奨語を出す"],"引数":{"text":"検査する文","raw":"テキスト欄の「禁止語,推奨語」の行"},"戻り値":"画面に出す文（空なら空の文字列）","副作用":"なし"}
  function formatTerms(text, raw) {
    var pairs = parseTermPairs(raw);
    if (pairs.length === 0) { return "対の表が空です。「禁止語,推奨語」を一行ずつ入れると検査します"; }
    if (String(text) === "") { return ""; }
    var hits = findTerms(text, pairs);
    if (hits.length === 0) { return "禁止語は見つかりませんでした"; }
    return hits.map(function (h) {
      return "「" + h.ban + "」→「" + h.prefer + "」（" + h.start + "〜" + h.end + " 文字目）";
    }).join("\n");
  }

  // {"責務":"補助の四つの欄を、入力のたびに結果へ置き換える（文は textContent で出す）","処理":["単位換算・和暦・伏せ字・表記の検査の入力欄に input の聞き手を付ける","入力のたびに対応する整形の関数を呼び、結果の段落に入れる"],"副作用":"補助の欄の入力の聞き手と、結果の段落の文を変える"}
  function initAssist() {
    var convIn = document.getElementById("assist-convert");
    var convOut = document.getElementById("assist-convert-out");
    var wareIn = document.getElementById("assist-wareki");
    var wareOut = document.getElementById("assist-wareki-out");
    var redIn = document.getElementById("assist-redact");
    var redOut = document.getElementById("assist-redact-out");
    var ruleIn = document.getElementById("assist-terms-rules");
    var termIn = document.getElementById("assist-terms-text");
    var termOut = document.getElementById("assist-terms-out");
    if (!convIn) { return; }
    convIn.addEventListener("input", function () { convOut.textContent = formatConvert(convIn.value); });
    wareIn.addEventListener("input", function () { wareOut.textContent = formatWareki(wareIn.value, todayIso()); });
    redIn.addEventListener("input", function () { redOut.textContent = formatRedact(redIn.value); });
    var refreshTerms = function () { termOut.textContent = formatTerms(termIn.value, ruleIn.value); };
    ruleIn.addEventListener("input", refreshTerms);
    termIn.addEventListener("input", refreshTerms);
    refreshTerms();
  }

  // {"責務":"今日の日付を YYYY-MM-DD の文字列で返す（和暦の未来判定に使う）","戻り値":"今日の日付（端末の地域の日付）","副作用":"なし"}
  function todayIso() {
    var d = new Date();
    var pad = function (n) { return (n < 10 ? "0" : "") + n; };
    return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate());
  }

  initAssist();

  // ---- 補助の二つ（片手の並び・注釈の配置）。検査と表の部品は assist_panel.js、通信は POST /ops/<名前> ----

  // {"責務":"補助の op を POST /ops/<名前> で呼び、応答の辞書を返す（チャットの /package と同じ送信先の作り方）","処理":["JSON を送る（トークンがあれば Bearer を付ける）","401 は入力欄を出して例外にする","応答が ok でなければ error を例外にする"],"引数":{"name":"op の名前","req":"検査済みの要求の辞書"},"戻り値":"Promise（応答の辞書）","エラー":"通信の失敗・HTTP の失敗は例外（message に理由）"}
  function postOp(name, req) {
    var headers = { "Content-Type": "application/json" };
    if (token) { headers.Authorization = "Bearer " + token; }
    return fetch("/ops/" + name, { method: "POST", headers: headers, body: JSON.stringify(req) }).then(function (res) {
      return res.json().catch(function () { return {}; }).then(function (doc) {
        if (res.status === 401) { askToken(); throw new Error("認証が必要です。トークンを入力してください"); }
        if (!res.ok) { throw new Error(doc.error || "エラーです（" + res.status + "）"); }
        return doc;
      });
    });
  }

  // {"責務":"補助の欄の誤りを一つの文にまとめて、状態の段落に入れる（textContent を使う）","引数":{"out":"状態の段落","errors":"項目名ごとの文言の辞書"},"副作用":"段落の文を変える"}
  function showAssistErrors(out, errors) {
    out.textContent = Object.keys(errors).map(function (k) { return errors[k]; }).join(" / ");
  }

  // {"責務":"片手の並びを検査し、utility_one_hand_order を呼んで並んだ名前を一覧で出す","副作用":"通信。結果の一覧と状態の段落を書き換える（textContent で入れる）"}
  function runOneHandOrder() {
    var panel = window.OLLAssistPanel;
    var out = document.getElementById("assist-hand-out");
    var list = document.getElementById("assist-hand-list");
    list.textContent = "";
    if (!panel) { out.textContent = "補助の部品を読み込めませんでした。"; return; }
    var chk = panel.validateOneHand({
      actions: document.getElementById("assist-hand-actions").value,
      handedness: document.getElementById("assist-hand-side").value
    });
    if (!chk.ok) { showAssistErrors(out, chk.errors); return; }
    out.textContent = "並べています…";
    postOp(panel.OPS.oneHand, chk.req).then(function (doc) {
      panel.oneHandRows(doc).forEach(function (row) {
        var li = document.createElement("li");
        li.textContent = row.name;
        list.appendChild(li);
      });
      out.textContent = "完了しました";
    }).catch(function (e) { out.textContent = "失敗しました: " + String(e.message || e); });
  }

  // {"責務":"注釈の配置を検査し、utility_annotation_layout を呼んで id・位置・placed を表に出す","副作用":"通信。表と状態の段落を書き換える（textContent で入れる）"}
  function runAnnotationLayout() {
    var panel = window.OLLAssistPanel;
    var out = document.getElementById("assist-annot-out");
    var table = document.getElementById("assist-annot-table");
    var body = document.getElementById("assist-annot-body");
    body.textContent = "";
    table.hidden = true;
    if (!panel) { out.textContent = "補助の部品を読み込めませんでした。"; return; }
    var chk = panel.validateAnnotationLayout({
      width: document.getElementById("assist-annot-width").value,
      height: document.getElementById("assist-annot-height").value,
      annotations: document.getElementById("assist-annot-list").value
    });
    if (!chk.ok) { showAssistErrors(out, chk.errors); return; }
    out.textContent = "配置しています…";
    postOp(panel.OPS.annotation, chk.req).then(function (doc) {
      panel.annotationRows(doc).forEach(function (row) {
        var tr = document.createElement("tr");
        [row.id, row.x, row.y, row.placed].forEach(function (text) {
          var td = document.createElement("td");
          td.textContent = text;
          tr.appendChild(td);
        });
        body.appendChild(tr);
      });
      table.hidden = false;
      // 配置の結果を画像の上の注釈に使う（id から {w, h, text} への辞書。text が無い注釈は id を文字にする）
      var labels = {};
      chk.req.annotations.forEach(function (ann) {
        labels[ann.id] = { w: ann.w, h: ann.h, text: typeof ann.text === "string" ? ann.text : ann.id };
      });
      lastLayout = {
        width: chk.req.width,
        height: chk.req.height,
        placements: Array.isArray(doc && doc.placed) ? doc.placed : [],
        labels: labels
      };
      repaintAnnotationLayers();
      out.textContent = "完了しました";
    }).catch(function (e) { out.textContent = "失敗しました: " + String(e.message || e); });
  }

  document.getElementById("assist-hand-run").addEventListener("click", runOneHandOrder);
  document.getElementById("assist-annot-run").addEventListener("click", runAnnotationLayout);

  // ---- 会話の検索（U2905）。履歴は loadHistory で localStorage（oll.chat.history.v1）から読み、history_search.js で探す ----

  // {"責務":"会話履歴の検索欄の文字で発言を探し、一致の一覧と件数を出す（textContent で入れる）","処理":["検索欄が空なら一覧と状態を空にする","loadHistory で履歴を読み、searchHistory で一致を探す","一致を「番号・役割・抜粋」の行にして一覧へ入れる"],"副作用":"検索結果の一覧と状態の段落を書き換える（通信はしない）"}
  function runHistorySearch() {
    var out = document.getElementById("assist-history-out");
    var list = document.getElementById("assist-history-list");
    var query = document.getElementById("assist-history-query").value;
    list.textContent = "";
    out.textContent = "";
    var search = window.OLLHistorySearch;
    if (!search) { out.textContent = "検索の部品を読み込めませんでした。"; return; }
    if (query.trim() === "") { return; }
    var hits = search.searchHistory(loadHistory(), query);
    hits.forEach(function (h) {
      var li = document.createElement("li");
      var who = h.role === "user" ? "利用者" : "応答";
      li.textContent = "#" + (h.index + 1) + " " + who + ": " + h.excerpt;
      list.appendChild(li);
    });
    out.textContent = hits.length === 0 ? "一致する発言はありません" : hits.length + " 件見つかりました";
  }

  document.getElementById("assist-history-query").addEventListener("input", runHistorySearch);

  // ---- 読み上げ（U1917）。ブラウザの音声合成（speechSynthesis）を使う。サーバーへは送らない ----

  // {"責務":"ブラウザが読み上げに対応しているかを返す（speechSynthesis と SpeechSynthesisUtterance の有無）","引数":{"env":"判定する対象（省略時は window）。speechSynthesis と SpeechSynthesisUtterance を見る"},"戻り値":"対応していれば true","副作用":"なし"}
  function speechSupported(env) {
    var e = env === undefined ? (typeof window !== "undefined" ? window : null) : env;
    if (!e) { return false; }
    return typeof e.speechSynthesis === "object" && e.speechSynthesis !== null
      && typeof e.speechSynthesis.speak === "function" && typeof e.SpeechSynthesisUtterance === "function";
  }

  // {"責務":"返答の Markdown の記号を取り除き、読み上げる文にする（U1917）","処理":["改行を揃えて行ごとに読む","コードの囲みの行は捨て、中身は残す","見出し・箇条書き・番号・インラインコード・強調の記号を取り除く","残った * と ` を取り除き、空行を詰めて前後の空白を落とす"],"引数":{"src":"Markdown の文字列（返答の本文）"},"戻り値":"読み上げる文。読む内容が無ければ空の文字列","副作用":"なし"}
  function speechText(src) {
    var lines = String(src === undefined || src === null ? "" : src).replace(/\r\n?/g, "\n").split("\n");
    var out = [];
    var inCode = false; // コードの囲みの中かどうか
    lines.forEach(function (line) {
      if (/^\s*```/.test(line)) { inCode = !inCode; return; }
      var t = line;
      if (!inCode) {
        t = t.replace(/^\s{0,3}#{1,6}\s+/, "")        // 見出しの #
          .replace(/^\s*[-*+]\s+/, "")                // 箇条書きの記号
          .replace(/^\s*\d+\.\s+/, "")                // 番号つきの記号
          .replace(/\[([^\]]*)\]\([^)]*\)/g, "$1")    // リンク形式は文字だけ残す（URL は読まない）
          .replace(/`([^`]*)`/g, "$1")                // インラインコードの囲み
          .replace(/\*\*([^*]+)\*\*/g, "$1")          // 太字
          .replace(/\*([^*]+)\*/g, "$1");             // 斜体
      }
      t = t.replace(/[`*]/g, "").trim();              // 取り残した記号を取る
      if (t !== "") { out.push(t); }
    });
    return out.join("\n");
  }

  // {"責務":"読み上げ中の音声を止める（対応しない環境では何もしない）","副作用":"speechSynthesis の読み上げを止める"}
  function stopSpeech() {
    if (speechSupported()) { window.speechSynthesis.cancel(); }
  }

  // {"責務":"返答の一件に「読み上げ」「停止」のボタンを付ける（対応しない環境では何もしない）（U1917）","処理":["対応していなければ戻る","読み上げ・停止の二つのボタンを行の中に作る","読み上げは speakReply を呼ぶ。停止は stopSpeech を呼ぶ"],"引数":{"row":"発言の行の要素","text":"返答の本文（Markdown）"},"副作用":"行の要素に子を足す"}
  function appendSpeech(row, text) {
    if (!speechSupported()) { return; }
    var bar = document.createElement("div");
    bar.className = "speech-bar";
    var play = document.createElement("button");
    play.type = "button";
    play.className = "secondary small";
    play.textContent = "読み上げ";
    play.setAttribute("aria-label", "この回答を読み上げる");
    play.addEventListener("click", function () { speakReply(text); });
    var halt = document.createElement("button");
    halt.type = "button";
    halt.className = "secondary small";
    halt.textContent = "停止";
    halt.setAttribute("aria-label", "読み上げを止める");
    halt.addEventListener("click", stopSpeech);
    bar.appendChild(play);
    bar.appendChild(halt);
    row.appendChild(bar);
  }

  // {"責務":"返答を読み上げる。読み上げ中の別の回答は止めてから読む（U1917）","処理":["読む文を speechText で整える","空なら読まず、状態欄に知らせる","読み上げ中のものを cancel で止め、新しい発声を始める","失敗は状態欄に出す"],"引数":{"text":"返答の本文（Markdown）"},"副作用":"音声の再生・状態欄の文を変える"}
  function speakReply(text) {
    if (!speechSupported()) { return; }
    var spoken = speechText(text);
    if (spoken === "") { status.textContent = "読み上げる文がありません。"; return; }
    var synth = window.speechSynthesis;
    synth.cancel(); // 別の回答を読む時は、前の読み上げを止める
    var u = new window.SpeechSynthesisUtterance(spoken);
    u.lang = "ja-JP";
    u.onerror = function () { status.textContent = "読み上げできませんでした。"; };
    try {
      synth.speak(u);
      status.textContent = "読み上げています（「停止」で止められます）。";
    } catch (e) {
      status.textContent = "読み上げできませんでした。";
    }
  }

  // {"責務":"読み上げに対応する時だけ、その旨の案内を出す（U1917）","処理":["対応しない時は案内を隠したまま","対応する時は案内を見せる"],"副作用":"speech-note の表示を変える"}
  function initSpeech() {
    var note = document.getElementById("speech-note");
    if (note) { note.hidden = !speechSupported(); }
  }
  initSpeech();

  // {"責務":"案の数を 1〜3 の整数に直す（U2010）","処理":["整数に直せなければ 1 にする","1 未満は 1、3 超は 3 にする"],"引数":{"n":"案の数（数でなくてもよい）"},"戻り値":"1〜3 の整数"}
  function altBodyCount(n) {
    var v = typeof n === "number" && isFinite(n) ? Math.floor(n) : 1;
    return Math.min(3, Math.max(1, v));
  }

  // {"責務":"文の送信の要求を作る（U2010・Z91）","処理":["案が一つなら従来どおり kind と text だけにする","案が二つ以上なら alternatives を足す（段階応答は使わない）","会話ごとの指示と生成設定を足す（stream は段階応答の選択が ON の一件の時だけ足す）"],"引数":{"text":"利用者の文","count":"案の数（1〜3）"},"戻り値":"要求の辞書"}
  function altBody(text, count) {
    var body = { kind: "text", text: text };
    var n = altBodyCount(count);
    if (n > 1) { body.alternatives = n; }
    Object.keys(convRequest).forEach(function (k) { if (k !== "stream") { body[k] = convRequest[k]; } }); // 会話ごとの指示と生成設定（W48）。空なら何も足さない
    if (n === 1 && convRequest.stream === true) { body.stream = true; } // 途中まで表示（Z91）。ON の時だけ一件の要求に stream を送る
    return body;
  }

  // {"責務":"返答の案の一覧を取り出す（U2010）","処理":["alternatives が配列で文字列を二つ以上持つ時だけ返す","それ以外は null（従来の一件の返答）"],"引数":{"doc":"応答の辞書"},"戻り値":"案の文の配列、または null"}
  function altList(doc) {
    var list = doc && Array.isArray(doc.alternatives) ? doc.alternatives : null;
    if (!list || list.length < 2) { return null; }
    for (var i = 0; i < list.length; i++) { if (typeof list[i] !== "string") { return null; } }
    return list;
  }

  // 試験（tools/gui）から純粋な関数を取り出すための口。ブラウザでは module が無いので何もしない
  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      withoutAt: withoutAt, parseSnippets: parseSnippets, addSnippet: addSnippet, removeSnippet: removeSnippet,
      convertUnitValue: convertUnitValue, parseConvertInput: parseConvertInput, formatConvert: formatConvert,
      normalizeIsoDate: normalizeIsoDate, formatWareki: formatWareki,
      findPersonal: findPersonal, maskPersonal: maskPersonal, formatRedact: formatRedact,
      parseTermPairs: parseTermPairs, findTerms: findTerms, formatTerms: formatTerms,
      speechSupported: speechSupported, speechText: speechText,
      altBody: altBody, altList: altList, altBodyCount: altBodyCount, applyConvRequest: applyConvRequest,
      normalizeDraft: normalizeDraft, appendRecognized: appendRecognized, voiceSupported: voiceSupported,
      parseLang: parseLang, tr: tr, LANG_TEXT: LANG_TEXT,
      post: post, readPieces: readPieces, showLive: showLive
    };
  }
})();
