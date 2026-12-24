// エージェントの画面（U719）。POST /ops/agent_run を呼び、結果の steps を順に表示する。
// 値は agent.agent_run の検査（goal 1〜500 字・max_steps 1〜8・max_seconds 0 より大きく 600 以下）に合わせ、不正な値は送らない。
// トークンは入力欄からメモリに持つだけで、保存しない（gui/learn と同じ）。
(function () {
  "use strict";

  var MAX_GOAL = 500; // agent.MAX_GOAL と同じ
  var MAX_STEPS = 8; // agent.MAX_STEPS_LIMIT と同じ
  var DEFAULT_STEPS = 4; // agent.DEFAULT_MAX_STEPS と同じ
  var MAX_SECONDS = 600; // agent_run の max_seconds の上限
  // 許可できる道具。needs は、その道具に要る追加の入力（datasets・model_dirs）。checked は既定で許可するもの
  var TOOL_CHOICES = [
    { name: "ngram_generate", label: "ngram_generate（成果物で文を続ける）", checked: true },
    { name: "judgment_check", label: "judgment_check（判断の形の検査）", checked: false },
    { name: "txt2img_request", label: "txt2img_request（画像の依頼文を作る。画像は作らない）", checked: false },
    { name: "dataset_check", label: "dataset_check（下の datasets のファイルだけを検査する）", checked: false, needs: ["datasets"] },
    { name: "eval_table", label: "eval_table（下の model_dirs を datasets で比べる）", checked: false, needs: ["datasets", "model_dirs"] },
    { name: "rule_run", label: "rule_run（下の model_dirs の成果物で規則検索）", checked: false, needs: ["model_dirs"] },
    { name: "bm25_search", label: "bm25_search（下の model_dirs の成果物で BM25 検索）", checked: false, needs: ["model_dirs"] }
  ];
  // 画面に出す道具（既定は TOOL_CHOICES。agent_tools の一覧が取れたら、その名前で作り直す）
  var shownTools = TOOL_CHOICES;
  var token = null; // メモリだけ。保存しない
  // {"責務":"エージェント画面のトークンを読むための取得口（読むだけ。agent_config_form.js が使う）","戻り値":{"型":"string または null","内容":"メモリのトークン"},"副作用":"なし","エラー":"なし"}
  window.OllAgentToken = { get: function () { return token; } };
  var busy = false;
  var lastResult = null; // 画面に出している最後の結果（保存ボタンが使う）
  var controller = null; // 実行中の agent_run の要求を中断する AbortController（停止ボタンが使う）
  var currentRunId = null; // 実行中の agent_run の名前（サーバーの中断 op agent_interrupt が使う。W41）

  // {"責務":"文字列が整数を表すか調べて数にする（安全な整数の範囲だけ）","引数":{"s":"入力の文字列"},"戻り値":"整数。整数でなければ null"}
  function toInt(s) {
    var t = String(s).trim();
    if (!/^-?\d+$/.test(t)) { return null; }
    var n = Number(t);
    return Number.isSafeInteger(n) ? n : null;
  }

  // {"責務":"文字列が有限の小数を表すか調べて数にする","引数":{"s":"入力の文字列"},"戻り値":"数。数でなければ null"}
  function toNum(s) {
    var t = String(s).trim();
    if (!/^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$/.test(t)) { return null; }
    var n = Number(t);
    return isFinite(n) ? n : null;
  }

  // {"責務":"複数行の文字列を、空行を除いた一覧にする（一行に一つのパス）","引数":{"v":"文字列または配列"},"戻り値":"空でない文字列の配列（形が違えば null）"}
  function toList(v) {
    if (v === undefined || v === null) { return []; }
    var items = Array.isArray(v) ? v : (typeof v === "string" ? v.split("\n") : null);
    if (items === null || items.some(function (x) { return typeof x !== "string"; })) { return null; }
    return items.map(function (x) { return x.trim(); }).filter(function (x) { return x !== ""; });
  }

  // {"責務":"実行ごとの名前（run_id）を作る。中断 op が同じ実行を指すために使う（agent.py の上限 64 字に収まる）","戻り値":"run-（時刻）-（乱数）の文字列"}
  function newRunId() {
    return "run-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 10);
  }

  // {"責務":"エージェントの入力を確かめ、agent_run へ送る要求を作る。誤りのある値は req に入れない","処理":["goal は空白を除いて 1〜500 字","model_dir は空でない文字列","max_steps は 1〜8 の整数（空なら既定の 4）","max_seconds は 0 より大きく 600 以下の数（空なら送らない）","tools は許可した名前の配列（空でもよい。省略すると既定の道具が全部使えてしまうため、必ず送る）"],"datasets・model_dirs は一行一つの一覧（空なら送らない）。選んだ道具が要る一覧が空なら誤り"],"引数":{"v":"{goal, model_dir, max_steps, max_seconds, tools(配列), datasets, model_dirs}"},"戻り値":"{ok, req, errors}"}
  function validateAgent(v) {
    var errors = {};
    var req = {};
    var goal = typeof v.goal === "string" ? v.goal.trim() : "";
    if (goal === "") { errors.goal = "目標を入力してください"; }
    else if (goal.length > MAX_GOAL) { errors.goal = "目標は " + MAX_GOAL + " 字までにしてください"; }
    else { req.goal = goal; }
    var model = typeof v.model_dir === "string" ? v.model_dir.trim() : "";
    if (model === "") { errors.model_dir = "N-gram の成果物のフォルダを指定してください"; } else { req.model_dir = model; }
    var steps = v.max_steps === undefined || String(v.max_steps).trim() === "" ? DEFAULT_STEPS : toInt(v.max_steps);
    if (steps === null || steps < 1 || steps > MAX_STEPS) { errors.max_steps = "最大の手数は 1 から " + MAX_STEPS + " の整数にしてください"; } else { req.max_steps = steps; }
    if (v.max_seconds !== undefined && v.max_seconds !== null && String(v.max_seconds).trim() !== "") {
      var sec = toNum(v.max_seconds);
      if (sec === null || sec <= 0 || sec > MAX_SECONDS) { errors.max_seconds = "最大の秒数は 0 より大きく " + MAX_SECONDS + " 以下の数にしてください"; } else { req.max_seconds = sec; }
    }
    var allowed = shownTools.map(function (t) { return t.name; });
    if (!Array.isArray(v.tools) || v.tools.some(function (n) { return allowed.indexOf(n) < 0; })) { errors.tools = "道具は一覧にあるものだけ選べます"; }
    else { req.tools = allowed.filter(function (n) { return v.tools.indexOf(n) >= 0; }); }
    var lists = { datasets: toList(v.datasets), model_dirs: toList(v.model_dirs) };
    Object.keys(lists).forEach(function (k) {
      if (lists[k] === null) { errors[k] = k + " は一行に一つのパスで書いてください"; }
      else if (lists[k].length) { req[k] = lists[k]; }
    });
    if (req.tools) {
      shownTools.forEach(function (t) {
        if (req.tools.indexOf(t.name) < 0) { return; }
        (t.needs || []).forEach(function (k) {
          if (lists[k] !== null && lists[k].length === 0 && !errors[k]) { errors[k] = t.name + " を使うには " + k + " を一行に一つ入力してください"; }
        });
      });
    }
    return Object.keys(errors).length ? { ok: false, req: {}, errors: errors } : { ok: true, req: req, errors: {} };
  }

  // {"責務":"ステップ一件を表示用の文字列にする","引数":{"step":"{kind, action, observation}"},"戻り値":"{kind, action, observation} の文字列（欠けは空）"}
  function describeStep(step) {
    var s = step && typeof step === "object" ? step : {};
    var act = s.action === undefined || s.action === null ? "" : (typeof s.action === "string" ? s.action : JSON.stringify(s.action));
    var obs = s.observation === undefined || s.observation === null ? "" : (typeof s.observation === "string" ? s.observation : JSON.stringify(s.observation));
    return { kind: String(s.kind === undefined ? "" : s.kind), action: act, observation: obs };
  }

  // {"責務":"結果の状態を一行の説明にする（中断された結果は「中断」と出す。W41）","引数":{"r":"agent_run の結果"},"戻り値":"文字列"}
  function describeResult(r) {
    var n = r && Array.isArray(r.steps) ? r.steps.length : 0;
    if (!r) { return "結果がありません"; }
    if (r.status === "final") { return "完了（" + n + " ステップ）。答え: " + (r.answer === null || r.answer === undefined ? "" : r.answer); }
    if (r.status === "max_steps") { return "手数の上限で止まりました（" + n + " ステップ）"; }
    if (r.status === "budget") { return "時間の上限で止まりました（" + n + " ステップ）"; }
    if (r.status === "interrupted") { return "中断（" + n + " ステップ）"; }
    return "状態: " + r.status + "（" + n + " ステップ）";
  }

  // {"責務":"結果を保存用の文字列にする。画面に出している一行の説明と、ステップごとの種類・行動・観察を並べる","引数":{"r":"agent_run の結果"},"戻り値":"テキスト（UTF-8 の改行つき）"}
  function buildResultText(r) {
    var lines = [describeResult(r), ""];
    (Array.isArray(r && r.steps) ? r.steps : []).forEach(function (step, i) {
      var d = describeStep(step);
      lines.push("[" + (i + 1) + "] " + d.kind);
      if (d.action !== "") { lines.push("行動: " + d.action); }
      if (d.observation !== "") { lines.push("観察: " + d.observation); }
      lines.push("");
    });
    return lines.join("\n");
  }

  // {"責務":"表示中の結果を、テキストファイルとしてダウンロードさせる（Blob と a 要素の download を使う）","引数":{},"副作用":"ダウンロードを一度起こし、作ったURLを後で解放する"}
  function saveResult() {
    if (!lastResult) { return; }
    var text = buildResultText(lastResult);
    var blob = new Blob([text], { type: "text/plain;charset=utf-8" });
    var url = URL.createObjectURL(blob);
    var now = new Date();
    var pad = function (n) { return (n < 10 ? "0" : "") + n; };
    var stamp = now.getFullYear() + pad(now.getMonth() + 1) + pad(now.getDate()) + "-" + pad(now.getHours()) + pad(now.getMinutes()) + pad(now.getSeconds());
    var a = document.createElement("a");
    a.href = url;
    a.download = "agent-result-" + stamp + ".txt";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(url); }, 0);
  }

  // {"責務":"ステップの一覧を順に表示する（textContent で入れる）","引数":{"steps":"agent_run の steps"},"副作用":"一覧の表示を作り直す"}
  function renderSteps(steps) {
    var ol = document.getElementById("a-steps-list");
    ol.textContent = "";
    (Array.isArray(steps) ? steps : []).forEach(function (step) {
      var d = describeStep(step);
      var li = document.createElement("li");
      var k = document.createElement("span");
      k.className = "kind";
      k.textContent = d.kind;
      li.appendChild(k);
      [["行動", d.action], ["観察", d.observation]].forEach(function (p) {
        if (p[1] === "") { return; }
        var pre = document.createElement("pre");
        pre.textContent = p[0] + ": " + p[1];
        li.appendChild(pre);
      });
      ol.appendChild(li);
    });
  }

  // {"責務":"POST /ops/<name> を呼ぶ。401 の時はトークン欄を出す。signal が中断されたら fetch を止める","引数":{"name":"op の名前","req":"検査済みの要求","signal":"AbortSignal（省略可）"},"戻り値":"Promise。応答の辞書、または例外（message に理由。中断は name が AbortError）"}
  function callOp(name, req, signal) {
    var headers = { "Content-Type": "application/json" };
    if (token) { headers.Authorization = "Bearer " + token; }
    var opts = { method: "POST", headers: headers, body: JSON.stringify(req) };
    if (signal) { opts.signal = signal; }
    return fetch("/ops/" + name, opts).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (doc) {
        if (r.status === 401) { document.getElementById("token-box").hidden = false; throw new Error("認証が必要です。トークンを入力してください"); }
        if (!r.ok) { throw new Error((doc && doc.error) || "失敗しました（" + r.status + "）"); }
        return doc;
      });
    }, function (e) {
      if (e && e.name === "AbortError") { throw e; }
      throw new Error("接続が切れました");
    });
  }

  // {"責務":"実行中の agent_run を、サーバーの中断 op（agent_interrupt）で次の段の前に止めるよう頼む。結果は受け取り、「中断」と表示する（W41）","引数":{},"副作用":"POST /ops/agent_interrupt を呼ぶ。送れなければ停止ボタンを戻す"}
  function stopRun() {
    if (!busy || !currentRunId) { return; }
    var status = document.getElementById("a-status");
    status.className = "status";
    status.textContent = "中断を送っています…（次の段で止まります）";
    document.getElementById("a-stop").disabled = true;
    callOp("agent_interrupt", { run_id: currentRunId }).then(function (doc) {
      if (doc && doc.accepted === true) { status.textContent = "中断を受け付けました（次の段で止まります）"; return; }
      // 受け付けられなかった時は、すでに終わった実行か登録前の実行。停止ボタンを戻す
      status.textContent = "中断できませんでした（実行中ではありません）";
      document.getElementById("a-stop").disabled = false;
    }).catch(function (e) {
      status.textContent = "中断を送れませんでした: " + String(e.message || e);
      status.className = "status error";
      document.getElementById("a-stop").disabled = false;
    });
  }

  // {"責務":"画面の入力を集める","戻り値":"validateAgent に渡す辞書"}
  function readForm() {
    var tools = [];
    document.querySelectorAll("#a-tools input[type=checkbox]").forEach(function (c) { if (c.checked) { tools.push(c.value); } });
    return { goal: document.getElementById("a-goal").value, model_dir: document.getElementById("a-model").value,
      max_steps: document.getElementById("a-steps").value, max_seconds: document.getElementById("a-seconds").value, tools: tools,
      datasets: document.getElementById("a-datasets").value, model_dirs: document.getElementById("a-model-dirs").value };
  }

  // {"責務":"検査の誤りを表示する","引数":{"errors":"項目名→文の辞書"},"副作用":"誤りの一覧と aria-invalid を更新する"}
  function showErrors(errors) {
    var ul = document.getElementById("a-errors");
    ul.textContent = "";
    var ids = { goal: "a-goal", model_dir: "a-model", max_steps: "a-steps", max_seconds: "a-seconds", datasets: "a-datasets", model_dirs: "a-model-dirs" };
    Object.keys(ids).forEach(function (k) { document.getElementById(ids[k]).setAttribute("aria-invalid", errors[k] ? "true" : "false"); });
    Object.keys(errors).forEach(function (k) { var li = document.createElement("li"); li.textContent = errors[k]; ul.appendChild(li); });
  }

  // {"責務":"フォームの送信。検査を通った時だけ agent_run を呼び、結果のステップを表示する","引数":{"ev":"submit イベント"},"副作用":"POST /ops/agent_run を呼び、表示を更新する"}
  function onSubmit(ev) {
    ev.preventDefault();
    if (busy) { return; }
    var chk = validateAgent(readForm());
    showErrors(chk.errors);
    if (!chk.ok) { return; }
    busy = true;
    controller = typeof AbortController === "function" ? new AbortController() : null;
    chk.req.run_id = newRunId();
    currentRunId = chk.req.run_id;
    document.getElementById("a-run").disabled = true;
    document.getElementById("a-stop").disabled = false;
    document.getElementById("a-stop").hidden = false;
    var status = document.getElementById("a-status");
    status.className = "status";
    status.textContent = "実行しています…";
    callOp("agent_run", chk.req, controller ? controller.signal : undefined).then(function (doc) {
      var r = (doc && doc.result) || {};
      renderSteps(r.steps);
      document.getElementById("a-result").textContent = describeResult(r);
      lastResult = r;
      document.getElementById("a-save").disabled = false;
      status.textContent = "";
    }).catch(function (e) {
      if (e && e.name === "AbortError") {
        // 停止した時は結果を受け取らない。前の結果は保存しないよう外す
        lastResult = null;
        document.getElementById("a-save").disabled = true;
        document.getElementById("a-result").textContent = "停止しました（結果は受け取っていません）";
        renderSteps([]);
        status.textContent = "停止済み";
        status.className = "status";
        return;
      }
      status.textContent = "失敗しました: " + String(e.message || e);
      status.className = "status error";
    }).then(function () {
      busy = false;
      controller = null;
      currentRunId = null;
      document.getElementById("a-run").disabled = false;
      document.getElementById("a-stop").hidden = true;
      document.getElementById("a-stop").disabled = true;
    });
  }

  // {"責務":"道具のチェックボックスを作る（既定は checked が真のものだけ）","副作用":"一覧の欄を作り直す"}
  function renderTools() {
    var box = document.getElementById("a-tools");
    box.textContent = "";
    shownTools.forEach(function (t) {
      var label = document.createElement("label");
      var c = document.createElement("input");
      c.type = "checkbox";
      c.value = t.name;
      c.checked = t.checked;
      label.appendChild(c);
      label.appendChild(document.createTextNode(t.label));
      box.appendChild(label);
    });
  }

  // {"責務":"サーバーの道具の名前の一覧（agent_tools）を画面の道具にする。組み込みの並び（TOOL_CHOICES）を先にし、知らない名前は後ろに名前だけで足す","引数":{"names":"道具の名前の配列"},"副作用":"shownTools を作り直し、一覧の欄を描き直す"}
  function applyToolNames(names) {
    var known = TOOL_CHOICES.filter(function (t) { return names.indexOf(t.name) >= 0; });
    var knownNames = known.map(function (t) { return t.name; });
    var extra = names.filter(function (n) { return knownNames.indexOf(n) < 0; }).map(function (n) {
      return { name: n, label: n, checked: false };
    });
    shownTools = known.concat(extra);
    renderTools();
  }

  // {"責務":"起動時に agent_tools を呼んで道具の一覧を取る。取れなければ組み込みの一覧のまま（画面は止めない）","副作用":"POST /ops/agent_tools を一度呼ぶ"}
  function loadToolNames() {
    callOp("agent_tools", {}).then(function (doc) {
      var names = doc && doc.result && Array.isArray(doc.result.tools) ? doc.result.tools : null;
      if (names && names.length && names.every(function (n) { return typeof n === "string" && n !== ""; })) { applyToolNames(names); }
    }).catch(function () { /* 組み込みの一覧を使う */ });
  }

  document.getElementById("token-box").addEventListener("submit", function (ev) {
    ev.preventDefault();
    var el = document.getElementById("token-input");
    token = el.value || null;
    el.value = "";
    document.getElementById("token-box").hidden = true;
  });
  document.getElementById("agent-form").addEventListener("submit", onSubmit);
  document.getElementById("a-save").addEventListener("click", saveResult);
  document.getElementById("a-stop").addEventListener("click", stopRun);
  renderTools();
  loadToolNames();

  window.AgentApp = { validateAgent: validateAgent, describeStep: describeStep, describeResult: describeResult, TOOL_CHOICES: TOOL_CHOICES, applyToolNames: applyToolNames, buildResultText: buildResultText };
})();
