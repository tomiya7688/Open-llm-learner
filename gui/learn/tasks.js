// Task（学習の種類）の選択（U713）。選んだ Task ごとに入力欄を出し、既存の op（judgment_train・bm25_build・ranker_train・seq2seq_train・img2txt_train・txt2img_train）へ送る。
// 存在しない op は表に載せない。送信の形は各 op の引数（dataset・out_dir ほか）にそろえる。
(function (root) {
  "use strict";

  // {"責務":"Task の表。id・名前・op・説明・入力欄の定義を持つ","フィールド":{"fields":"key・label・kind（path/int/num/select）・def・min・max・options・required"}}
  var PATH = function (key, label, ph) { return { key: key, label: label, kind: "path", placeholder: ph, required: true }; };
  var TASKS = [
    { id: "judgment", name: "文章の判断（judgment）", op: "judgment_train",
      note: "文を読んでラベルを選ぶ Task です。データは「ラベル<TAB>文」の行です。",
      fields: [PATH("dataset", "学習データ", "例: ./data/labels.tsv"), PATH("out_dir", "成果物の保存先", "例: ./models/judge"),
        { key: "epochs", label: "epochs", kind: "int", def: "5", min: 1, max: 1000 }, { key: "lr", label: "lr", kind: "num", def: "0.1" }, { key: "seed", label: "seed", kind: "int", def: "0", min: 0, max: 4294967295 }] },
    { id: "bm25", name: "規則・検索（bm25）", op: "bm25_build",
      note: "文書（1 行 1 文書）から検索の索引を作ります。学習ではなく数え上げです。",
      fields: [PATH("dataset", "文書のファイル", "例: ./data/docs.txt"), PATH("out_dir", "索引の保存先", "例: ./models/bm25"),
        { key: "k1", label: "k1（0〜10）", kind: "num", def: "1.5", min: 0, max: 10 }, { key: "b", label: "b（0〜1）", kind: "num", def: "0.75", min: 0, max: 1 }] },
    { id: "ranker", name: "規則・検索（ranker）", op: "ranker_train",
      note: "問いと候補の並べ替えを学びます。データは「問い<TAB>候補<TAB>正解（0 か 1）」の行です。",
      fields: [PATH("dataset", "学習データ", "例: ./data/rank.tsv"), PATH("out_dir", "成果物の保存先", "例: ./models/ranker"),
        { key: "epochs", label: "epochs（1〜50）", kind: "int", def: "5", min: 1, max: 50 }, { key: "lr", label: "lr（0 より大きく 1 以下）", kind: "num", def: "0.1", min: 0, max: 1, exclusiveMin: true }, { key: "seed", label: "seed", kind: "int", def: "0", min: -2147483648, max: 2147483647 }] },
    { id: "seq2seq", name: "翻訳・校正・補足（seq2seq）", op: "seq2seq_train",
      note: "入力文から出力文を作ります。データは {input, output} の JSONL です。用途は翻訳・校正・補足から選びます。",
      fields: [PATH("dataset", "学習データ", "例: ./data/pairs.jsonl"), PATH("out_dir", "成果物の保存先", "例: ./models/s2s"),
        { key: "preset", label: "用途", kind: "select", options: [["", "指定しない"]], def: "" }, // 選択肢は preset_list の一覧から作る（W10。applySeq2seqPresets）
        { key: "epochs", label: "epochs（1〜500）", kind: "int", def: "30", min: 1, max: 500 }, { key: "batch_size", label: "batch_size（1〜256）", kind: "int", def: "8", min: 1, max: 256 },
        { key: "lr", label: "lr", kind: "num", def: "0.003" }, { key: "seed", label: "seed", kind: "int", def: "0", min: -2147483648, max: 2147483647 }] },
    { id: "img2txt", name: "画像説明（img2txt）", op: "img2txt_train",
      note: "画像から説明文を作ります。データは {pixels, text} の配列の JSON です。",
      fields: [PATH("dataset", "学習データ", "例: ./data/images.json"), PATH("out_dir", "成果物の保存先", "例: ./models/i2t"),
        { key: "d_model", label: "d_model（8〜256）", kind: "int", def: "32", min: 8, max: 256 }, { key: "steps", label: "steps（1〜10000）", kind: "int", def: "50", min: 1, max: 10000 },
        { key: "lr", label: "lr", kind: "num", def: "0.01" }, { key: "seed", label: "seed", kind: "int", def: "0", min: 0, max: 4294967295 }] },
    { id: "txt2img", name: "画像生成（txt2img）", op: "txt2img_train",
      note: "注意: これは画像生成です。入力は文から画像を作る {text, pixels} の配列で、画像説明（画像→文）とは入力の向きと欄が違います。画像は小さい画素の列として扱います。",
      fields: [PATH("dataset", "学習データ", "例: ./data/gen.json"), PATH("out_dir", "成果物の保存先", "例: ./models/t2i"),
        { key: "d_model", label: "d_model（8〜64。n_head で割り切れる値）", kind: "int", def: "32", min: 8, max: 64 }, { key: "n_layer", label: "n_layer（1〜4）", kind: "int", def: "2", min: 1, max: 4 },
        { key: "n_head", label: "n_head（1〜8）", kind: "int", def: "2", min: 1, max: 8 }, { key: "steps", label: "steps（1〜2000）", kind: "int", def: "200", min: 1, max: 2000 },
        { key: "lr", label: "lr", kind: "num", def: "0.003" }] },
  ];

  // {"責務":"id から Task を探す","引数":{"id":"Task の id"},"戻り値":"Task か undefined"}
  function findTask(id) { return TASKS.filter(function (t) { return t.id === id; })[0]; }

  // {"責務":"入力欄の値の文字列から、要求（req）を作る。不正な値は送らず errors に理由を入れる","処理":["必須の欄が空なら理由を入れる","整数・数値を検査して数にする","範囲外・空の任意欄は、範囲外なら理由・空なら省く"],"引数":{"id":"Task の id","values":"{key: 文字列}"},"戻り値":"{ok, op, req, errors}。errors は {key: 理由}"}
  function buildRequest(id, values) {
    var task = findTask(id);
    if (!task) { return { ok: false, op: null, req: {}, errors: { task: "未知の Task です" } }; }
    var req = {}, errors = {};
    task.fields.forEach(function (f) {
      var raw = String((values || {})[f.key] === undefined ? "" : values[f.key]).trim();
      if (raw === "") {
        if (f.required) { errors[f.key] = f.label + "を入力してください"; }
        return;
      }
      if (f.kind === "path" || f.kind === "select") { req[f.key] = raw; return; }
      var n = Number(raw);
      var bad = !/^[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?$/.test(raw) || !isFinite(n);
      if (!bad && f.kind === "int") { bad = !/^[-+]?\d+$/.test(raw) || !Number.isSafeInteger(n); }
      if (!bad && f.min !== undefined) { bad = f.exclusiveMin ? n <= f.min : n < f.min; }
      if (!bad && f.max !== undefined && n > f.max) { bad = true; }
      if (!bad && f.kind === "num" && f.min === undefined && n <= 0) { bad = true; } // lr は正
      if (bad) { errors[f.key] = f.label + "の値が不正です"; return; }
      req[f.key] = n;
    });
    return { ok: Object.keys(errors).length === 0, op: task.op, req: req, errors: errors };
  }

  // {"責務":"成功の結果（res.result）から、画面に出す行を作る","引数":{"result":"op の戻り値の辞書"},"戻り値":"文字列の配列（成果物の場所・数値の指標）"}
  function resultLines(result) {
    var lines = [];
    if (!result || typeof result !== "object") { return lines; }
    if (typeof result.out_dir === "string") { lines.push("成果物の場所: " + result.out_dir); }
    Object.keys(result).forEach(function (k) {
      if (k === "out_dir") { return; }
      var v = result[k];
      if (typeof v === "number") { lines.push(k + ": " + String(Math.round(v * 10000) / 10000)); }
      else if (typeof v === "string") { lines.push(k + ": " + v); }
    });
    return lines;
  }

  // 翻訳・校正・補足の用途（seq2seq の preset の元になる用途の id）。選択肢は各用途の -fast・既定・-careful から作る（W10）
  var SEQ2SEQ_BASES = ["translate", "proofread", "annotate"];

  // {"責務":"プリセットの一覧から、翻訳・校正・補足の選択肢を作る（W10）。用途ごとに試す（-fast）・既定・慎重（-careful）の順に、一覧にある項目だけを並べる","処理":["先頭に「指定しない」（空の値）を置く","用途（SEQ2SEQ_BASES）ごとに -fast・既定・-careful の id を順に見る","一覧に同じ id がある項目だけ、値を id・表示を purpose にして足す"],"引数":{"presets":"preset_list の presets（id と purpose の項目の配列）"},"戻り値":"[値, 表示] の配列","副作用":"なし"}
  function presetOptions(presets) {
    var list = Array.isArray(presets) ? presets : [];
    var byId = {};
    list.forEach(function (p) { if (p && typeof p.id === "string") { byId[p.id] = p; } });
    var options = [["", "指定しない"]];
    SEQ2SEQ_BASES.forEach(function (base) {
      [base + "-fast", base, base + "-careful"].forEach(function (id) {
        if (byId[id]) { options.push([id, byId[id].purpose || id]); }
      });
    });
    return options;
  }

  // {"責務":"preset_list の一覧で、seq2seq の用途欄（preset）の選択肢を差し替える（W10）","処理":["seq2seq の Task と preset の欄を探す","presetOptions で選択肢を作って欄に入れる"],"引数":{"presets":"preset_list の presets"},"戻り値":"差し替えた選択肢の配列。seq2seq が無ければ空の配列","副作用":"TASKS の seq2seq の preset 欄の options を書き換える"}
  function applySeq2seqPresets(presets) {
    var task = findTask("seq2seq");
    var field = task ? task.fields.filter(function (f) { return f.key === "preset"; })[0] : undefined;
    if (!field) { return []; }
    field.options = presetOptions(presets);
    return field.options;
  }

  // {"責務":"表示中の用途欄（task-f-preset）の選択肢を、差し替えた選択肢で作り直す（W10）。選んでいた値が無ければ「指定しない」になる","副作用":"task-f-preset の option を書き換える"}
  function refreshPresetSelect() {
    var el = document.getElementById("task-f-preset");
    var task = findTask("seq2seq");
    var field = task ? task.fields.filter(function (f) { return f.key === "preset"; })[0] : undefined;
    if (!el || !field) { return; }
    var keep = el.value;
    el.textContent = "";
    field.options.forEach(function (o) { var op = document.createElement("option"); op.value = o[0]; op.textContent = o[1]; el.appendChild(op); });
    el.value = keep;
  }

  var api = { TASKS: TASKS, findTask: findTask, buildRequest: buildRequest, resultLines: resultLines, presetOptions: presetOptions, applySeq2seqPresets: applySeq2seqPresets };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.OllLearnTasks = api;
  if (typeof document === "undefined") { return; }

  // {"責務":"選んだ Task の入力欄と説明を描き直す","副作用":"#task-fields・#task-note を書き換え、状態・結果・対処文を消す"}
  function renderFields() {
    var task = findTask(document.getElementById("task-select").value);
    var box = document.getElementById("task-fields");
    box.textContent = "";
    document.getElementById("task-note").textContent = task ? task.note : "";
    ["task-status", "task-result"].forEach(function (i) { document.getElementById(i).textContent = ""; });
    var hint = document.getElementById("task-hint"); hint.textContent = ""; hint.hidden = true;
    if (!task) { return; }
    task.fields.forEach(function (f) {
      var label = document.createElement("label");
      label.setAttribute("for", "task-f-" + f.key);
      label.textContent = f.label;
      var input;
      if (f.kind === "select") {
        input = document.createElement("select");
        f.options.forEach(function (o) { var op = document.createElement("option"); op.value = o[0]; op.textContent = o[1]; input.appendChild(op); });
        input.value = f.def;
      } else {
        input = document.createElement("input");
        input.type = "text";
        input.autocomplete = "off";
        if (f.kind !== "path") { input.inputMode = f.kind === "int" ? "numeric" : "decimal"; input.value = f.def || ""; }
        if (f.placeholder) { input.placeholder = f.placeholder; }
      }
      input.id = "task-f-" + f.key;
      box.appendChild(label); box.appendChild(input);
    });
  }

  var TASK_STOP_NOTE = "途中で止めました。ここまでの成果物は保存されています。"; // 停止で終わった Task 学習の表示
  var taskStopBtn = null; // 「止める」ボタン（一つだけ作って使い回す）
  var taskRunning = false; // Task の学習が今走っているか（遅れて届いた応答の上書きを防ぐ）

  // {"責務":"Task の学習のうち、POST /ops/stop で止められる op かを判定する（ranker・seq2seq・img2txt の学習）","引数":{"op":"op の名前"},"戻り値":"止められるなら true","副作用":"なし"}
  function stoppableOp(op) { return op === "ranker_train" || op === "seq2seq_train" || op === "img2txt_train"; }

  // {"責務":"実行中の Task 学習の保存先へ POST /ops/stop を送る（app.js の sendStop と同じ宛先・形。その関数は窓口に出ていないため、ここで送る）","処理":["out_dir を JSON で送る","401 は認証が必要と返す","拒否・失敗は理由の例外にする"],"引数":{"out":"学習の保存先（out_dir）"},"戻り値":"Promise<応答の辞書>。送れない・拒否は例外","副作用":"通信","エラー":"401・拒否・通信失敗は例外として返す"}
  function sendTaskStop(out) {
    return fetch("/ops/stop", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ out_dir: out }) }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (doc) {
        if (r.status === 401) { throw new Error("認証が必要です。学習の画面でトークンを入力してから止めてください"); }
        if (!r.ok) { throw new Error(doc.error || ("停止に失敗しました（" + r.status + "）")); }
        return doc;
      });
    });
  }

  // {"責務":"「止める」ボタン（danger）を一つだけ作り、進捗の欄の直後に入れる（あれば使い回す）","戻り値":"ボタンの要素","副作用":"DOM に要素を一つ足す（最初の一度だけ）"}
  function taskStopButton() {
    if (taskStopBtn) { return taskStopBtn; }
    taskStopBtn = document.createElement("button");
    taskStopBtn.type = "button";
    taskStopBtn.className = "danger";
    taskStopBtn.textContent = "止める";
    taskStopBtn.hidden = true;
    var prog = document.getElementById("task-progress");
    prog.parentNode.insertBefore(taskStopBtn, prog.nextSibling);
    return taskStopBtn;
  }

  // {"責務":"Task の学習が走り始めた時、「止める」ボタンを出し、押すと同じ保存先へ停止を送る","引数":{"out":"学習の保存先（out_dir）"},"戻り値":"なし","処理":["ボタンを出して押せるようにする","押したら sendTaskStop(out) を呼び、受け付けの有無を状態の欄に出す"],"副作用":"ボタンの表示と押下の登録。押すと通信","エラー":"送れない・拒否は状態の欄に理由を出し、ボタンを押せるに戻す"}
  function showTaskStop(out) {
    var btn = taskStopButton();
    taskRunning = true;
    btn.hidden = false;
    btn.disabled = false;
    btn.onclick = function () {
      var statusEl = document.getElementById("task-status");
      btn.disabled = true;
      sendTaskStop(out).then(function (doc) {
        if (!taskRunning) { return; } // 応答より先に学習が終わっていたら、終了の表示を上書きしない
        statusEl.textContent = doc.accepted ? "停止を要求しました。次の区切りで止まります…" : "実行中の処理が見つかりません";
        statusEl.className = "status";
      }).catch(function (e) {
        if (!taskRunning) { return; }
        statusEl.textContent = String((e && e.message) || e);
        statusEl.className = "status error";
        btn.disabled = false;
      });
    };
  }

  // {"責務":"Task の学習が終わった時、「止める」ボタンを隠して押せない状態にする","戻り値":"なし","副作用":"ボタンを隠し、押下の登録を外す"}
  function hideTaskStop() {
    taskRunning = false;
    if (taskStopBtn) { taskStopBtn.hidden = true; taskStopBtn.disabled = true; taskStopBtn.onclick = null; }
  }

  // {"責務":"Task の選択欄を作り、送信を既存の op へつなぐ","副作用":"DOM の構築・イベントの登録・POST /ops/<op>"}
  function init() {
    var sel = document.getElementById("task-select");
    if (!sel) { return; }
    TASKS.forEach(function (t) { var o = document.createElement("option"); o.value = t.id; o.textContent = t.name; sel.appendChild(o); });
    sel.addEventListener("change", renderFields);
    renderFields();
    // 用途の選択肢を preset_list から作る（W10）。取得できない時は「指定しない」だけを出す
    if (typeof root.OllLearnCallOp === "function") {
      root.OllLearnCallOp("preset_list", {}).then(function (res) {
        applySeq2seqPresets(res && res.presets);
        refreshPresetSelect();
      }).catch(function () { /* 一覧が取れない時は既定の「指定しない」のまま */ });
    }
    document.getElementById("task-form").addEventListener("submit", function (ev) {
      ev.preventDefault();
      var task = findTask(sel.value);
      var statusEl = document.getElementById("task-status"), hintEl = document.getElementById("task-hint"), list = document.getElementById("task-result");
      var values = {};
      task.fields.forEach(function (f) { values[f.key] = document.getElementById("task-f-" + f.key).value; });
      var chk = buildRequest(task.id, values);
      hintEl.textContent = ""; hintEl.hidden = true; list.textContent = "";
      if (!chk.ok) {
        statusEl.textContent = Object.keys(chk.errors).map(function (k) { return chk.errors[k]; }).join(" / ");
        statusEl.className = "status error";
        return; // 不正な値は送らない
      }
      var btn = document.getElementById("task-start");
      btn.disabled = true;
      statusEl.textContent = "実行中です…"; statusEl.className = "status";
      var prog = document.getElementById("task-progress"); // 進捗の一行（N301）。実行中だけ出す
      prog.textContent = ""; prog.hidden = true;
      var stopped = false; // 途中で止めた学習か（stopped の EVENT か、結果の stopped で判定）
      var stopOut = stoppableOp(chk.op) ? chk.req.out_dir : null; // 止められる学習（ranker・seq2seq・img2txt）の保存先
      if (stopOut !== null) { showTaskStop(stopOut); }
      root.OllLearnCallOp(chk.op, chk.req, function (ev) { // 進捗の EVENT を一行に出す（届かなければ何も出ない）
        if (ev && ev.name === "stopped") { stopped = true; statusEl.textContent = TASK_STOP_NOTE; statusEl.className = "status"; }
        var line = root.OllProgressView ? root.OllProgressView.progressLineText(ev) : "";
        if (line !== "") { prog.textContent = line; prog.hidden = false; }
      }).then(function (res) {
        var isStopped = stopped || !!(res && res.result && res.result.stopped);
        statusEl.textContent = isStopped ? TASK_STOP_NOTE : task.name + " が完了しました。";
        resultLines(res && res.result).forEach(function (l) { var li = document.createElement("li"); li.textContent = l; list.appendChild(li); });
      }).catch(function (e) {
        statusEl.textContent = String((e && e.message) || e);
        statusEl.className = "status error";
        if (e && typeof e.hint === "string" && e.hint) { hintEl.textContent = e.hint; hintEl.hidden = false; } // 既存の対処文の欄（U542）
      }).then(function () { btn.disabled = false; prog.textContent = ""; prog.hidden = true; hideTaskStop(); });
    });
  }
  init();
})(typeof window !== "undefined" ? window : globalThis);
