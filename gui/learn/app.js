// 学習画面（U397）。POST /ops/train・/ops/evaluate を呼ぶ。値は trainer.py の既定と検査（settings）に合わせ、不正な値は送らない。
// トークンは入力欄からメモリに持つだけで、保存しない。成果物の一覧は保存先の文字列だけを localStorage に覚える。
(function () {
  "use strict";

  var LIST_KEY = "oll-learn-artifacts"; // 成果物の保存先の一覧（秘密は入れない）
  var NIGHT_REVIEW_PRESET = "夜間コードレビュー"; // 夜間コードレビューの組の名前。core/cmd/mods/train/night_review.py の PRESET_NAME と同じ文字列にする（試験 tools/gui/test_night_preset_ui.js が一致を確かめる）
  var MAX_SEED = 4294967295; // trainer.MAX_SEED と同じ上限（32bit）
  var TRIAL_MAX_TOKENS = 64; // 試し打ちの続きの長さの上限（serve_main.TRIAL_MAX_TOKENS と同じ）
  var TRIAL_MAX_CHARS = 500; // 試し打ちの入力文字数の上限（serve_main.TRIAL_MAX_CHARS と同じ）
  var token = null; // メモリだけ。保存しない
  var busy = false;
  var runningOut = null; // 実行中の学習の保存先（停止ボタンが宛先に使う。U482）
  var stopSentFor = null; // 今の学習で停止を送った保存先。同じ学習に二度送らないため（U489）
  var trainEvents = []; // 今の学習の EVENT 行の列。経過時間と損失の推移の表示に使う（U1202）
  var cancelCtl = null; // 取り消せる処理（評価・比較・取得）の AbortController。学習には使わない（N301）
  var cancelLabel = ""; // 取り消しの文に出す処理の名前
  var progressId = null; // 取り消せる処理の経過を出す欄の id（無ければ null）
  var progressTimer = null; // 経過を一秒ごとに書き換える時計
  var progressExtra = ""; // 評価の進み具合の一行（progress_status_op の応答から作る。経過の欄に足す）
  var pollTimer = null; // 評価の進み具合を 2 秒ごとに読む時計（job_id が分かっている評価の間だけ動く）
  var pollBusy = false; // 進み具合の読み取りが返るまで次を呼ばない印
  var lastEval = null; // 直近の評価の結果（evaluate の result）。学習の損失と並べて出す（W4）
  var continueBase = null; // 続きを学習する元の成果物の保存先（一覧の「続きを学習の元にする」で選ぶ。U1202）

  var LOCALITY_WARNING = "外部へ送る設定が有効です。学習に使う文章が外部へ送られる可能性があります。"; // core/cmd/mods/train/data_locality.py の LOCALITY_WARNING と同じ文字列にする（試験 tools/gui/test_learn_locality.js が一致を確かめる）
  var EXTERNAL_SEND_SETTINGS = []; // data_locality.py の EXTERNAL_SEND_SETTINGS と同じ（現行は空）。試験が一致を確かめる。新しい経路は作らない

  // {"責務":"外部へ送る設定の有無から、画面に出す警告の文言を返す（data_locality.external_send_warning と同じ判定）","処理":["引数が無ければ既定の一覧（EXTERNAL_SEND_SETTINGS）を使う","一覧が空なら空文字を返す","一覧が一つでもあれば警告の文言を返す"],"引数":{"settings":"有効な外部送信の設定の名前の配列。省略時は既定の一覧"},"戻り値":"文字列。外部へ送る設定が無ければ空文字","副作用":{"画面":"なし"},"エラー":"なし"}
  function localityWarning(settings) {
    // 引数が無ければ既定の一覧で判定する
    var list = settings || EXTERNAL_SEND_SETTINGS;
    // 一つでも有効な設定があれば警告を返す
    return list.length > 0 ? LOCALITY_WARNING : "";
  }

  // {"責務":"学習の画面の機密の表示の行（locality-note）に警告を出す。警告が空なら行を隠す（何も出さない）","処理":["警告の文言を求める","文言を行に入れる","文言が空なら行を隠す"],"引数":{"settings":"有効な外部送信の設定の名前の配列。省略時は既定の一覧"},"戻り値":"表示した文言（空なら何も出していない）","副作用":{"画面":"locality-note の文言と表示を変える"},"エラー":"行が無ければ何もしない"}
  function renderLocality(settings) {
    var el = document.getElementById("locality-note");
    var text = localityWarning(settings);
    // 行が無い画面では何もしない
    if (!el) { return text; }
    el.textContent = text;
    el.hidden = text === "";
    return text;
  }

  // {"責務":"学習の画面の機密の表示（U1316）。外部送信の判定を utility_external_send_warning_op に問い、警告があれば locality-note に出す。外部へ送る設定が無ければ何も出さない","処理":["EXTERNAL_SEND_SETTINGS を active_settings にして op を呼ぶ","応答の warning（result の中でもよい）を locality-note に出す","文言が空なら行を隠す","通信に失敗したら画面の判定（renderLocality）で代える"],"引数":{},"戻り値":"Promise。表示した文言","副作用":{"画面":"locality-note の文言と表示を変える","通信":"POST /ops/utility_external_send_warning_op"},"エラー":"通信や応答の失敗は画面の判定で代え、例外は投げない"}
  function showPrivacyNotice() {
    var el = document.getElementById("locality-note");
    return callOp("utility_external_send_warning_op", { active_settings: EXTERNAL_SEND_SETTINGS.slice() }).then(function (res) {
      // 応答が result の中に入る時と、そのまま入る時の両方を読む
      var payload = res && res.result !== undefined ? res.result : res;
      var text = payload && typeof payload.warning === "string" ? payload.warning : "";
      if (el) { el.textContent = text; el.hidden = text === ""; }
      return text;
    }).catch(function () { return renderLocality(); });
  }

  // {"責務":"文字列が整数を表すか調べて数にする（安全な整数の範囲だけ。桁が多すぎる値は Infinity や丸めにせず拒否する。U491）","処理":["整数の書式（符号と数字だけ）でなければ null","Number.isSafeInteger でなければ null（Infinity や 2 の 53 乗を超える丸めを送らない）"],"引数":{"s":"入力の文字列"},"戻り値":"整数。整数でなければ null"}
  function toInt(s) {
    var t = String(s).trim();
    if (!/^-?\d+$/.test(t)) { return null; }
    var n = Number(t);
    return Number.isSafeInteger(n) ? n : null;
  }

  // {"責務":"文字列が有限の小数を表すか調べて数にする","引数":{"s":"入力の文字列"},"戻り値":"数。数でなければ null"}
  function toNum(s) {
    var t = String(s).trim();
    if (t === "" || !/^[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?$/.test(t)) { return null; }
    var n = Number(t);
    return isFinite(n) ? n : null;
  }

  // {"責務":"学習の入力（フォームの値）を trainer.settings の検査に合わせて確かめ、送る要求を作る。学習の種類（kind）が ngram・gru の時はそれを arch に入れ、空なら構造（arch）の欄の値（transformer・lstm・ngram・gru）を使う。夜間コードレビューの組（review_preset）は選んだ時だけ入れる","処理":["arch は transformer・lstm・ngram・gru のどれか（kind が空でない時は kind の検査を先に行い、req.arch に kind を入れる）"],"引数":{"v":"{dataset,out_dir,arch,kind,steps,batch_size,lr,seed,valid_fraction,d_model,n_layer,n_head,context,device,precision} の文字列（kind は省略可）"},"戻り値":"{ok, req, errors}。errors は {項目名: 理由}。ok が偽なら req は空"}
  function validateTrain(v) {
    var errors = {};
    var req = {};
    ["dataset", "out_dir"].forEach(function (k) {
      if (typeof v[k] !== "string" || v[k].trim() === "") { errors[k] = k + " は空でない文字列で指定してください"; } else { req[k] = v[k].trim(); }
    });
    // 学習の種類（kind）が ngram か gru の時は、その値を arch に入れる。空（既定・欄が無い時を含む）の時は従来どおり arch の欄（transformer・lstm）を検査して使う
    var kindText = typeof v.kind === "string" ? v.kind.trim() : "";
    if (kindText !== "" && ["ngram", "gru"].indexOf(kindText) < 0) {
      errors.kind = "学習の種類は ngram か gru にしてください";
    } else if (kindText !== "") {
      req.arch = kindText;
    } else if (["transformer", "lstm", "ngram", "gru"].indexOf(v.arch) < 0) {
      errors.arch = "arch は transformer・lstm・ngram・gru のどれかにしてください";
    } else {
      req.arch = v.arch;
    }
    if (["auto", "cpu", "cuda"].indexOf(v.device) < 0) { errors.device = "device は auto、cpu、cuda のどれかにしてください"; } else { req.device = v.device; }
    if (["fp32", "bf16"].indexOf(v.precision) < 0) { errors.precision = "precision は fp32 か bf16 にしてください"; } else { req.precision = v.precision; }
    var limits = { steps: 1000000, batch_size: Infinity, d_model: Infinity, n_layer: Infinity, n_head: Infinity, context: 1024 };
    Object.keys(limits).forEach(function (k) {
      var n = toInt(v[k]);
      if (n === null || n < 1) { errors[k] = k + " は 1 以上の整数で指定してください"; }
      else if (n > limits[k]) { errors[k] = k + " は " + limits[k] + " 以下にしてください"; }
      else { req[k] = n; }
    });
    if (v.resume === true) { req.resume = true; } // チェックポイントから続きを学習する（U482）
    // seed は空（空白だけを含む）なら送らず、学習の既定の 0 を使う。値があれば 0 以上の整数だけを req.seed に入れる（負・小数・文字は拒否）
    if (typeof v.seed === "string" && v.seed.trim() === "") { /* 空の seed は送らない */ }
    else {
      var seed = toInt(v.seed);
      if (seed === null || seed < 0 || seed > MAX_SEED) { errors.seed = "seed は 0 から " + MAX_SEED + " までの整数で指定してください"; } else { req.seed = seed; }
    }
    var lr = toNum(v.lr);
    if (lr === null || !(lr > 0 && lr < 1)) { errors.lr = "lr は 0 より大きく 1 未満の数にしてください"; } else { req.lr = lr; }
    var vf = toNum(v.valid_fraction);
    if (vf === null || !(vf >= 0 && vf < 0.5)) { errors.valid_fraction = "valid_fraction は 0 以上 0.5 未満にしてください"; } else { req.valid_fraction = vf; }
    if (req.d_model && req.n_head && !errors.d_model && !errors.n_head && req.d_model % req.n_head !== 0) {
      errors.d_model = "d_model は n_head で割り切れる値にしてください";
    }
    validateAdvanced(v, req, errors);
    validateRunWindow(v, req, errors);
    // 夜間コードレビューの組を選んだ時だけ review_preset を入れる。空（組を使わない）の時はキーを入れない（従来の要求と同じ）
    if (v.review_preset === NIGHT_REVIEW_PRESET) { req.review_preset = NIGHT_REVIEW_PRESET; }
    else if (v.review_preset !== undefined && v.review_preset !== "") { errors.review_preset = "組は「" + NIGHT_REVIEW_PRESET + "」か、使わない（空）にしてください"; }
    return Object.keys(errors).length ? { ok: false, req: {}, errors: errors } : { ok: true, req: req, errors: {} };
  }

  // {"責務":"LoRA・チェックポイントの詳細設定（U554）を trainer.settings の検査に合わせて確かめる。項目が無い（undefined）入力は検査せず、既定と同じ値は req に入れない","処理":["lora_rank は 0 から d_model までの整数","lora_target は head か all（all は transformer だけ）","checkpoint_every は 0 以上、checkpoint_keep_last は 1 以上の整数","誤りは errors に入れ、req には入れない"],"引数":{"v":"フォームの値","req":"送る要求（更新する）","errors":"誤りの辞書（更新する）"},"戻り値":"なし"}
  function validateAdvanced(v, req, errors) {
    var rank = null;
    if (v.lora_rank !== undefined) {
      rank = toInt(v.lora_rank);
      var dm = req.d_model;
      if (rank === null || rank < 0) { errors.lora_rank = "lora_rank は 0（LoRA を使わない）以上の整数にしてください"; }
      else if (dm && rank > dm) { errors.lora_rank = "lora_rank は d_model（" + dm + "）以下にしてください"; }
      else if (rank > 0) { req.lora_rank = rank; }
    }
    if (v.lora_target !== undefined) {
      if (["head", "all"].indexOf(v.lora_target) < 0) { errors.lora_target = "lora_target は head か all にしてください"; }
      else if (v.lora_target === "all" && req.arch && req.arch !== "transformer") { errors.lora_target = "lora_target が all は transformer だけで使えます"; }
      else if (v.lora_target !== "head") { req.lora_target = v.lora_target; }
    }
    if (v.checkpoint_every !== undefined) {
      var ev = toInt(v.checkpoint_every);
      if (ev === null || ev < 0) { errors.checkpoint_every = "checkpoint_every は 0 以上の整数にしてください（0 は保存しない）"; }
      else if (ev > 0) { req.checkpoint_every = ev; }
    }
    if (v.checkpoint_keep_last !== undefined) {
      var kp = toInt(v.checkpoint_keep_last);
      if (kp === null || kp < 1) { errors.checkpoint_keep_last = "checkpoint_keep_last は 1 以上の整数にしてください"; }
      else if (kp !== 3) { req.checkpoint_keep_last = kp; }
    }
    // 保存数の上限（keep_checkpoints）と容量の上限（checkpoint_max_bytes）。空は上限なしなので要求に入れない
    if (v.keep_checkpoints !== undefined && String(v.keep_checkpoints).trim() !== "") {
      var kc = toInt(v.keep_checkpoints);
      if (kc === null || kc < 1) { errors.keep_checkpoints = "保存数の上限は 1 以上の整数にしてください（空は上限なし）"; }
      else { req.keep_checkpoints = kc; }
    }
    if (v.checkpoint_max_bytes !== undefined && String(v.checkpoint_max_bytes).trim() !== "") {
      var mb = toInt(v.checkpoint_max_bytes);
      if (mb === null || mb < 1) { errors.checkpoint_max_bytes = "容量の上限は 1 以上の整数（バイト）にしてください（空は上限なし）"; }
      else { req.checkpoint_max_bytes = mb; }
    }
    // CPU 占有（cpu_percent）と優先度（priority）。空は指定なしなので要求に入れない（G10。検査は learn_limits_form.js に任せる）
    var limits = window.OllLearnLimitsForm.validateLimitsForm(v);
    Object.keys(limits.errors).forEach(function (k) { errors[k] = limits.errors[k]; });
    Object.keys(limits.req).forEach(function (k) { req[k] = limits.req[k]; });
    // VRAM の上限（vram_gb）。空は指定なし（要求に入れない）。0 より大きい数だけ cpu_percent と同じ要求に入れる
    var vramRaw = v.vram_gb === undefined ? "" : String(v.vram_gb).trim();
    if (vramRaw !== "") {
      var vramNum = Number(vramRaw);
      if (!/^\d+(\.\d+)?$/.test(vramRaw) || !isFinite(vramNum) || vramNum <= 0) { errors.vram_gb = "VRAM の上限は 0 より大きい数で入力してください"; }
      else { req.vram_gb = vramNum; }
    }
  }

  // {"責務":"評価の入力を確かめ、送る要求を作る","引数":{"v":"{model_dir,dataset,device} の文字列"},"戻り値":"{ok, req, errors}"}
  function validateEval(v) {
    var errors = {};
    var req = {};
    ["model_dir", "dataset"].forEach(function (k) {
      if (typeof v[k] !== "string" || v[k].trim() === "") { errors[k] = k + " は空でない文字列で指定してください"; } else { req[k] = v[k].trim(); }
    });
    if (["auto", "cpu", "cuda"].indexOf(v.device) < 0) { errors.device = "device は auto、cpu、cuda のどれかにしてください"; } else { req.device = v.device; }
    return Object.keys(errors).length ? { ok: false, req: {}, errors: errors } : { ok: true, req: req, errors: {} };
  }

  // {"責務":"成果物の保存先の一覧を読む","戻り値":"文字列の配列（壊れていれば空）"}
  function loadList() {
    try {
      var a = JSON.parse(localStorage.getItem(LIST_KEY) || "[]");
      return Array.isArray(a) ? a.filter(function (x) { return typeof x === "string" && x; }) : [];
    } catch (e) { return []; }
  }

  // {"責務":"成果物の保存先の一覧を保存する","引数":{"list":"文字列の配列"},"副作用":"localStorage に書く"}
  function saveList(list) {
    try { localStorage.setItem(LIST_KEY, JSON.stringify(list)); } catch (e) { /* 保存できなくても動かす */ }
  }

  // {"責務":"進捗の EVENT 一件を、一行の表示用文字列にする","引数":{"ev":"{name, data} の辞書"},"戻り値":"文字列（name と data の JSON）"}
  function eventLine(ev) {
    var name = ev && typeof ev.name === "string" ? ev.name : "event";
    var data = ev && ev.data !== undefined ? " " + JSON.stringify(ev.data) : "";
    return name + data;
  }

  // {"責務":"進捗の欄に一行を足す（textContent で入れ、末尾へ寄せる）","引数":{"line":"表示する文字列"},"副作用":"欄の表示を更新する"}
  function addProgress(line) {
    var ul = document.getElementById("train-progress");
    if (!ul) { return; }
    var li = document.createElement("li");
    li.textContent = line;
    ul.appendChild(li);
    ul.scrollTop = ul.scrollHeight;
  }

  // {"責務":"POST /ops/<name> を呼ぶ。401 の時はトークン欄を出す。onEvent があれば stream: true を付け、NDJSON の進捗を一行ずつ渡す（U478）","引数":{"name":"op の名前","req":"検査済みの要求","onEvent":"(ev)=>なし。省略時は従来のまとめて返す応答"},"戻り値":"Promise。{result, events} または例外（message に理由）"}
  function callOp(name, req, onEvent) {
    var headers = { "Content-Type": "application/json" };
    if (token) { headers.Authorization = "Bearer " + token; }
    var body = onEvent ? Object.assign({ stream: true }, req) : req;
    var sig = cancelCtl ? cancelCtl.signal : undefined; // 取り消せる処理だけ中断の信号を付ける（N301）
    return fetch("/ops/" + name, { method: "POST", headers: headers, body: JSON.stringify(body), signal: sig }).then(function (r) {
      var ctype = r.headers.get("Content-Type") || "";
      if (r.ok && onEvent && ctype.indexOf("application/x-ndjson") === 0 && r.body && r.body.getReader) {
        return readStream(r.body.getReader(), onEvent);
      }
      return r.json().catch(function () { return {}; }).then(function (doc) {
        if (r.status === 401) { document.getElementById("token-box").hidden = false; throw new Error("認証が必要です。トークンを入力してください"); }
        if (!r.ok) { throw failError(doc, "失敗しました（" + r.status + "）"); }
        return doc;
      });
    }, function (err) { throw cancelErrorOf(err) || disconnectError("接続が切れました"); }); // 送信の段階での通信の失敗（U489）。取り消しは別の文（N301）
  }

  // {"責務":"取り消せる処理を一つ始める。以後の通信はこの取り消しの信号を使い、経過の欄を動かす","引数":{"label":"処理の名前（取り消しの文に使う）","id":"経過を出す欄の id"},"副作用":"cancelCtl を作り、経過の時計を動かす（AbortController が無い環境では取り消しは出さない）"}
  function beginCancellable(label, id) {
    cancelCtl = typeof AbortController === "function" ? new AbortController() : null;
    cancelLabel = label;
    if (cancelCtl) { startProgress(id, label); }
  }

  // {"責務":"取り消せる処理の印と経過の時計を外し、経過の欄を隠す","副作用":"cancelCtl を null にし、タイマーを止め、経過の欄を隠す"}
  function endCancellable() {
    cancelCtl = null;
    stopProgress();
  }

  // {"責務":"実行中の取り消せる処理を取り消す（画面の待ちをやめる。サーバー側は止まらない場合がある）","処理":["cancelCtl が無ければ何もしない","abort して通信を中断する"],"副作用":"通信を中断する"}
  function cancelRunning() {
    if (cancelCtl) { cancelCtl.abort(); }
  }

  // {"責務":"通信の中断の失敗を、取り消しの文の例外に変える","引数":{"err":"catch した例外"},"戻り値":"取り消しなら cancelled の印を付けた Error。そうでなければ null","副作用":"なし"}
  function cancelErrorOf(err) {
    if (!err || err.name !== "AbortError") { return null; }
    var c = new Error(OllProgressView.cancelledText(cancelLabel));
    c.cancelled = true; // 切れた時の停止の判定（disconnected）とは区別する
    return c;
  }

  // {"責務":"取り消せる処理の経過時間を、指定の欄へ一秒ごとに出す","引数":{"id":"経過を出す欄の id（無ければ何もしない）","label":"処理の名前"},"副作用":"タイマーを一つ動かし、欄の文字と hidden を変える"}
  function startProgress(id, label) {
    stopProgress();
    var el = id ? document.getElementById(id) : null;
    if (!el) { return; }
    var start = Date.now();
    progressId = id;
    el.textContent = OllProgressView.elapsedText(label, start, start);
    el.hidden = false;
    progressTimer = setInterval(function () { el.textContent = OllProgressView.elapsedText(label, start, Date.now()) + (progressExtra ? "　" + progressExtra : ""); }, 1000);
  }

  // {"責務":"取り消せる処理の経過の欄へ、progress_view の進みの一行を足す（次の一秒の書き換えで反映される）","引数":{"text":"進みの一行（空なら足さない）"},"副作用":"progressExtra を書き換え、経過の欄を今すぐ更新する"}
  function setProgressExtra(text) {
    progressExtra = text;
    var el = progressId ? document.getElementById(progressId) : null;
    if (el && text) { el.textContent = el.textContent.split("　")[0] + "　" + text; }
  }

  // {"責務":"評価の進み具合を 2 秒ごとに progress_status_op で読み、進みの一行を経過の欄に出す","処理":["実行中の印（pollBusy）が立っていれば何もしない","progress_status_op を job_id で呼ぶ","応答に done と total が数で有れば progress_view の progressLine の一行にする","読めなければ黙って次へ（進みは補助の表示なので評価を止めない）"],"引数":{"jobId":"評価の job_id"},"副作用":"タイマーを張り、経過の欄の進みの一行を書き換える"}
  function startEvalPoll(jobId) {
    stopEvalPoll();
    var mine = jobId;
    pollTimer = setInterval(function () {
      if (pollBusy || pollTimer === null) { return; }
      pollBusy = true;
      callOp("progress_status_op", { job_id: mine }).then(function (res) {
        if (pollTimer === null) { return; } // 評価が終わった後に返った応答は捨てる
        if (res && typeof res.done === "number" && typeof res.total === "number") {
          setProgressExtra(OllProgressView.progressLine(res.done, res.total, "件"));
        }
      }, function () { /* 進みの読み取りの失敗は表示しない */ }).then(function () { pollBusy = false; });
    }, 2000);
  }

  // {"責務":"評価の進み具合の読み取りを止め、進みの一行を消す","副作用":"pollTimer を止め、pollBusy と progressExtra を初期化する"}
  function stopEvalPoll() {
    if (pollTimer !== null) { clearInterval(pollTimer); pollTimer = null; }
    pollBusy = false;
    progressExtra = "";
  }

  // {"責務":"経過時間の時計を止め、経過の欄を空にして隠す","副作用":"タイマーを止め、経過の欄の文字と hidden を変える"}
  function stopProgress() {
    if (progressTimer !== null) { clearInterval(progressTimer); progressTimer = null; }
    progressExtra = "";
    var el = progressId ? document.getElementById(progressId) : null;
    if (el) { el.textContent = ""; el.hidden = true; }
    progressId = null;
  }

  // {"責務":"取り消しの押せる状態を、実行中かどうかに合わせて書き換える（取り消せる処理の実行中だけ押せる）","引数":{"on":"実行中なら真"},"副作用":"評価・比較・取得の取り消しボタンの disabled を変える"}
  function setCancelState(on) {
    var s = OllProgressView.controlState(on, cancelCtl !== null);
    ["eval-cancel", "compare-cancel", "fetch-cancel"].forEach(function (id) {
      var el = document.getElementById(id);
      if (el) { el.disabled = s.cancelDisabled; }
    });
  }

  window.OllLearnCallOp = function (name, req, onEvent) { return callOp(name, req, onEvent); }; // Task 選択の欄（tasks.js。U713）が、トークンの扱いを共有して op を呼ぶための入口。onEvent は省略可（Task の進捗の一行に使う。N301）

  // {"責務":"サーバーの失敗の応答から例外を作る。符号（code）と対処文（hint）があれば持たせる（U542）","引数":{"doc":"応答の辞書（error・code・hint）","fallback":"error が無い時の文字列"},"戻り値":"Error。code と hint は文字列の時だけ付く"}
  function failError(doc, fallback) {
    var e = new Error((doc && doc.error) || fallback);
    if (doc && typeof doc.code === "string") { e.code = doc.code; }
    if (doc && typeof doc.hint === "string") { e.hint = doc.hint; }
    return e;
  }

  // {"責務":"接続が切れたことを示す例外を作る（U489）","引数":{"msg":"表示する文字列"},"戻り値":"disconnected の印を付けた Error"}
  function disconnectError(msg) {
    var e = new Error(msg);
    e.disconnected = true; // 学習の途中で切れた時の停止の判定に使う（サーバーが返した error とは区別する）
    return e;
  }

  // {"責務":"NDJSON の応答を一行ずつ読み、event は onEvent へ渡し、done の結果を返す","引数":{"reader":"ReadableStream のリーダー","onEvent":"(ev)=>なし"},"戻り値":"Promise。{result, events}。error の行は例外。done が無いまま切れた時や読めなくなった時は接続の切れた例外（disconnected）"}
  function readStream(reader, onEvent) {
    var dec = new TextDecoder();
    var buf = "";
    var events = [];
    var final = null;
    function handle(line) {
      if (!line.trim()) { return; }
      var doc;
      try { doc = JSON.parse(line); } catch (e) { return; }
      if (doc.event !== undefined) { events.push(doc.event); onEvent(doc.event); }
      else if (doc.error) { throw failError(doc, doc.error); }
      else if (doc.done) { final = { result: doc.result, events: events }; }
    }
    function pump() {
      return reader.read().then(function (chunk) {
        if (chunk.done) {
          handle(buf);
          if (!final) { throw disconnectError("学習の応答が途中で切れました"); }
          return final;
        }
        buf += dec.decode(chunk.value, { stream: true });
        var parts = buf.split("\n");
        buf = parts.pop();
        parts.forEach(handle);
        return pump();
      }, function (err) { throw cancelErrorOf(err) || disconnectError("学習の接続が切れました"); }); // 読みの途中で通信が切れた（U489）。取り消しは別の文（N301）
    }
    return pump();
  }

  // {"責務":"フォームの入力欄の値を読む（チェック欄は真偽で返す）","引数":{"map":"{項目名: 要素の id}"},"戻り値":"{項目名: 値の文字列（チェック欄は真偽）}"}
  function readForm(map) {
    var out = {};
    Object.keys(map).forEach(function (k) {
      var el = document.getElementById(map[k]);
      out[k] = el.type === "checkbox" ? el.checked : el.value;
    });
    return out;
  }

  // {"責務":"検査の誤りを入力欄の aria-invalid と状態の表示に出す","引数":{"map":"{項目名: id}","errors":"{項目名: 理由}","statusEl":"状態の要素"},"副作用":"表示を更新する"}
  function showErrors(map, errors, statusEl) {
    Object.keys(map).forEach(function (k) {
      var el = document.getElementById(map[k]);
      if (errors[k]) { el.setAttribute("aria-invalid", "true"); } else { el.removeAttribute("aria-invalid"); }
    });
    var msgs = Object.keys(errors).map(function (k) { return errors[k]; });
    statusEl.textContent = msgs.join(" / ");
    statusEl.className = msgs.length ? "status error" : "status";
  }

  // {"責務":"バイト数を読みやすい単位の文字列にする（U483）","引数":{"n":"バイト数"},"戻り値":"例: 512 B・1.5 KB・2.0 MB。数でなければ「不明」"}
  function formatBytes(n) {
    if (typeof n !== "number" || !isFinite(n) || n < 0) { return "不明"; }
    var units = ["B", "KB", "MB", "GB"];
    var i = 0;
    while (n >= 1024 && i < units.length - 1) { n /= 1024; i += 1; }
    return (i === 0 ? String(n) : n.toFixed(1)) + " " + units[i];
  }

  // {"責務":"package_describe の結果を、種類と成果物の大きさの一行にする（U483）","引数":{"r":"result（kinds・roles・size_bytes を持つ辞書）"},"戻り値":"例: 種類: text, image_describe / 大きさ: 1.2 MB。使える種類が無ければ「種類: なし」"}
  function describeSummary(r) {
    var kinds = r && r.kinds && typeof r.kinds === "object" ? r.kinds : {};
    var ok = Object.keys(kinds).filter(function (k) { return kinds[k] && kinds[k].available; });
    return "種類: " + (ok.length ? ok.join(", ") : "なし") + " / 大きさ: " + formatBytes(r ? r.size_bytes : undefined);
  }

  // {"責務":"package_describe の system_prompt_file から、学習画面の会話の指示の一行を作る（Z113）。本文は出さず、system_prompt.txt の有無だけを示す","引数":{"r":"package_describe の result（system_prompt_file に {exists・has_content} を持つ辞書）"},"戻り値":"「会話の指示: あり（system_prompt.txt）」または「会話の指示: 無し」","補足":"空白だけの system_prompt.txt は内容が無いので「無し」にする（保存時に消える扱いと揃える）。値が無い・壊れている時も「無し」"}
  function instructionSummary(r) {
    // サーバーが返した system_prompt_file の内容の有無だけを見る（本文は受け取らない）
    var f = r && typeof r.system_prompt_file === "object" ? r.system_prompt_file : null;
    var has = !!(f && f.exists && f.has_content);
    return has ? "会話の指示: あり（system_prompt.txt）" : "会話の指示: 無し";
  }

  // {"責務":"試し打ちの入力を確かめ、package_run へ送る要求を作る（U562）","引数":{"v":"{model, text, max} の文字列"},"戻り値":"{ok, req, errors}。errors は {項目名: 日本語の理由}。長さ・文脈の上限超えも拒否する"}
  function validateTrial(v) {
    var errors = {};
    var model = String(v.model || "").trim();
    var text = String(v.text || "");
    if (!model) { errors.model = "試す成果物を選んでください"; }
    if (!text.trim()) { errors.text = "入力する文を書いてください"; }
    else if (text.length > TRIAL_MAX_CHARS) { errors.text = "入力する文が長すぎます（" + text.length + " 文字。" + TRIAL_MAX_CHARS + " 文字までです）"; }
    var max = toInt(v.max);
    if (max === null || max < 1) { errors.max = "続きの長さは 1 以上の整数にしてください"; }
    else if (max > TRIAL_MAX_TOKENS) { errors.max = "続きの長さが上限を超えています（" + TRIAL_MAX_TOKENS + " トークンまでです）"; }
    if (Object.keys(errors).length) { return { ok: false, req: {}, errors: errors }; }
    return { ok: true, req: { package_dir: model, kind: "text", text: text, max_new_tokens: max }, errors: {} };
  }

  // {"責務":"試し打ちの成果物の選択欄と案内を、保存済みの一覧から描き直す（U562）","副作用":"選択欄の選択肢と、案内・ボタンの表示を入れ替える"}
  function renderTrial() {
    var list = loadList();
    var sel = document.getElementById("trial-model");
    var prev = sel.value;
    sel.textContent = "";
    list.forEach(function (p) {
      var o = document.createElement("option");
      o.value = p; o.textContent = p;
      sel.appendChild(o);
    });
    if (list.indexOf(prev) >= 0) { sel.value = prev; }
    document.getElementById("trial-empty").hidden = list.length > 0;
    document.getElementById("trial-form").hidden = list.length === 0;
    document.getElementById("trial-start").hidden = list.length === 0;
  }

  // {"責務":"試し打ちを実行し、続きを画面に出す。失敗は日本語で出す（U562）","副作用":"POST /ops/package_run を呼び、結果と状態の欄を書き換える"}
  function runTrial(ev) {
    ev.preventDefault();
    var statusEl = document.getElementById("trial-status");
    var out = document.getElementById("trial-out");
    var chk = validateTrial({ model: document.getElementById("trial-model").value, text: document.getElementById("trial-text").value, max: document.getElementById("trial-max").value });
    out.textContent = "";
    if (!chk.ok) {
      statusEl.textContent = Object.keys(chk.errors).map(function (k) { return chk.errors[k]; }).join(" / ");
      statusEl.className = "status error";
      return;
    }
    statusEl.textContent = "生成しています…"; statusEl.className = "status";
    document.getElementById("trial-start").disabled = true;
    callOp("package_run", chk.req).then(function (res) {
      var r = res && res.result;
      out.textContent = r && typeof r.text === "string" ? r.text : "";
      statusEl.textContent = "完了しました"; statusEl.className = "status";
    }).catch(function (e) {
      statusEl.textContent = "試し打ちに失敗しました: " + String(e.message || e); statusEl.className = "status error";
    }).then(function () { document.getElementById("trial-start").disabled = false; });
  }

  // {"責務":"成果物の一覧を画面に描く（保存先は textContent で入れる）","副作用":"一覧の表示を入れ替える"}
  function renderArtifacts() {
    var ul = document.getElementById("artifacts");
    var list = loadList();
    ul.textContent = "";
    document.getElementById("artifacts-empty").hidden = list.length > 0;
    list.forEach(function (p) {
      var li = document.createElement("li");
      var span = document.createElement("span");
      span.className = "path";
      span.textContent = p;
      var use = document.createElement("button");
      use.type = "button"; use.className = "secondary small"; use.textContent = "評価に使う";
      use.addEventListener("click", function () { document.getElementById("e-model").value = p; });
      var cmpA = document.createElement("button"); // 比較の A の欄へ入れる（U1201）
      cmpA.type = "button"; cmpA.className = "secondary small"; cmpA.textContent = "比較の A に";
      cmpA.addEventListener("click", function () { document.getElementById("c-a").value = p; });
      var cmpB = document.createElement("button"); // 比較の B の欄へ入れる（U1201）
      cmpB.type = "button"; cmpB.className = "secondary small"; cmpB.textContent = "比較の B に";
      cmpB.addEventListener("click", function () { document.getElementById("c-b").value = p; });
      var cont = document.createElement("button"); // 追加学習の元にする（U1202）
      cont.type = "button"; cont.className = "secondary small"; cont.textContent = "続きを学習の元にする";
      cont.addEventListener("click", function () { chooseContinueBase(p); });
      var del = document.createElement("button");
      del.type = "button"; del.className = "secondary small"; del.textContent = "一覧から外す";
      del.addEventListener("click", function () { saveList(loadList().filter(function (x) { return x !== p; })); renderArtifacts(); });
      var desc = document.createElement("button");
      desc.type = "button"; desc.className = "secondary small"; desc.textContent = "種類と大きさ";
      var info = document.createElement("span");
      info.className = "status"; info.setAttribute("role", "status");
      var instr = document.createElement("span"); // 会話の指示の有無（Z113）。種類と大きさの欄とは別に一行で出す
      instr.className = "status"; instr.setAttribute("role", "status");
      desc.addEventListener("click", function () {
        info.textContent = "調べています…";
        instr.textContent = "";
        callOp("package_describe", { package_dir: p }).then(function (res) {
          info.textContent = describeSummary(res.result);
          instr.textContent = instructionSummary(res.result); // 会話の指示の有無は package_describe の結果から出す（Z113）
        }).catch(function (e) { info.textContent = "調べられません: " + String(e.message || e); });
      });
      li.appendChild(span); li.appendChild(use); li.appendChild(cmpA); li.appendChild(cmpB); li.appendChild(cont); li.appendChild(desc); li.appendChild(del); li.appendChild(info); li.appendChild(instr);
      ul.appendChild(li);
    });
    if (continueBase !== null && list.indexOf(continueBase) < 0) { // 一覧から外した元は選び直す（U1202）
      continueBase = null;
      document.getElementById("continue-text").textContent = "続きを学習する成果物は、下の一覧の「続きを学習の元にする」で選びます。学習の設定は上の欄の値のまま使います。";
    }
    setBusy(busy);
    renderTrial();
  }

  // {"責務":"操作中の表示とボタンの可否を切り替える","引数":{"on":"操作中なら true"}}
  function setBusy(on) {
    busy = on;
    document.getElementById("train-start").disabled = on;
    document.getElementById("eval-start").disabled = on;
    document.getElementById("auto-start").disabled = on;
    document.getElementById("compare-start").disabled = on;
    document.getElementById("continue-start").disabled = on || continueBase === null; // 元の成果物を選ぶまでは押せない（U1202）
    document.getElementById("train-stop").disabled = !on || runningOut === null;
    setCancelState(on); // 取り消せる処理の実行中だけ取り消しを押せる（N301）
  }

  // {"責務":"学習の状態の文字（停止中・停止済み・再開中・完了）を出す。空文字なら欄を隠す（W23）","引数":{"text":"状態の文字。空なら隠す"},"副作用":"train-state 欄の文字と hidden を変える"}
  function setTrainState(text) {
    var stateEl = document.getElementById("train-state");
    stateEl.textContent = text;
    stateEl.hidden = text === "";
  }

  // {"責務":"実行中の学習へ停止を要求する（POST /ops/stop。U482）","処理":["宛先は実行中の学習の保存先だけ","受け付けられたら状態を「停止を要求しました」にする","要求の時点で状態を「停止中」にする（W23）"],"副作用":"通信・表示"}
  function requestStop() {
    var statusEl = document.getElementById("train-status");
    if (runningOut === null || stopSentFor === runningOut) { return; }
    stopSentFor = runningOut;
    document.getElementById("train-stop").disabled = true;
    setTrainState("停止中");
    sendStop(runningOut).then(function (doc) {
      if (!busy) { return; } // 応答より先に学習が終わっていたら、終了の表示を上書きしない
      statusEl.textContent = doc.accepted ? "停止を要求しました。次の反復の終わりに止まります…" : "実行中の学習がありません";
      if (doc.accepted) { addProgress(OllProgressView.stopStatusText("stopping")); } // 進捗の欄にも停止の状態を一行出す（progress_view.js）
      statusEl.className = "status";
    }).catch(function (e) { statusEl.textContent = String(e.message || e); statusEl.className = "status error"; });
  }

  // {"責務":"実行中の学習の保存先へ POST /ops/stop を送る（停止の入口は一つ。U482・U489）","引数":{"out":"学習の保存先（out_dir）"},"戻り値":"Promise<応答の辞書>。送れない・拒否は例外（401 はトークン欄を出す）","副作用":"通信"}
  function sendStop(out) {
    var headers = { "Content-Type": "application/json" };
    if (token) { headers.Authorization = "Bearer " + token; }
    return fetch("/ops/stop", { method: "POST", headers: headers, body: JSON.stringify({ out_dir: out }) }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (doc) {
        if (r.status === 401) { document.getElementById("token-box").hidden = false; throw new Error("認証が必要です。トークンを入力してください"); }
        if (!r.ok) { throw new Error(doc.error || ("停止に失敗しました（" + r.status + "）")); }
        return doc;
      });
    });
  }

  // {"責務":"学習の途中で接続が切れた時、その学習を POST /ops/stop で一度だけ止める（U489）","処理":["同じ学習で停止を送っていれば何もしない（一度だけ）","停止の入口（sendStop）を使い、結果を状態欄に出す","送れなかった時も理由を状態欄に出す（画面は止めない）"],
  //  "引数":{"out":"切れた学習の保存先","statusEl":"学習の状態の要素"},"戻り値":"なし","副作用":"通信・状態欄の表示"}
  function stopAfterDisconnect(out, statusEl) {
    if (stopSentFor === out) { return; }
    stopSentFor = out;
    statusEl.textContent = "学習の接続が切れたため、停止を要求しています…";
    statusEl.className = "status";
    sendStop(out).then(function (doc) {
      statusEl.textContent = doc.accepted ? "学習の接続が切れたため、停止を要求しました。保存先: " + out : "学習の接続が切れましたが、実行中の学習が見つかりません。保存先: " + out;
      statusEl.className = "status";
    }).catch(function (e) {
      statusEl.textContent = "学習の接続が切れ、停止の要求も送れませんでした: " + String(e.message || e);
      statusEl.className = "status error";
    });
  }

  var spillReq = null; // 退避の提案の元になった学習の要求（メモリ不足で失敗した時だけ入る。U949）
  var spillOn = null; // 利用者が「はい」を選んだ退避の設定（spill_dir と spill_limit_bytes）。次の学習の要求に入れる

  // {"責務":"メモリ不足で学習が失敗した時、退避の提案の欄を出す。自動では退避しない（U949）","引数":{"req":"失敗した学習の要求"},"副作用":"表示と、選択ボタンの有効・無効だけ。通信はしない"}
  function showSpillOffer(req) {
    spillReq = req;
    document.getElementById("spill-offer").hidden = false;
    document.getElementById("spill-text").textContent = "";
    document.getElementById("spill-status").textContent = "退避先のフォルダを入れて「提案を確かめる」を押してください。";
    setSpillChoices(false);
  }

  // {"責務":"「はい・いいえ・あとで」の押せる状態を切り替える","引数":{"on":"真なら押せる"},"副作用":"ボタンの disabled を変える"}
  function setSpillChoices(on) {
    ["spill-yes", "spill-no", "spill-later"].forEach(function (id) { document.getElementById(id).disabled = !on; });
  }

  // {"責務":"退避先の空きから提案を op spill_offer で取り、提案があれば文言と選択を出す。何も有効にしない（U949）","引数":{},"副作用":"通信（spill_offer は何も書かない）・表示"}
  function checkSpillOffer() {
    if (!spillReq) { return; }
    var dir = document.getElementById("spill-dir").value.trim();
    var st = document.getElementById("spill-status");
    setSpillChoices(false);
    callOp("spill_offer", Object.assign({}, spillReq, { spill_dir: dir })).then(function (res) {
      var r = res && res.result ? res.result : {};
      if (r.offer === true) {
        document.getElementById("spill-text").textContent = r.text;
        st.textContent = "はい・いいえ・あとで のどれかを選んでください。";
        setSpillChoices(true);
      } else {
        document.getElementById("spill-text").textContent = "";
        st.textContent = "退避は提案できません: " + (r.reason || "");
      }
    }).catch(function (e) { st.textContent = String(e.message || e); });
  }

  // {"責務":"利用者の選択（はい・いいえ・あとで）を op spill_choice で記録する。はい の時だけ退避を有効にする（U949）","引数":{"choice":"はい・いいえ・あとで のどれか"},"副作用":"通信（記録の保存は成果物のフォルダへ）・表示"}
  function chooseSpill(choice) {
    if (!spillReq) { return; }
    var dir = document.getElementById("spill-dir").value.trim();
    var st = document.getElementById("spill-status");
    callOp("spill_choice", Object.assign({}, spillReq, { spill_dir: dir, choice: choice })).then(function (res) {
      var r = res && res.result ? res.result : {};
      if (r.enabled === true) {
        spillOn = { spill_dir: r.cfg.spill_dir, spill_limit_bytes: r.cfg.spill_limit_bytes };
        st.textContent = "退避を有効にしました。次の学習の開始から使います。";
      } else {
        st.textContent = "選択を記録しました（退避は有効にしていません）。";
      }
      setSpillChoices(false);
    }).catch(function (e) { st.textContent = String(e.message || e); });
  }

  var TRAIN_MAP = { dataset: "t-dataset", out_dir: "t-out", arch: "t-arch", kind: "t-kind", steps: "t-steps", batch_size: "t-batch", lr: "t-lr", seed: "t-seed", valid_fraction: "t-valid", d_model: "t-dmodel", n_layer: "t-layer", n_head: "t-head", context: "t-context", device: "t-device", precision: "t-precision", resume: "t-resume", lora_rank: "t-lora-rank", lora_target: "t-lora-target", checkpoint_every: "t-ckpt-every", checkpoint_keep_last: "t-ckpt-keep", keep_checkpoints: "t-ckpt-count", checkpoint_max_bytes: "t-ckpt-bytes", cpu_percent: "t-cpu-percent", vram_gb: "t-vram-gb",priority: "t-priority", review_preset: "t-night-preset", run_window_start: "t-win-start", run_window_end: "t-win-end" };

  // {"責務":"学習の時間帯（開始と終了の時）を確かめ、両方が整数で正しい時だけ要求の run_window に入れる。両方空の時は何も入れない（従来どおり）","処理":["両方空なら何もしない（キーを入れない）","片方だけ空なら、空の欄に誤りを出す","0〜23 の整数（時）だけを受け、開始と終了が同じ時は拒否する","誤りは errors に入れ、req には入れない","正しい時だけ {start, end} を req.run_window に入れる"],"引数":{"v":"フォームの値（run_window_start・run_window_end。無い時は未指定）","req":"送る要求（更新する）","errors":"誤りの辞書（更新する）"},"戻り値":"なし"}
  function validateRunWindow(v, req, errors) {
    var s = v.run_window_start === undefined ? "" : String(v.run_window_start).trim();
    var e = v.run_window_end === undefined ? "" : String(v.run_window_end).trim();
    if (s === "" && e === "") { return; } // 時間帯を使わない（キーを送らない）
    if (s === "") { errors.run_window_start = "時間帯の開始を入れるか、両方空にしてください"; return; }
    if (e === "") { errors.run_window_end = "時間帯の終了を入れるか、両方空にしてください"; return; }
    var okS = /^\d{1,2}$/.test(s) && Number(s) <= 23;
    var okE = /^\d{1,2}$/.test(e) && Number(e) <= 23;
    if (!okS) { errors.run_window_start = "開始は 0〜23 の整数（時）で入れてください"; }
    if (!okE) { errors.run_window_end = "終了は 0〜23 の整数（時）で入れてください"; }
    if (!okS || !okE) { return; }
    if (Number(s) === Number(e)) { errors.run_window_end = "開始と終了は別の時にしてください"; return; }
    req.run_window = { start: Number(s), end: Number(e) };
  }

  // {"責務":"夜間コードレビューの組の選択欄に、組の名前の選択肢を一つ足す（名前は NIGHT_REVIEW_PRESET の一か所だけに置く）","処理":["選択欄の要素を探す。無ければ何もしない","NIGHT_REVIEW_PRESET を値と表示にした option を末尾に足す"],"副作用":"選択欄の選択肢を一つ増やす"}
  function addNightPresetOption() {
    var sel = document.getElementById("t-night-preset");
    if (!sel) { return; }
    var opt = document.createElement("option");
    opt.value = NIGHT_REVIEW_PRESET;
    opt.textContent = NIGHT_REVIEW_PRESET;
    sel.appendChild(opt);
  }
  addNightPresetOption();
  // {"責務":"止められる実行（拡散の学習・取得）の停止ボタンを状態の欄の直後に一つだけ作る（あれば使い回す）","引数":{"statusId":"状態の欄の id"},"戻り値":"停止ボタンの要素","処理":["<statusId>-stop の id の要素を探す","無ければ danger の「止める」ボタンを作り、状態の欄の直後に入れて隠す"],"副作用":"DOM に要素を一つ足す（最初の一度だけ）","エラー":"状態の欄が無い時はボタンを足さない（要素は返す）"}
  function stopButtonFor(statusId) {
    var id = statusId + "-stop";
    var btn = document.getElementById(id);
    if (btn) { return btn; }
    btn = document.createElement("button");
    btn.id = id;
    btn.type = "button";
    btn.className = "danger small";
    btn.textContent = "止める";
    btn.hidden = true;
    var statusEl = document.getElementById(statusId);
    if (statusEl && statusEl.parentNode) { statusEl.parentNode.insertBefore(btn, statusEl.nextSibling); }
    return btn;
  }

  // {"責務":"止められる実行（拡散の学習・取得）の保存先（out_dir）を開始の要求から決める。取得は、サーバーの既定の保存先（fetched/<組織__名前>）と同じ式で作る","引数":{"op":"op の名前","req":"送った要求"},"戻り値":"保存先の文字列。止められない op は null","副作用":"なし"}
  function stopTargetOf(op, req) {
    if (op === "diffusion_train") { return req.out_dir; }
    if (op === "model_fetch") { return "fetched/" + String(req.repo).replace(/\//g, "__"); }
    return null;
  }

  // {"責務":"止められる実行が始まった時、「止める」ボタンを出し、押すと同じ保存先へ停止を送る（POST /ops/stop）","引数":{"statusId":"状態の欄の id","out":"開始の時の保存先（out_dir）"},"戻り値":"なし","処理":["ボタンを出して押せるようにする","押したら sendStop(out) を呼び、受け付けの有無を状態の欄に出す"],"副作用":"ボタンの表示と押下の登録。押すと通信","エラー":"送れない・拒否は状態の欄に理由を出し、ボタンを押せるに戻す"}
  function showRunStop(statusId, out) {
    var btn = stopButtonFor(statusId);
    btn.hidden = false;
    btn.disabled = false;
    btn.onclick = function () {
      var statusEl = document.getElementById(statusId);
      btn.disabled = true;
      sendStop(out).then(function (doc) {
        if (!busy) { return; } // 応答より先に実行が終わっていたら、終了の表示を上書きしない
        statusEl.textContent = doc.accepted ? "停止を要求しました。次の区切りで止まります…" : "実行中の処理が見つかりません";
        if (doc.accepted) { addProgress(OllProgressView.stopStatusText("stopping")); } // 進捗の欄にも停止の状態を一行出す（N301。取得の停止）
        statusEl.className = "status";
      }).catch(function (e) {
        statusEl.textContent = String(e.message || e);
        statusEl.className = "status error";
        btn.disabled = false;
      });
    };
  }

  // {"責務":"止められる実行が終わった時、「止める」ボタンを隠す（ボタンが無い画面では何もしない）","引数":{"statusId":"状態の欄の id"},"戻り値":"なし","副作用":"ボタンを隠して押せない状態にする"}
  function hideRunStop(statusId) {
    var btn = document.getElementById(statusId + "-stop");
    if (btn) { btn.hidden = true; btn.disabled = true; }
  }

  // {"責務":"停止で終わった実行の文を作る。取得は途中のファイルを消したことを、学習は成果物が残ることを伝える","引数":{"op":"op の名前","res":"応答（result を含む形でも、{result, events} の形でも可）"},"戻り値":"停止の文。停止で終わっていなければ空文字","処理":["result.stopped、または events の stopped の有無を見る","取得なら取得の文、それ以外は学習の文を返す"],"副作用":"なし","エラー":"形が違えば空文字（例外は投げない）"}
  function stoppedNoticeOf(op, res) {
    var r = res && res.result ? res.result : res;
    var events = res && Array.isArray(res.events) ? res.events : [];
    var hit = !!(r && r.stopped) || events.some(function (ev) { return !!ev && ev.name === "stopped"; });
    if (!hit) { return ""; }
    return op === "model_fetch" ? "途中で止めました。途中のファイルは消しました。" : "途中で止めました。ここまでの成果物は保存されています。";
  }

  var ADV_KEYS = ["lora_rank", "lora_target", "checkpoint_every", "checkpoint_keep_last", "keep_checkpoints", "checkpoint_max_bytes"]; // 詳細設定（U554）の項目。自動調整には送らない
  var EVAL_MAP = { model_dir: "e-model", dataset: "e-dataset", device: "e-device" };

  // {"責務":"検査を通った入力だけを op に送り、結果を状態に出す","引数":{"op":"op の名前","validate":"検査の関数","map":"入力欄の対応","statusId":"状態の要素の id","done":"(res, req)=>文字列。成功時の表示と後処理","onEvent":"進捗を一件ずつ受ける関数（省略可。U478）"},"副作用":"通信・表示"}
  function run(op, validate, map, statusId, done, onEvent) {
    var statusEl = document.getElementById(statusId);
    var hintEl = document.getElementById(statusId.replace("-status", "-hint")); // 失敗の対処文の欄（U542。無い画面もある）
    if (busy) { return; }
    showHint(hintEl, null);
    var chk = validate(readForm(map));
    showErrors(map, chk.errors, statusEl);
    if (!chk.ok) { openAdvancedOnError(chk.errors); return; } // 不正な値は送らない
    if (op === "train" || op === "diffusion_train") { // 保護がオンの時だけ、学習の開始を確認する（U1409）
      var askText = OllLearnOps.startConfirmText(protectOn(), op === "train" ? "学習" : "拡散の学習");
      if (askText !== null && !window.confirm(askText)) { statusEl.textContent = "開始を取り消しました。"; statusEl.className = "status"; return; }
    }
    if (op === "train" && spillOn) { chk.req.spill_dir = spillOn.spill_dir; chk.req.spill_limit_bytes = spillOn.spill_limit_bytes; } // 利用者が「はい」を選んだ退避の設定だけを足す（U949）
    if (op === "train") { Object.assign(chk.req, ruleKeyFromForm(envState.rules)); } // 学習規則の欄の値を rule の鍵で足す。欄が空・一覧に無い時は何も足さない（U1410）
    if (op === "train" && window.LearnGraph && window.LearnGraph.draft().nodes.length > 0) { chk.req.graph = window.graphEditor.toDsl(window.LearnGraph.draft()); } // グラフエディタに節が一つ以上あれば、DSL を graph の鍵で足す。無ければ何も足さない（N204）
    runningOut = op === "train" ? chk.req.out_dir : null;
    var out = runningOut; // 切れた時に止める宛先（この実行の中で固定する）
    stopSentFor = null; // 新しい実行は、まだ停止を送っていない（U489）
    restoreTitle(); // 新しい実行の前に、前の完了の印を外す（U1503）
    if (op === "train") { setTrainState(chk.req.resume === true ? "再開中" : ""); } // 再開を指定した学習は「再開中」、それ以外は状態を消す（W23）
    if (op === "evaluate") { beginCancellable("評価", "eval-progress"); } // 評価と取得は取り消せる（N301）
    else if (op === "model_fetch") { beginCancellable("取得", "fetch-progress"); }
    else { endCancellable(); }
    // job_id が分かっている評価だけ、進み具合を 2 秒ごとに読む（Z220・Z210）
    if (op === "evaluate" && typeof chk.req.job_id === "string" && chk.req.job_id !== "") { startEvalPoll(chk.req.job_id); }
    setBusy(true);
    statusEl.textContent = "実行中です…";
    var stopTarget = stopTargetOf(op, chk.req); // 止められる実行（拡散の学習・取得）の保存先。それ以外は null
    if (stopTarget !== null) { showRunStop(statusId, stopTarget); }
    // 評価・取得の応答には進捗の数値（step・総数）が無いため、progressLine は出さない（progress values are unavailable）。止めた時の一行は showRunStop が出す（N301）
    callOp(op, chk.req, onEvent).then(function (res) {
      statusEl.textContent = done(res, chk.req);
      var stopNote = stoppedNoticeOf(op, res); // 停止で終わったら、停止の文に置き換える
      // 学習は done() が step と保存先つきの停止の文を既に出しているので、汎用の文で上書きしない（U482）
      if (stopNote !== "" && op !== "train") { statusEl.textContent = stopNote; }
      var countLine = progressCountLine(res); // 完了・総数を返した応答だけ、件数の一行を足す（Z210）
      if (countLine !== "") { statusEl.textContent += " " + countLine; }
      statusEl.className = "status";
      if ((op === "train" || op === "diffusion_train") && !(res && res.result && res.result.stopped)) { markCompleted(statusEl.textContent); } // 学習が完了した時だけ印を付ける（停止は除く。U1503）
    }).catch(function (e) {
      statusEl.textContent = String(e.message || e);
      statusEl.className = "status error";
      if (op === "train") { setTrainState(""); } // 失敗した学習は状態の文字を消す（W23）
      showHint(hintEl, e && e.hint);
      if (op === "train" && e && e.code === "OUT_OF_MEMORY") { showSpillOffer(chk.req); } // メモリ不足の時だけ退避を提案する。自動では行わない（U949）
      if (e && e.disconnected && out !== null) { stopAfterDisconnect(out, statusEl); } // 学習の途中で切れた時だけ止める（U489）
    }).then(function () { stopEvalPoll(); endCancellable(); runningOut = null; setBusy(false); hideRunStop(statusId); });
  }

  // {"責務":"応答に完了件数（done）と総数（total）が有る時、「完了 N / 総数 M」の一行を作る（Z210）","処理":["応答の直下、無ければ result の中に done と total が整数であるかを見る","両方の整数が有れば「完了 N / 総数 M」を返す","どちらも無ければ空文字を返す（従来どおり何も足さない）"],"引数":{"res":"callOp の応答（{result} の形。done・total は直下か result の中）"},"戻り値":"表示する一行。無ければ空文字","副作用":"なし","エラー":"例外は投げない（形が違えば空文字）"}
  function progressCountLine(res) {
    var src = res && typeof res.done === "number" ? res : (res && res.result && typeof res.result === "object" ? res.result : null);
    if (!src || !Number.isInteger(src.done) || !Number.isInteger(src.total)) { return ""; }
    return "完了 " + src.done + " / 総数 " + src.total;
  }

  // {"責務":"深い検証の報告を、学習の結果の欄（learn-validation）に一行ずつ出す（Z207）。報告の文は validation_report_view の validationReportText で作る","処理":["欄を空にする","validationReportText で行の配列を作る","行ごとに li を作って欄に入れ、欄を表示する"],"引数":{"report":"build_validation_report の結果（辞書）"},"戻り値":"なし","副作用":"learn-validation の中身と表示を変える","エラー":"部品が無い時は何も出さず隠す"}
  function renderValidationReport(report) {
    var box = document.getElementById("learn-validation");
    box.textContent = "";
    if (!window.OllValidationReportView) { box.hidden = true; return; }
    window.OllValidationReportView.validationReportText(report).forEach(function (line) {
      var li = document.createElement("li");
      li.textContent = line;
      box.appendChild(li);
    });
    box.hidden = false;
  }

  // {"責務":"頻出の誤り組（一組）に合う入力の記録を、誤りの例の部品（topErrorExamples）で取り出す（Z212）","処理":["誤りの例の部品が無ければ空の配列を返す","records と [gold, pred] の一組を topErrorExamples に渡す","一致した記録（既定で最大 5 件・元の順序）を返す"],"引数":{"records":"検証の欄の records（{input, pred, gold} の配列）","pair":"top_error_pairs の一つ {gold, pred, count}"},"戻り値":"{input, pred, gold} の配列（一致が無ければ空の配列）","副作用":"なし","エラー":"records の形が不正な時は topErrorExamples が Error を投げる（呼び出し側で受ける）"}
  function errorExamplesForPair(records, pair) {
    if (!window.OllErrorExamples) { return []; }
    return window.OllErrorExamples.topErrorExamples(records, [[pair.gold, pair.pred]]);
  }

  // {"責務":"誤りの例の箱（error-example-box）に、選んだ組の入力の記録を一件ずつ出す（Z212）","処理":["箱を空にして表示する","errorExamplesForPair で一致した記録を求める","記録ごとに「入力・予測・正解」の一行を作って一覧に入れる","一致が無ければ「該当する記録はありません」を出す","形が不正な時は理由を箱に出す"],"引数":{"pair":"押された top_error_pairs の一つ","records":"検証の欄の records"},"戻り値":"なし","副作用":"error-example-box の中身と表示を変える","エラー":"例外は投げず、理由を箱に出す"}
  function showErrorExamples(pair, records) {
    var exBox = document.getElementById("error-example-box");
    exBox.textContent = "";
    var examples;
    try {
      examples = errorExamplesForPair(records, pair);
    } catch (e) {
      exBox.textContent = "誤りの例を出せませんでした: " + String(e.message || e);
      exBox.hidden = false;
      return;
    }
    if (examples.length === 0) {
      exBox.textContent = "該当する記録はありません";
    } else {
      var ul = document.createElement("ul");
      examples.forEach(function (ex) {
        var li = document.createElement("li");
        li.textContent = "入力: " + String(ex.input) + " ／ 予測: " + String(ex.pred) + " ／ 正解: " + String(ex.gold);
        ul.appendChild(li);
      });
      exBox.appendChild(ul);
    }
    exBox.hidden = false;
  }

  // {"責務":"検証の報告の頻出の誤り組を、ボタンの一覧（error-pairs）に出す。ボタンを押すと誤りの例を出す（Z212）","処理":["一覧と誤りの例の箱を空にして隠す","top_error_pairs が無い・空なら何も出さず終える","各組を「「正解」→「予測」: 件数 件」のボタンにして一覧に入れる","ボタンの押下で showErrorExamples を呼ぶ"],"引数":{"report":"検証の報告（top_error_pairs を読む）","records":"検証の欄の records（押した時の照合に使う）"},"戻り値":"なし","副作用":"error-pairs と error-example-box の中身と表示を変える","エラー":"例外は投げない（形が違う組は飛ばす）"}
  function renderErrorPairs(report, records) {
    var list = document.getElementById("error-pairs");
    var exBox = document.getElementById("error-example-box");
    list.textContent = "";
    exBox.textContent = "";
    exBox.hidden = true;
    var pairs = report && Array.isArray(report.top_error_pairs) ? report.top_error_pairs : [];
    list.hidden = pairs.length === 0;
    if (pairs.length === 0 || !window.OllErrorExamples) { return; }
    pairs.forEach(function (pair) {
      if (!pair || typeof pair !== "object") { return; }
      var li = document.createElement("li");
      var btn = document.createElement("button");
      btn.type = "button";
      btn.textContent = "「" + String(pair.gold) + "」→「" + String(pair.pred) + "」: " + String(pair.count) + " 件";
      btn.addEventListener("click", function () { showErrorExamples(pair, records); });
      li.appendChild(btn);
      list.appendChild(li);
    });
  }

  // {"責務":"詳細設定（U554）の項目に誤りがあれば、折りたたみを開いて誤りの欄が見えるようにする","引数":{"errors":"{項目名: 理由}"},"副作用":"details の open を変える"}
  function openAdvancedOnError(errors) {
    if (ADV_KEYS.some(function (k) { return errors[k]; })) { document.getElementById("lora-adv").open = true; }
  }

  // {"責務":"失敗の対処文を欄に出す・隠す（U542）","引数":{"el":"欄の要素（無ければ何もしない）","text":"対処文。空なら隠す"},"副作用":"表示を更新する（textContent で入れる）"}
  function showHint(el, text) {
    if (!el) { return; }
    el.textContent = typeof text === "string" ? text : "";
    el.hidden = !el.textContent;
  }

  // {"責務":"数値を表示用に丸める","引数":{"x":"数"},"戻り値":"文字列"}
  function fmt(x) { return typeof x === "number" ? String(Math.round(x * 10000) / 10000) : String(x); }

  // {"責務":"保護の欄がオンかを返す（U1409）","処理":["保護の欄（protect-on）の状態を読む。欄が無ければオフ"],"戻り値":"真偽値（真なら保護がオン）","副作用":"なし"}
  function protectOn() {
    var box = document.getElementById("protect-on");
    return !!(box && box.checked);
  }

  // {"責務":"端末に保存された文字の大きさと保護の値で欄を初期化し、欄を変えた時に保存する（U1409）","処理":["文字の大きさは decideTextSize で検査し、欄と文書のルートの --text-scale に入れる（不正・無しは標準）","保護はオフが既定。保存値が on の時だけ欄をオンにする","欄が変わったら localStorage に保存する（保存できなくても動かす）"],"副作用":"localStorage を読み書きし、欄の値と文書のルートの CSS 変数を変える"}
  function initViewOptions() {
    var sizeSel = document.getElementById("text-size");
    var protectBox = document.getElementById("protect-on");
    if (!sizeSel || !protectBox) { return; }
    var storage = null;
    try { storage = window.localStorage; } catch (e) { storage = null; } // 使えない端末では保存せず既定で動かす
    var size = OllLearnOps.decideTextSize(readStored(storage, OllLearnOps.TEXT_SIZE_KEY));
    sizeSel.value = size.key;
    document.documentElement.style.setProperty("--text-scale", String(size.scale));
    protectBox.checked = OllLearnOps.protectFromStored(readStored(storage, OllLearnOps.PROTECT_KEY));
    sizeSel.addEventListener("change", function () {
      var s = OllLearnOps.decideTextSize(sizeSel.value);
      document.documentElement.style.setProperty("--text-scale", String(s.scale));
      writeStored(storage, OllLearnOps.TEXT_SIZE_KEY, s.key);
    });
    protectBox.addEventListener("change", function () {
      writeStored(storage, OllLearnOps.PROTECT_KEY, protectBox.checked ? "on" : "off");
    });
  }

  // {"責務":"端末の保存領域から値を一つ読む（U1409）","引数":{"storage":"localStorage（使えなければ null）","key":"保存のキー"},"戻り値":"保存された文字列。無い・読めない時は null","副作用":"なし"}
  function readStored(storage, key) {
    try { return storage ? storage.getItem(key) : null; } catch (e) { return null; }
  }

  // {"責務":"端末の保存領域へ値を一つ書く（U1409）","引数":{"storage":"localStorage（使えなければ null）","key":"保存のキー","value":"保存する文字列"},"副作用":"localStorage に書く（書けなくても動かす）"}
  function writeStored(storage, key, value) {
    try { if (storage) { storage.setItem(key, value); } } catch (e) { /* 保存できなくても動かす */ }
  }
  initViewOptions();

  // ---- 暗い表示（U1501）・完了の知らせ（U1503）・印刷（U1502）----
  var BASE_TITLE = document.title; // 完了の印を付ける前の題名
  var notifyWanted = false; // 完了の通知を出すか（「完了の通知を出す」で許可された時だけ真。ページを開き直すと消える）

  // {"責務":"暗い表示の値を検査し、文書のルートに class dark を付け外しする（U1501）","処理":["decideDarkMode で値を検査する（不正・無しは明るい表示）","on なら文書のルートに class dark を付け、そうでなければ外す"],"引数":{"raw":"localStorage から読んだ値、または欄の値"},"戻り値":"\"on\" か \"off\"","副作用":"文書のルートの class を変える"}
  function applyDarkMode(raw) {
    var mode = OllLearnOps.decideDarkMode(raw);
    document.documentElement.classList.toggle("dark", mode === "on");
    return mode;
  }

  // {"責務":"保存された縦書きの値を検査し、文書のルートに class vertical を付け外しする（U1703）","処理":["decideVerticalMode で値を検査する（不正・無しは横書き）","on なら文書のルートに class vertical を付け、そうでなければ外す"],"引数":{"raw":"localStorage から読んだ値、または欄の値"},"戻り値":"\"on\" か \"off\"","副作用":"文書のルートの class を変える"}
  function applyVerticalMode(raw) {
    var mode = OllLearnOps.decideVerticalMode(raw);
    document.documentElement.classList.toggle("vertical", mode === "on");
    return mode;
  }

  // {"責務":"端末に保存された縦書きの値で欄を初期化し、欄を変えた時に保存する（U1703）","処理":["localStorage から値を読み、applyVerticalMode で適用する（既定は横書き）","欄（vertical-on）があれば、適用した値で欄の状態を合わせる","欄が変わったら適用して localStorage に保存する（保存できなくても動かす）"],"副作用":"localStorage の読み書き・欄の値・文書のルートの class"}
  function initVerticalMode() {
    var box = document.getElementById("vertical-on");
    var storage = null;
    try { storage = window.localStorage; } catch (e) { storage = null; } // 使えない端末では保存せず既定で動かす
    var mode = applyVerticalMode(readStored(storage, OllLearnOps.VERTICAL_KEY));
    if (!box) { return; }
    box.checked = mode === "on";
    box.addEventListener("change", function () {
      writeStored(storage, OllLearnOps.VERTICAL_KEY, applyVerticalMode(box.checked ? "on" : "off"));
    });
  }

  // {"責務":"端末に保存された暗い表示の値で欄を初期化し、欄を変えた時に保存する（U1501）","処理":["localStorage から値を読み、applyDarkMode で適用する（既定は明るい表示）","欄（dark-on）があれば、適用した値で欄の状態を合わせる","欄が変わったら適用して localStorage に保存する（保存できなくても動かす）"],"副作用":"localStorage の読み書き・欄の値・文書のルートの class"}
  function initDarkMode() {
    var box = document.getElementById("dark-on");
    var storage = null;
    try { storage = window.localStorage; } catch (e) { storage = null; } // 使えない端末では保存せず既定で動かす
    var mode = applyDarkMode(readStored(storage, OllLearnOps.DARK_KEY));
    if (!box) { return; }
    box.checked = mode === "on";
    box.addEventListener("change", function () {
      writeStored(storage, OllLearnOps.DARK_KEY, applyDarkMode(box.checked ? "on" : "off"));
    });
  }

  // {"責務":"学習が完了した時に、題名の先頭へ完了の印を付け、通知が許可されていれば一度通知を出す（U1503）","処理":["document.title に完了の印を付けた題名を入れる（OllLearnOps.markDoneTitle）","通知を有効にしていて許可されている時だけ、Notification で一度出す（無い環境では何もしない）"],"引数":{"text":"完了の文（通知の本文に使う）"},"副作用":"document.title を変える。許可時は通知を出す"}
  function markCompleted(text) {
    document.title = OllLearnOps.markDoneTitle(BASE_TITLE);
    if (!notifyWanted || typeof window.Notification === "undefined" || Notification.permission !== "granted") { return; }
    try { new Notification("学習が完了しました", { body: String(text) }); } catch (e) { /* 通知を出せなくても動かす */ }
  }

  // {"責務":"完了の印を外し、題名を元に戻す（U1503）","処理":["文書の題名から完了の印を外す（OllLearnOps.unmarkDoneTitle）。印が無ければそのまま"],"副作用":"document.title を変える"}
  function restoreTitle() {
    document.title = OllLearnOps.unmarkDoneTitle(document.title);
  }

  // {"責務":"利用者が押した時だけ通知の許可を求め、許可された時だけ完了の通知を有効にする（U1503）","処理":["Notification.requestPermission で許可を求める（ボタンを押した時だけ呼ぶ）","許可された時は通知を有効にし、確認の通知を一度出す","許可されなければ有効にせず、題名の印だけで知らせる"],"副作用":"許可の要求・通知の表示・状態の文字"}
  function enableNotify() {
    var st = document.getElementById("notify-status");
    Promise.resolve(Notification.requestPermission()).then(function (perm) {
      if (perm === "granted") {
        notifyWanted = true;
        st.textContent = "完了の通知を出します（このページを開いている間）。";
        try { new Notification("完了の通知を有効にしました"); } catch (e) { /* 出せなくても動かす */ }
      } else {
        notifyWanted = false;
        st.textContent = "通知は許可されませんでした。完了は題名の印で知らせます。";
      }
    }).catch(function () {
      notifyWanted = false;
      st.textContent = "通知の許可を求められませんでした。完了は題名の印で知らせます。";
    });
  }

  // {"責務":"完了の通知のボタンを初期化する。通知が使えない環境では押せないようにする（U1503）","処理":["Notification が無い環境はボタンを無効にし、その旨を出す（何もしない）","ある環境では、押した時に enableNotify を呼ぶ"],"副作用":"ボタンの無効化・状態の文字・クリックの登録"}
  function initNotify() {
    var btn = document.getElementById("notify-enable");
    if (!btn) { return; }
    if (typeof window.Notification === "undefined") {
      btn.disabled = true;
      document.getElementById("notify-status").textContent = "この環境では通知を使えません";
      return;
    }
    btn.addEventListener("click", enableNotify);
  }

  initDarkMode();
  initVerticalMode(); // 縦書きの欄と文書のルートの class を、保存された値で合わせる（U1703）
  initNotify();
  window.addEventListener("focus", restoreTitle); // 戻ってきた時に完了の印を外す（U1503）
  document.addEventListener("visibilitychange", function () { if (!document.hidden) { restoreTitle(); } });
  document.getElementById("print-train").addEventListener("click", function () { window.print(); }); // 印刷（U1502）
  document.getElementById("print-eval").addEventListener("click", function () { window.print(); });

  // {"責務":"学習の応答が時間帯の外で止まった時を判定する（Z96）","処理":["paused_by_gate が真なら真を返す（従来の印）","paused が真かつ reason が outside_window でも真を返す（止まりの結果の形）","それ以外は偽を返す"],"引数":{"r":"学習の応答の result"},"戻り値":"時間帯の外で止まっていれば真、そうでなければ偽","副作用":"なし"}
  function isOutsideWindowPause(r) {
    if (!r) { return false; } // 結果が無い時は止まっていない
    if (r.paused_by_gate === true) { return true; } // 従来の印（W27）
    return r.paused === true && r.reason === "outside_window"; // 止まりの形（paused・reason）でも時間帯の外と分かる（Z96）
  }

  // {"責務":"時間帯（run_window）の外で学習が止まった時の、画面に出す理由の文を作る（W27）","処理":["isOutsideWindowPause が偽なら空文字を返す（従来どおり）","真なら理由を「時間帯の外」にし、保存先と再開の手順を添えた文を返す"],"引数":{"r":"学習の応答の result（paused_by_gate・paused・reason を読む）","outDir":"学習の保存先"},"戻り値":"止まった理由の文。時間帯の外で止まっていなければ空文字","副作用":"なし"}
  function gatePauseText(r, outDir) {
    if (!isOutsideWindowPause(r)) { return ""; } // 時間帯の外で止まっていない時は何も出さない
    // 理由の文字列はサーバーの neo_pause_reason_label の「schedule」に対応する「時間帯の外」を使う
    return "時間帯の外のため一時停止しました（理由: 時間帯の外）。途中の状態を保存しました。時間帯に入ったら「チェックポイントから再開」を選ぶと続きから学習します。保存先: " + outDir;
  }

  document.getElementById("train-form").addEventListener("submit", function (ev) {
    ev.preventDefault();
    var progress = document.getElementById("train-progress");
    if (!busy) { progress.textContent = ""; trainEvents = []; renderMetrics(); }
    run("train", validateTrain, TRAIN_MAP, "train-status", function (res, req) {
      var r = res.result || {};
      setTrainState(r.stopped ? "停止済み" : (isOutsideWindowPause(r) ? "一時停止" : "完了")); // 停止で終わったら「停止済み」、時間帯の外で止まったら「一時停止」、完走したら「完了」（W23・W27・Z96）
      if (isOutsideWindowPause(r)) { return gatePauseText(r, req.out_dir); } // 時間帯の外の停止は理由を出す（W27・Z96）
      var rs = trainEvents.filter(function (e) { return e && e.name === "resume" && e.data; })[0]; // 再開の出力（W3）。この実行で再開したかを画面に出す
      var resumeNote = !rs ? "" : (rs.data.from_step > 0 ? "（step " + rs.data.from_step + " から再開しました）" : "（チェックポイントが無いため最初から学習しました）");
      if (r.stopped) { return "学習を停止しました（step " + r.stopped_at_step + "）。途中の状態を保存しました。「チェックポイントから再開」を選んで同じ設定で開始すると続きから学習します。保存先: " + req.out_dir; } // 完走していないので一覧には入れない
      var list = loadList().filter(function (x) { return x !== req.out_dir; });
      list.unshift(req.out_dir);
      saveList(list);
      renderArtifacts();
      var capNote = capRemovedLine(trainEvents); // 上限で消した件数の一行（Z135）。0 件の時は空で、従来の文と同じ
      var retNote = (typeof retentionView !== "undefined" && typeof retentionView.retentionLine === "function") ? retentionView.retentionLine(trainEvents) : ""; // チェックポイント保持の一行。該当が無い時は空で、従来の文と同じ
      return "学習が終わりました" + resumeNote + "。保存先: " + req.out_dir + (r.perplexity !== undefined ? "（perplexity " + fmt(r.perplexity) + "）" : "") + (capNote ? " " + capNote : "") + (retNote ? " " + retNote : "");
    }, function (ev) { addProgress(eventLine(ev)); trainEvents.push(ev); renderMetrics(); });
  });
  // ---- 拡散（テキスト）の入口（U952）: 上級者向けの欄から diffusion_train・diffusion_generate を呼ぶ。送る値は既存の op の引数だけ ----
  var DIFF_TRAIN_MAP = { out_dir: "d-out", tokens: "d-tokens", vocab: "d-vocab", d_model: "d-dmodel", n_layer: "d-layer", n_head: "d-head", context: "d-context", steps: "d-steps", seed: "d-seed", lr: "d-lr" };
  var DIFF_GEN_MAP = { model_dir: "d-model-dir", length: "d-length", steps: "d-gsteps", vocab: "d-gvocab" };

  // {"責務":"拡散（テキスト）の学習の入力を diffusion_text.train_run の検査に合わせて確かめ、送る要求を作る（tokens は語の番号の二重の配列の JSON）","引数":{"v":"{out_dir,tokens,vocab,d_model,n_layer,n_head,context,steps,seed,lr} の文字列"},"戻り値":"{ok, req, errors}。errors は {項目名: 理由}。ok が偽なら req は空"}
  function validateDiffTrain(v) {
    var errors = {};
    var req = {};
    if (typeof v.out_dir !== "string" || v.out_dir.trim() === "") { errors.out_dir = "out_dir は空でない文字列で指定してください"; } else { req.out_dir = v.out_dir.trim(); }
    var limits = { vocab: [1, 1048576], d_model: [1, 1024], n_layer: [1, 8], n_head: [1, 16], context: [1, 1024], steps: [1, 10000], seed: [0, 2147483647] };
    Object.keys(limits).forEach(function (k) {
      var n = toInt(v[k]);
      if (n === null || n < limits[k][0] || n > limits[k][1]) { errors[k] = k + " は " + limits[k][0] + " 以上 " + limits[k][1] + " 以下の整数で指定してください"; }
      else { req[k] = n; }
    });
    var lr = toNum(v.lr);
    if (lr === null || !(lr > 0 && lr <= 1)) { errors.lr = "lr は 0 より大きく 1 以下の数にしてください"; } else { req.lr = lr; }
    if (req.d_model && req.n_head && req.d_model % req.n_head !== 0) { errors.d_model = "d_model は n_head で割り切れる値にしてください"; }
    var tokens = parseTokens(v.tokens);
    if (tokens === null) { errors.tokens = "tokens は同じ長さの整数の列の二重の配列（JSON）にしてください"; }
    else if (req.context && tokens[0].length > req.context) { errors.tokens = "tokens の長さは context（" + req.context + "）以下にしてください"; }
    else if (req.vocab && tokens.some(function (r) { return r.some(function (x) { return x < 0 || x >= req.vocab; }); })) { errors.tokens = "tokens の番号は 0 以上 vocab 未満にしてください"; }
    else { req.tokens = tokens; }
    return Object.keys(errors).length ? { ok: false, req: {}, errors: errors } : { ok: true, req: req, errors: {} };
  }

  // {"責務":"tokens の欄の文字列を、語の番号の二重の配列として読む（空でない・同じ長さ・整数だけ）","引数":{"s":"入力の文字列（JSON）"},"戻り値":"二重の配列。読めなければ null"}
  function parseTokens(s) {
    var raw;
    try { raw = JSON.parse(String(s)); } catch (e) { return null; }
    if (!Array.isArray(raw) || raw.length === 0) { return null; }
    var n = null;
    for (var i = 0; i < raw.length; i++) {
      var row = raw[i];
      if (!Array.isArray(row) || row.length === 0) { return null; }
      if (n === null) { n = row.length; }
      if (row.length !== n) { return null; }
      for (var j = 0; j < row.length; j++) { if (!Number.isInteger(row[j])) { return null; } }
    }
    return raw;
  }

  // {"責務":"拡散（テキスト）の生成の入力を diffusion_text.generate_run の検査に合わせて確かめ、送る要求を作る。steps は 1 以上 length 以下","引数":{"v":"{model_dir,length,steps,vocab} の文字列"},"戻り値":"{ok, req, errors}"}
  function validateDiffGen(v) {
    var errors = {};
    var req = {};
    if (typeof v.model_dir !== "string" || v.model_dir.trim() === "") { errors.model_dir = "model_dir は空でない文字列で指定してください"; } else { req.model_dir = v.model_dir.trim(); }
    var length = toInt(v.length);
    if (length === null || length < 1 || length > 1024) { errors.length = "length は 1 以上 1024 以下の整数で指定してください"; } else { req.length = length; }
    var steps = toInt(v.steps);
    if (steps === null || steps < 1 || (req.length && steps > req.length)) { errors.steps = "steps は 1 以上で、length 以下の整数にしてください"; } else { req.steps = steps; }
    var vocab = toInt(v.vocab);
    if (vocab === null || vocab < 1 || vocab > 1048576) { errors.vocab = "vocab は 1 以上の整数で、成果物と同じ値にしてください"; } else { req.vocab = vocab; }
    return Object.keys(errors).length ? { ok: false, req: {}, errors: errors } : { ok: true, req: req, errors: {} };
  }

  document.getElementById("diff-train-form").addEventListener("submit", function (ev) {
    ev.preventDefault();
    // 既存の送信の関数（run）を使い、op 名だけ diffusion_train にする
    run("diffusion_train", validateDiffTrain, DIFF_TRAIN_MAP, "diff-train-status", function (res, req) {
      var r = res.result || {};
      return "拡散（テキスト）の学習が終わりました。保存先: " + req.out_dir + "（損失 " + fmt(r.first_loss) + " → " + fmt(r.last_loss) + "）";
    });
  });

  document.getElementById("diff-gen-form").addEventListener("submit", function (ev) {
    ev.preventDefault();
    // 既存の送信の関数（run）を使い、op 名だけ diffusion_generate にする
    run("diffusion_generate", validateDiffGen, DIFF_GEN_MAP, "diff-gen-status", function (res) {
      var r = res.result || {};
      var ids = Array.isArray(r.ids) ? r.ids : [];
      document.getElementById("diff-gen-out").textContent = ids.join(" ");
      return "生成が終わりました（長さ " + ids.length + "）";
    });
  });

  // ---- 学習率の自動調整（U570）: 「自動」を選ぶと、機器と時間枠から候補と試行の上限を決めて lr_search を呼ぶ ----
  var AUTO_MAP = Object.assign({ auto_minutes: "t-auto-min" }, TRAIN_MAP);
  ADV_KEYS.forEach(function (k) { delete AUTO_MAP[k]; }); // 自動調整は LoRA・チェックポイントを使わない
  delete AUTO_MAP.review_preset; // 夜間コードレビューの組は学習（train）だけに送る。自動調整（auto_tune）には送らない

  // {"責務":"自動調整の入力を検査し、auto_tune に送る要求を作る（U570）。lr・resume は送らず、時間枠は分から秒にする","引数":{"v":"validateTrain の入力に auto_minutes（分）を足したもの"},"戻り値":"{ok, req, errors}。時間枠は 1/6 分（10 秒）から 1440 分"}
  function validateAuto(v) {
    var chk = validateTrain(Object.assign({}, v, { lr: "0.003", resume: false, lora_rank: undefined, lora_target: undefined, checkpoint_every: undefined, checkpoint_keep_last: undefined, keep_checkpoints: undefined, checkpoint_max_bytes: undefined, cpu_percent: undefined, priority: undefined }));
    var errors = Object.assign({}, chk.errors);
    var min = toNum(v.auto_minutes);
    if (min === null || min < 10 / 60 || min > 1440) { errors.auto_minutes = "時間枠は 10 秒（約 0.17 分）から 1440 分の数で指定してください"; }
    if (Object.keys(errors).length) { return { ok: false, req: {}, errors: errors }; }
    var req = Object.assign({}, chk.req);
    delete req.lr;
    delete req.resume;
    req.out_dir = req.out_dir.replace(/[\\/]+$/, "") + "/auto-tune"; // 本番の成果物と混ざらない場所へ書く
    req.budget_seconds = Math.round(min * 60);
    return { ok: true, req: req, errors: {} };
  }

  // {"責務":"自動調整の結果を日本語の一文にする（U570）。最良の学習率・候補数・使った時間と、戻した旨の注記を含める","引数":{"r":"auto_tune の result"},"戻り値":"文字列"}
  function autoSummary(r) {
    var text = "最良の学習率は " + fmt(r.best_lr) + " です（候補 " + (r.candidates || []).length + " 個、使った時間 " + (typeof r.used_seconds === "number" ? r.used_seconds.toFixed(1) : "不明") + " 秒 / 時間枠 " + fmt(r.budget_seconds) + " 秒）。lr 欄に入れました。";
    if (Array.isArray(r.notes) && r.notes.length) { text += " 注記: " + r.notes.join("、") + "。"; }
    return text;
  }

  // {"責務":"学習規則の欄で選んだ規則の説明を、欄の近くの rule-desc に出す（U1405）","引数":{"name":"選んだ規則の名前（規則の欄の値）"},"処理":["preset_list で受けた規則の一覧から説明を選ぶ（OllLearnOps.ruleDescription）","説明が無ければ空にする"],"副作用":"rule-desc の文字を変える"}
  function showRuleDesc(name) {
    document.getElementById("rule-desc").textContent = OllLearnOps.ruleDescription(envState.rules, name);
  }

  // {"責務":"学習規則の選択肢（t-rule）を、preset_list の rules から作る（U1410）。既定は標準（preset_apply の既定と同じ）","処理":["欄を空にする","規則ごとに option を作る（値は id、表示は purpose。規則に名前が無いため）","rule-standard があれば既定で選ぶ","選びに合わせて規則の説明を出す"],"引数":{"rules":"preset_list の rules"},"副作用":"t-rule の選択肢と選びを変え、rule-desc を更新する。規則が無ければ選択肢は空"}
  function renderRuleOptions(rules) {
    var sel = document.getElementById("t-rule");
    if (!sel) { return; }
    var list = Array.isArray(rules) ? rules : [];
    sel.textContent = "";
    list.forEach(function (r) {
      if (!r || typeof r.id !== "string") { return; }
      var opt = document.createElement("option");
      opt.value = r.id;
      opt.textContent = typeof r.purpose === "string" && r.purpose !== "" ? r.purpose : r.id;
      sel.appendChild(opt);
    });
    if (list.some(function (r) { return r && r.id === "rule-standard"; })) { sel.value = "rule-standard"; }
    showRuleDesc(sel.value);
  }

  // {"責務":"学習規則の欄（t-rule）の値から、学習の要求に入れる規則の鍵を作る（U1410）。鍵は presets.py の preset_apply が読む rule","引数":{"rules":"preset_list の rules"},"戻り値":"{rule: id} または空の辞書（欄が空・一覧に無い時は鍵を入れない）"}
  function ruleKeyFromForm(rules) {
    var sel = document.getElementById("t-rule");
    return OllLearnOps.ruleRequestKey(rules, sel ? sel.value : "");
  }

  document.getElementById("t-lr-mode").addEventListener("change", function () {
    document.getElementById("auto-box").hidden = this.value !== "auto";
  });
  document.getElementById("t-rule").addEventListener("change", function () {
    showRuleDesc(this.value);
  });
  // {"責務":"auto_tune の表（table の行）を、比較の表示行に変えて比較の欄に出す（Z208）。損失は小さいほど良いので、検証値（大きいほど良い）は損失の符号を反転した値にする","処理":["表が配列でなければ比較の欄を隠して終える","各行を {candidate, lr, val: -損失（数でなければ null）, error: null} に変える（tune_compare_view の形）","OllTuneCompareView.tuneCompareText で行を作り、比較の欄に一行ずつ入れる","行が無ければ比較の欄を隠す"],"引数":{"table":"auto_tune の result.table（lr・valid_loss・perplexity・steps_trained・stopped_early）"},"戻り値":"なし","副作用":"auto-compare の一覧の中身と表示を変える","エラー":"例外は投げない（部品が無い時は何も出さない）"}
  function renderTuneCompare(table) {
    var box = document.getElementById("auto-compare");
    box.textContent = "";
    if (!Array.isArray(table) || table.length === 0 || !window.OllTuneCompareView) { box.hidden = true; return; }
    var trials = table.map(function (row) {
      var lr = row && typeof row.lr === "number" ? row.lr : null;
      var loss = row && typeof row.valid_loss === "number" && isFinite(row.valid_loss) ? row.valid_loss : null;
      return { candidate: lr === null ? "候補" : "学習率 " + String(lr), lr: lr, val: loss === null ? null : -loss, shown: loss, error: null };
    });
    window.OllTuneCompareView.tuneCompareText(trials).forEach(function (line) {
      var li = document.createElement("li");
      li.textContent = line;
      box.appendChild(li);
    });
    box.hidden = false;
  }

  document.getElementById("auto-start").addEventListener("click", function () {
    run("auto_tune", validateAuto, AUTO_MAP, "auto-status", function (res) {
      var r = res.result || {};
      if (typeof r.best_lr === "number") { document.getElementById("t-lr").value = String(r.best_lr); } // 値は画面の欄だけに入れ、保存しない
      renderTuneCompare(r.table); // 試行の比較を出す（Z208）
      return autoSummary(r);
    });
  });
  document.getElementById("train-stop").addEventListener("click", requestStop);
  ["eval-cancel", "compare-cancel", "fetch-cancel"].forEach(function (id) { // 取り消しの入口は一つ（N301）
    document.getElementById(id).addEventListener("click", cancelRunning);
  });
  document.getElementById("eval-form").addEventListener("submit", function (ev) {
    ev.preventDefault();
    run("evaluate", validateEval, EVAL_MAP, "eval-status", function (res) {
      var r = res.result || {};
      lastEval = r; // 評価の値を学習の進み具合の行にも出す（W4）
      recordEvalHistory(r);
      renderMetrics();
      return "loss " + fmt(r.loss) + " / perplexity " + fmt(r.perplexity) + " / tokens " + r.tokens;
    });
  });
  // ---- 評価の履歴（W31）: 評価の結果を localStorage に残し、直近の一覧を出す。保存できなければ履歴は空として続ける ----

  // {"責務":"localStorage の参照を得る。使えない環境（例外・無効）では null を返す","処理":["window.localStorage を try で読む","例外なら null"],"戻り値":"Storage または null","エラー":"例外は投げない"}
  function evalHistoryStorage() {
    try { return window.localStorage || null; } catch (err) { return null; }
  }

  // {"責務":"評価の結果を履歴の先頭に足して保存し、一覧を描き直す","処理":["現在の履歴を読む（壊れていれば空）","EvalHistory.add で一件足す（評価の値が無ければ増えない）","保存を試み、失敗しても画面は続ける","一覧を描く"],"引数":{"r":"evaluate の result（loss・perplexity・tokens）"},"戻り値":"なし","エラー":"保存の失敗は握りつぶし、履歴は空として扱う","副作用":"localStorage の oll.learn.eval.history.v1 を書き換え、eval-history の表示を書き換える"}
  function recordEvalHistory(r) {
    var storage = evalHistoryStorage();
    var list = EvalHistory.add(EvalHistory.load(storage), r);
    EvalHistory.save(storage, list);
    renderEvalHistory(list);
  }

  // {"責務":"履歴の一覧（eval-history）を新しい順に描く。空なら案内の文を出す","処理":["引数が無ければ localStorage から読む","一件ずつ EvalHistory.describe の文字にして li で並べる","件数が 0 なら eval-history-empty を表示し、あれば隠す"],"引数":{"list":"履歴の配列（省略可）"},"戻り値":"なし","エラー":"例外は投げない","副作用":"eval-history と eval-history-empty の表示を書き換える"}
  function renderEvalHistory(list) {
    var items = Array.isArray(list) ? list : EvalHistory.load(evalHistoryStorage());
    var ol = document.getElementById("eval-history");
    var empty = document.getElementById("eval-history-empty");
    if (!ol) { return; }
    ol.textContent = "";
    items.forEach(function (e) {
      var li = document.createElement("li");
      li.textContent = EvalHistory.describe(e);
      ol.appendChild(li);
    });
    if (empty) { empty.hidden = items.length > 0; }
  }
  renderEvalHistory();

  // ---- GPU 退避計画の記録（G13）: 状態 JSON の記録を読み取りだけで出す。記録が無ければ「記録なし」 ----

  // {"責務":"退避計画の記録の欄（eviction-summary・eviction-list）を描く。読み取りだけで状態は書き換えない","処理":["EvictionPanel.parse で記録を表示用の配列にする（引数が無い・壊れていれば空）","EvictionPanel.render で案内の文と一覧を描く"],"引数":{"raw":"状態 JSON の文字列または配列（省略可。省略時は記録なし）"},"戻り値":"なし","エラー":"例外は投げない","副作用":"eviction-summary と eviction-list の表示を書き換える"}
  function renderEviction(raw) {
    var list = EvictionPanel.parse(raw === undefined ? null : raw);
    EvictionPanel.render(document, list, { summary: "eviction-summary", list: "eviction-list" });
  }
  renderEviction();

  // {"責務":"退避の見積もりの欄の実行ボタン。入力を要求にし、utility_evacuation_plan の summary の一行を退避欄に出す（W16）","処理":["OllEvacuationForm.buildRequest で入力を要求にする（誤りは欄の下に出して終える）","callOp で utility_evacuation_plan を呼ぶ","結果の summary を eviction-plan-summary に出す。失敗は理由を出す"],"引数":{},"戻り値":"なし","副作用":"eviction-plan-summary の文を書き換える。状態ファイルには触れない（読むだけの op）","エラー":"通信や検査の失敗は画面に文で出し、例外は投げない"}
  (function initEvacuationPlan() {
    var btn = document.getElementById("eviction-plan-run");
    if (!btn || !window.OllEvacuationForm) { return; }
    var out = document.getElementById("eviction-plan-summary");
    btn.addEventListener("click", function () {
      var F = window.OllEvacuationForm;
      var built = F.buildRequest(document.getElementById("eviction-plan-gens").value,
        document.getElementById("eviction-plan-free").value,
        document.getElementById("eviction-plan-need").value);
      if (!built.ok) { out.textContent = built.error; out.className = "status error"; return; }
      out.className = "status";
      out.textContent = "見積もっています…";
      callOp("utility_evacuation_plan", built.req).then(function (res) {
        var payload = res && res.result !== undefined ? res.result : res;
        var text = F.summaryText(payload); // 要約が作れた時は従来どおりこの文を出す
        // 要約が空で、結果がオブジェクトの時だけ、操作の結果の文（op_result_view）を出す
        if (!text && payload && typeof payload === "object" && typeof opResultView !== "undefined") {
          text = opResultView.formatOpResult("utility_evacuation_plan", payload); // 生の結果を平文で見せる（textContent で入れる）
        }
        out.textContent = text || "見積もりの結果を読めませんでした";
      }).catch(function (e) {
        out.textContent = "見積もりに失敗しました: " + String(e.message || e);
        out.className = "status error";
      });
    });
  })();

  // ---- 保存世代の容量の見積もり（H07）: 世代数と 1 件の大きさから容量を出す。計算は budget_estimate.js に任せ、サーバーの op は呼ばない ----

  // {"責務":"容量の見積もりの欄（bgt-count・bgt-size）の値から、結果の欄（bgt-result）の文を描く。読み取りだけで状態は書き換えない","処理":["二つの欄の値を OllBudgetEstimate.budgetText に渡す","誤りなら理由の文、正しければ合計バイトと GB の文が結果の欄に出る"],"引数":{},"戻り値":"なし","エラー":"例外は投げない","副作用":"bgt-result の表示を書き換える"}
  function renderBudgetEstimate() {
    var countEl = document.getElementById("bgt-count");
    var sizeEl = document.getElementById("bgt-size");
    var resultEl = document.getElementById("bgt-result");
    if (!countEl || !sizeEl || !resultEl || typeof OllBudgetEstimate === "undefined") { return; }
    resultEl.textContent = OllBudgetEstimate.budgetText(countEl.value, sizeEl.value);
  }
  document.getElementById("bgt-count").addEventListener("input", renderBudgetEstimate);
  document.getElementById("bgt-size").addEventListener("input", renderBudgetEstimate);
  renderBudgetEstimate();

  // ---- 比較（U1201）: 二つの成果物を同じ評価データで evaluate し、並べて出す。評価の仕組みは変えない ----
  var CMP_MAP = { a: "c-a", b: "c-b", dataset: "c-dataset", device: "c-device" }; // 比較の入力欄の対応

  // {"責務":"比較の検査を通った要求を、既存の評価の op（evaluate）へ A・B の順に送り、並べた表と判定を出す","処理":["検査が通らなければ誤りを出して送らない","A・B を一件ずつ順に送る（同時に送らない）","結果を表とまとめの一行にする"],"副作用":"通信・表示。busy の間は他の操作を止める"}
  function runCompare() {
    var statusEl = document.getElementById("compare-status");
    if (busy) { return; }
    var chk = OllLearnOps.validateCompare(readForm(CMP_MAP));
    showErrors(CMP_MAP, chk.errors, statusEl);
    if (!chk.ok) { return; }
    beginCancellable("比較", "compare-progress"); // 比較は取り消せる（N301）
    setBusy(true);
    statusEl.textContent = "実行中です…";
    statusEl.className = "status";
    var results = [];
    // 比較の応答には進捗の数値（step・総数）が無いため、progressLine は出さない（progress values are unavailable）。取り消しは画面の待ちをやめるだけ（N301）
    chk.reqs.reduce(function (p, req) {
      return p.then(function () {
        return callOp(OllLearnOps.COMPARE_OP, req).then(function (res) { results.push(res.result || {}); });
      });
    }, Promise.resolve()).then(function () {
      renderCompare(chk.labels, results);
      statusEl.textContent = "比べました。";
    }).catch(function (e) {
      statusEl.textContent = String(e.message || e);
      statusEl.className = "status error";
    }).then(function () { endCancellable(); setBusy(false); });
  }

  // {"責務":"比較の結果を表（成果物・loss・perplexity・tokens）と判定の一行にする（文字は textContent で入れる）","引数":{"labels":"[A の名前, B の名前]","results":"[A の評価の結果, B の評価の結果]"},"副作用":"表とまとめの欄を書き換える"}
  function renderCompare(labels, results) {
    var tbody = document.querySelector("#compare-out tbody");
    tbody.textContent = "";
    labels.forEach(function (label, i) {
      var r = results[i] || {};
      var tr = document.createElement("tr");
      [label, orDash(r.loss), orDash(r.perplexity), orDash(r.tokens)].forEach(function (text) {
        var td = document.createElement("td");
        td.textContent = String(text);
        tr.appendChild(td);
      });
      tbody.appendChild(tr);
    });
    document.getElementById("compare-summary").textContent = OllLearnOps.compareSummary(labels[0], results[0], labels[1], results[1]);
  }

  // {"責務":"値を表示用にする（無い値は「-」）","引数":{"x":"値"},"戻り値":"文字列"}
  function orDash(x) { return x === undefined || x === null ? "-" : fmt(x); }

  document.getElementById("compare-form").addEventListener("submit", function (ev) {
    ev.preventDefault();
    runCompare();
  });

  // {"責務":"直近の progress から順番待ちの見積もり（wait_estimate_op・推定）を一行に出す。速度が無ければ「不明」","処理":["step と elapsed_seconds から 1 反復の秒数（経過 ÷ step）を作り、残りの反復数を件数にして callOp で呼ぶ","step が変わらない時は呼ばない","失敗や数でない応答は「不明」"],"引数":{"last":"直近の progress の data（無ければ null）"},"戻り値":"なし","副作用":"train-wait の表示を書き換え、通信を行う"}
  var lastWaitStep = null;
  function showWaitEstimate(last) {
    var el = document.getElementById("train-wait");
    if (!el) { el = document.createElement("p"); el.id = "train-wait"; el.className = "status"; document.getElementById("train-elapsed").insertAdjacentElement("afterend", el); }
    var ok = last && typeof last.step === "number" && last.step > 0 && typeof last.elapsed_seconds === "number" && last.elapsed_seconds > 0 && typeof last.steps === "number";
    if (!ok) { lastWaitStep = null; el.textContent = "待ちの見積もり: 不明"; return; }
    if (last.step === lastWaitStep) { return; }
    lastWaitStep = last.step;
    var req = { seconds_per_iter: last.elapsed_seconds / last.step, waiting_count: Math.max(0, Math.round(last.steps - last.step)) };
    callOp("wait_estimate_op", req).then(function (doc) {
      var sec = doc && doc.result;
      el.textContent = typeof sec === "number" ? "待ちの見積もり: 約 " + OllLearnOps.formatElapsed(sec) + "（推定）" : "待ちの見積もり: 不明";
    }).catch(function () { el.textContent = "待ちの見積もり: 不明"; });
  }

  // ---- 進捗と経過時間（U1202・O7）: EVENT 行の progress から、経過・残り・損失と損失の推移の折れ線を出す ----

  // {"責務":"今の学習の EVENT 行（trainEvents）から、経過時間・残り・損失・step の一行と、損失の推移の折れ線を描く","処理":["最後の progress の数値だけを一行にする（無ければ空）","一行の末尾に損失の傾き（LossTrendLabel.trendText、U3306）を足す。読み込まれていなければ足さない","損失の推移は OllLearnOps.lossPoints の点を polyline に入れる"],"副作用":"train-elapsed の表示と loss-line の points を書き換える"}
  function renderMetrics() {
    var last = null;
    trainEvents.forEach(function (ev) { if (ev && ev.name === "progress" && ev.data) { last = ev.data; } });
    showWaitEstimate(last);
    var el = document.getElementById("train-elapsed");
    // 直近の評価の損失と困惑度（W4）。評価が無ければ空
    var evalText = lastEval && typeof lastEval.loss === "number"
      ? "評価 loss " + fmt(lastEval.loss) + (typeof lastEval.perplexity === "number" ? " / perplexity " + fmt(lastEval.perplexity) : "")
      : "";
    if (!last) { el.textContent = evalText; }
    else {
      var parts = ["経過 " + OllLearnOps.formatElapsed(last.elapsed_seconds)];
      // 残り時間は一つだけ出す（W43）。サーバーの eta_seconds があればそれを優先し、無い時だけ推定（W38）を出す
      var serverEta = typeof last.eta_seconds === "number" ? "残り約 " + OllLearnOps.formatElapsed(last.eta_seconds) : "";
      if (typeof OllEtaEstimate !== "undefined") {
        var remainText = OllEtaEstimate.chooseRemainingText(serverEta, last.elapsed_seconds, last.step, last.steps);
        // 既存の残り時間が空の時だけ、進捗の ETA 文（progress_view.js の etaText）で補う。残りは一つだけ出す（W43）
        if (!remainText && typeof last.step === "number" && typeof last.steps === "number" && typeof last.elapsed_seconds === "number") {
          remainText = OllProgressView.etaText(last.elapsed_seconds, last.step, last.steps);
        }
        if (remainText) { parts.push(remainText); }
      } else if (serverEta) {
        parts.push(serverEta);
      }
      if (typeof last.loss === "number") { parts.push("損失 " + fmt(last.loss)); }
      // 進捗の一行（progress_view.js の progressLine）。総数が無い時は「総数が不明」と出る
      if (typeof last.step === "number" && typeof last.steps === "number") { parts.push(OllProgressView.progressLine(last.step, last.steps, "step")); }
      // 損失の傾き（U3306）。既に画面にある損失の列だけから作る。読み込まれていない時は従来の行のまま
      if (typeof LossTrendLabel !== "undefined") { parts.push(LossTrendLabel.trendText(trainEvents)); }
      if (evalText) { parts.push(evalText); }
      el.textContent = parts.join(" / ");
    }
    var line = document.getElementById("loss-line");
    if (line) { line.setAttribute("points", OllLearnOps.lossPolyline(OllLearnOps.lossPoints(trainEvents), 300, 120, 8)); }
  }

  // ---- 追加学習（U1202・O3）: 一覧で選んだ成果物を元に、既存の train op を init_model_dir 付きで呼ぶ。学習の設定は上の欄のまま ----

  // {"責務":"追加学習の検査: 上の学習の欄の値を validateTrain で検査し、元の成果物を加えた要求を作る","引数":{"v":"readForm(TRAIN_MAP) の値"},"戻り値":"{ok, req, errors}（OllLearnOps.buildContinueRequest の結果）"}
  function validateContinue(v) {
    var chk = validateTrain(v);
    if (!chk.ok) { return chk; }
    return OllLearnOps.buildContinueRequest(chk.req, continueBase);
  }

  document.getElementById("continue-start").addEventListener("click", function () {
    if (busy) { return; }
    document.getElementById("train-progress").textContent = "";
    trainEvents = [];
    renderMetrics();
    run(OllLearnOps.CONTINUE_OP, validateContinue, TRAIN_MAP, "continue-status", function (res, req) {
      var r = res.result || {};
      if (r.stopped) { return "続きの学習を停止しました（step " + r.stopped_at_step + "）。保存先: " + req.out_dir; }
      var list = loadList().filter(function (x) { return x !== req.out_dir; });
      list.unshift(req.out_dir);
      saveList(list);
      renderArtifacts();
      return "続きの学習が終わりました。元: " + req.init_model_dir + " / 保存先: " + req.out_dir + (r.perplexity !== undefined ? "（perplexity " + fmt(r.perplexity) + "）" : "");
    }, function (ev) { addProgress(eventLine(ev)); trainEvents.push(ev); renderMetrics(); });
  });

  // {"責務":"続きを学習する元の成果物を選ぶ（一覧の操作から呼ぶ）","引数":{"p":"成果物の保存先"},"副作用":"continueBase と continue-text を書き換え、ボタンの可否を直す"}
  function chooseContinueBase(p) {
    continueBase = p;
    document.getElementById("continue-text").textContent = "続きを学習する元: " + p + "（学習の設定は上の欄の値のまま。出力先は元と違うフォルダにします）";
    setBusy(busy);
  }

  var FETCH_MAP = { repo: "f-repo", token: "f-token" }; // 元モデルの取得の入力欄の対応（U942 の補完）

  // {"責務":"元モデルの取得の入力を検査する。repo は org/name の形にし、token は空なら送らない（HF_TOKEN の経路を使う）","引数":{"v":"readForm の値（repo・token）"},"戻り値":"{ok, req, errors}。req に token は、空でない時だけ入る"}
  function validateFetch(v) {
    var errors = {};
    var req = {};
    var repo = typeof v.repo === "string" ? v.repo.trim() : "";
    if (!/^[^\/\s]+\/[^\/\s]+$/.test(repo)) { errors.repo = "org/name の形で入力してください"; } else { req.repo = repo; }
    var tok = typeof v.token === "string" ? v.token.trim() : "";
    if (tok) { req.token = tok; } // 空の時は token のキーを送らない（公開モデルは token 無しで取得できる）
    return Object.keys(errors).length ? { ok: false, req: {}, errors: errors } : { ok: true, req: req, errors: {} };
  }

  // {"責務":"neo_call の欄（名前と JSON の引数）を読み、callOp で /ops/neo_call を呼んで結果を箱に出す","処理":["名前の空を確かめる","引数の文字列を JSON として読む（空は []）","引数が配列かを確かめる","callOp(\"neo_call\", {name, args}) を呼び、結果の JSON を箱に出す"],"引数":{"ev":"送信の出来事"},"戻り値":"なし","副作用":"通信（/ops/neo_call）と結果の箱の文字の書き換え。誤りの時は通信しない","エラー":"引数が JSON でない・配列でない・名前が空の時は箱に文言を出す。通信の失敗は箱に出す"}
  function neoCallSubmit(ev) {
    ev.preventDefault();
    var box = document.getElementById("neo-call-result");
    var name = document.getElementById("neo-call-name").value.trim();
    var argsText = document.getElementById("neo-call-args").value.trim();
    // 名前は空なら通信せずに知らせる
    if (name === "") { box.textContent = "名前を入力してください"; return; }
    var args;
    // 引数は空なら空の配列、それ以外は JSON として読む
    try { args = argsText === "" ? [] : JSON.parse(argsText); } catch (err) { box.textContent = "引数の JSON の形が正しくありません: " + err.message; return; }
    if (!Array.isArray(args)) { box.textContent = "引数は JSON の配列（例: [1, \"a\"]）で入力してください"; return; }
    box.textContent = "実行中です…";
    callOp("neo_call", { name: name, args: args }).then(function (doc) {
      box.textContent = JSON.stringify(doc, null, 2);
    }).catch(function (err) {
      box.textContent = "失敗しました: " + (err && err.message ? err.message : err);
    });
  }
  document.getElementById("neo-call-form").addEventListener("submit", neoCallSubmit);


  document.getElementById("fetch-form").addEventListener("submit", function (ev) {
    ev.preventDefault();
    var el = document.getElementById("f-token");
    var fetchStatus = document.getElementById("fetch-status");
    var wasBusy = busy; // 実行中の送信は run が何もしないので、開始の文を出さない
    // 送信は run に任せる。入力の値は run の中で読まれるので、その後に空にする（保存しない）
    run("model_fetch", validateFetch, FETCH_MAP, "fetch-status", function (res) {
      return OllFetchStage.fetchStageText("done", { files: res && res.files }); // 完了の段階（W37）
    });
    // 開始の段階（W37）: run は開始の時に「実行中です…」を出すので、取得の開始の文に置き換える。失敗の文は run の catch が出す
    if (!wasBusy && fetchStatus.textContent === "実行中です…") {
      fetchStatus.textContent = OllFetchStage.fetchStageText("start");
    }
    el.value = "";
  });

  // {"責務":"取得の計画の入力（repo・filename・保存先）を読み、utility_hf_fetch_plan_op を呼んで結果を欄に出す","処理":["repo・filename・保存先の値を読み、前後の空白を除く","callOp(\"utility_hf_fetch_plan_op\", {repo, filename, dest_dir}) を呼ぶ","結果の要点（opSummaryText）と JSON を結果の欄に出す"],"引数":{"ev":"ボタンの押下の出来事"},"戻り値":"なし","副作用":"通信（/ops/utility_hf_fetch_plan_op）と結果の欄の文字の書き換え。取得そのものは行わない","エラー":"通信の失敗は結果の欄に理由を出す"}
  function fetchPlanClick(ev) {
    var out = document.getElementById("fetch-plan-result");
    var req = {
      repo: document.getElementById("f-repo").value.trim(),
      filename: document.getElementById("f-filename").value.trim(),
      dest_dir: document.getElementById("f-dest-dir").value.trim()
    };
    out.value = "確認しています…";
    callOp("utility_hf_fetch_plan_op", req).then(function (res) {
      var payload = res && res.result !== undefined ? res.result : res;
      out.value = window.opSummaryView.opSummaryText("utility_hf_fetch_plan_op", payload) + "\n\n" + JSON.stringify(payload, null, 2);
      // 取得計画の要点（容量と空き容量の比較）を、既存の結果の下に足す（fetch_plan_text.js）
      try { out.value += "\n\n" + window.fetchPlanText.fetchPlanText(payload); } catch (err) { out.value += "\n\n取得計画の要点を出せません: " + err.message; }
    }).catch(function (err) {
      out.value = "失敗しました: " + (err && err.message ? err.message : err);
    });
  }
  document.getElementById("fetch-plan").addEventListener("click", fetchPlanClick);

  document.getElementById("token-box").addEventListener("submit", function (ev) {
    ev.preventDefault();
    var el = document.getElementById("token-input");
    token = el.value || null;
    el.value = "";
    document.getElementById("token-box").hidden = true;
  });


  // ---- 一画面の導入（U540）: 環境の確認 → 用途の選択 → 開始 ----
  var ENV_OPS_HEADERS = function () { var h = { "Content-Type": "application/json" }; if (token) { h.Authorization = "Bearer " + token; } return h; };
  var SUPPORTED_ARCH = ["transformer", "lstm"]; // この画面の学習が受ける構造（validateTrain と同じ）
  var PRESET_FIELDS = { arch: "t-arch", steps: "t-steps", batch_size: "t-batch", d_model: "t-dmodel", n_layer: "t-layer", n_head: "t-head", context: "t-context" }; // 用途の設定 → 入力欄
  var DEFAULT_PRESET = "size-small"; // 機器の候補が取れない時の既定（いちばん小さい用途）
  var envState = { presets: [], rules: [], recommended: [] };

  // {"責務":"バイト数を GB の文字列にする（環境の表示用）","引数":{"n":"バイト数。数でなければ null"},"戻り値":"例: 7.5 GB。取れなければ「不明」"}
  function gbText(n) { return typeof n === "number" && n > 0 ? (n / 1073741824).toFixed(1) + " GB" : "不明"; }

  // {"責務":"機器の判定と類型を、一般の人向けの一文にする（U540）","引数":{"res":"GET /resources の本文（無ければ null）","prof":"profile_defaults の result（無ければ null）"},"戻り値":"文字列。両方取れない時は取得できない旨"}
  function envSummary(res, prof) {
    if (!res && !prof) { return "機器の情報を取得できませんでした。そのまま進めても構いません（既定の小さい値を使います）。"; }
    var parts = [];
    if (prof && typeof prof.type === "string") {
      parts.push("あなたの機器は類型 " + prof.type + (prof.reason ? "（" + prof.reason + "）" : "") + " です");
    }
    if (res) {
      parts.push("メモリの空き " + gbText(res.ram_free_bytes) + " / GPU の空き " + (res.vram_free_bytes ? gbText(res.vram_free_bytes) : "なし") + (typeof res.cores === "number" ? " / コア " + res.cores : ""));
    }
    var d = prof && prof.defaults;
    if (d && typeof d.threads === "number") {
      parts.push("既定の使い方: スレッド " + d.threads + "・優先度 " + d.nice + "・メモリ上限 " + d.ram_limit_mb + " MB");
    }
    return parts.join("。 ");
  }

  // {"責務":"用途を選び、入力欄へ設定を入れる（U540）。この画面が受けない構造（gru など）の用途は呼ばれない","引数":{"p":"{id, settings}"},"副作用":"入力欄の値を書き換える"}
  function applyPreset(p) {
    var st = (p && p.settings) || {};
    Object.keys(PRESET_FIELDS).forEach(function (k) {
      if (st[k] !== undefined) { document.getElementById(PRESET_FIELDS[k]).value = String(st[k]); }
    });
  }

  // {"責務":"用途の一覧を、ラジオ選択で描く。おすすめ（機器の候補）を先頭にして既定で選ぶ（U540）","引数":{"presets":"preset_list の presets","recommended":"機器の候補の id の配列"},"副作用":"一覧の表示を入れ替え、既定の用途を入力欄へ反映する"}
  function renderPresets(presets, recommended) {
    var box = document.getElementById("preset-list");
    var list = (Array.isArray(presets) ? presets : []).filter(function (p) { return p && p.settings && SUPPORTED_ARCH.indexOf(p.settings.arch) >= 0; });
    list.sort(function (a, b) { return (recommended.indexOf(b.id) >= 0) - (recommended.indexOf(a.id) >= 0); }); // 安定な並べ替え（おすすめが先）
    box.querySelectorAll("label").forEach(function (n) { n.remove(); });
    document.getElementById("preset-empty").hidden = list.length > 0;
    var pick = list.filter(function (p) { return recommended.indexOf(p.id) >= 0; })[0] || list.filter(function (p) { return p.id === DEFAULT_PRESET; })[0] || list[0];
    list.forEach(function (p) {
      var label = document.createElement("label");
      var radio = document.createElement("input");
      radio.type = "radio"; radio.name = "preset"; radio.value = p.id; radio.id = "preset-" + p.id;
      radio.addEventListener("change", function () { applyPreset(p); });
      var text = document.createElement("span");
      text.textContent = p.id + "：" + (p.purpose || "") + (recommended.indexOf(p.id) >= 0 ? "（この機器のおすすめ）" : "");
      label.appendChild(radio); label.appendChild(text);
      box.appendChild(label);
      if (p === pick) { radio.checked = true; applyPreset(p); }
    });
  }

  // {"責務":"認証なしの GET /resources を読む（loopback の表示用）","戻り値":"Promise<辞書または null>。失敗は null"}
  function fetchResources() {
    return fetch("/resources").then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
  }

  // {"責務":"学習の時間帯の欄（t-win-start・t-win-end、時の整数）を、資源の時間帯の表示に使う HH:MM の窓に変え、現在時刻との関係を資源の欄（resource-window）に一行出す（Z209）","処理":["両方の欄が 0〜23 の整数で、開始と終了が違う時だけ {start: HH:00, end: HH:00} を作る","作れなければ資源の欄を隠す（時間帯を使わない時は何も出さない）","作れた時は現在時刻の時と分を渡し、OllResourceWindowView.windowStatusText の一行を出す"],"引数":{},"戻り値":"なし","副作用":"resource-window の文字と表示を変える。保存はしない","エラー":"部品が無い・形が不正な時は隠すだけで例外は投げない"}
  function renderResourceWindow() {
    var box = document.getElementById("resource-window");
    var s = document.getElementById("t-win-start").value.trim();
    var e = document.getElementById("t-win-end").value.trim();
    var okS = /^\d{1,2}$/.test(s) && Number(s) <= 23;
    var okE = /^\d{1,2}$/.test(e) && Number(e) <= 23;
    if (!window.OllResourceWindowView || !okS || !okE || Number(s) === Number(e)) { box.hidden = true; box.textContent = ""; return; }
    var pad = function (t) { return (Number(t) < 10 ? "0" : "") + String(Number(t)) + ":00"; };
    var now = new Date();
    try {
      box.textContent = window.OllResourceWindowView.windowStatusText({ start: pad(s), end: pad(e) }, { hour: now.getHours(), minute: now.getMinutes() });
      box.hidden = false;
    } catch (err) { box.hidden = true; box.textContent = ""; }
  }
  document.getElementById("t-win-start").addEventListener("change", renderResourceWindow);
  document.getElementById("t-win-end").addEventListener("change", renderResourceWindow);

  // {"責務":"資源の上限（CPU・VRAM・時間帯）の欄の値が全て正しい時だけ、資源の上限の表示文（resource-limit）を出す（Z221）","処理":["CPU は 1〜100 の整数、VRAM は 0 より大きい数、時間帯は両方 0〜23 の整数で開始と終了が違う時を確かめる","全て正しい時は HH:00 の窓にして OllResourceLimitText.resourceLimitText で文を作り表示する","一つでも欠けたり部品が無い時は表示を隠す"],"引数":{},"戻り値":"なし","副作用":"resource-limit の文字と表示を変える。保存はしない","エラー":"部品が無い・検査で外れた時は隠すだけで例外は投げない"}
  function renderResourceLimit() {
    var box = document.getElementById("resource-limit");
    if (!box) { return; }
    var hide = function () { box.hidden = true; box.textContent = ""; };
    var cpuRaw = document.getElementById("t-cpu-percent").value.trim();
    var vramRaw = document.getElementById("t-vram-gb").value.trim();
    var s = document.getElementById("t-win-start").value.trim();
    var e = document.getElementById("t-win-end").value.trim();
    var cpu = Number(cpuRaw);
    var okCpu = /^\d{1,3}$/.test(cpuRaw) && cpu >= 1 && cpu <= 100;
    var vram = Number(vramRaw);
    var okVram = /^\d+(\.\d+)?$/.test(vramRaw) && isFinite(vram) && vram > 0;
    var okS = /^\d{1,2}$/.test(s) && Number(s) <= 23;
    var okE = /^\d{1,2}$/.test(e) && Number(e) <= 23;
    if (!window.OllResourceLimitText || !okCpu || !okVram || !okS || !okE || Number(s) === Number(e)) { hide(); return; }
    var pad = function (t) { return (Number(t) < 10 ? "0" : "") + String(Number(t)) + ":00"; };
    try {
      box.textContent = window.OllResourceLimitText.resourceLimitText({ cpu_percent: cpu, vram_gb: vram, window: { start: pad(s), end: pad(e) } });
      box.hidden = false;
    } catch (err) { hide(); }
  }
  ["t-cpu-percent", "t-vram-gb", "t-win-start", "t-win-end"].forEach(function (id) {
    document.getElementById(id).addEventListener("change", renderResourceLimit);
  });

  // {"責務":"環境の確認: 資源・類型・用途の一覧を取り、一画面の表示へ反映する（U540）","処理":["三つを並行して取る（どれが失敗しても他は使う）","要約を出し、用途の一覧を描く"],"副作用":"通信・表示"}
  function checkEnv() {
    var summary = document.getElementById("env-summary");
    summary.textContent = "確認しています…";
    function op(name, req) {
      return fetch("/ops/" + name, { method: "POST", headers: ENV_OPS_HEADERS(), body: JSON.stringify(req) })
        .then(function (r) { return r.ok ? r.json() : null; }).then(function (d) { return d && d.result ? d.result : null; }).catch(function () { return null; });
    }
    return Promise.all([fetchResources(), op("profile_defaults", { intent: "none" }), op("preset_list", {})]).then(function (all) {
      var res = all[0], prof = all[1], presets = all[2];
      summary.textContent = envSummary(res, prof);
      envState.recommended = res && Array.isArray(res.alternatives) ? res.alternatives.map(function (a) { return a && a.id; }) : [];
      envState.presets = presets && presets.presets ? presets.presets : [];
      envState.rules = presets && Array.isArray(presets.rules) ? presets.rules : [];
      renderRuleOptions(envState.rules);
      renderPresets(envState.presets, envState.recommended);
      renderIdle(res && res.idle_monitor);
      renderResourceWindow(); // 資源の時間帯の一行を、現在時刻で出し直す（Z209）
    });
  }

  // ---- 設定の保存と読込（U1401・O4）。資源・時間枠・学習規則の欄の値を名前を付けて保存し、読んで欄へ戻す ----
  var PROFILE_MAP = { device: "t-device", precision: "t-precision", auto_minutes: "t-auto-min", lr_mode: "t-lr-mode", review_preset: "t-night-preset" }; // 設定の欄の対応（保存の鍵 → 入力欄の id）。秘密の欄は入れない

  // {"責務":"設定の状態の文を出す（誤りは error の表示にする）","引数":{"msg":"表示する文","isError":"誤りなら真"},"副作用":"状態の欄の文と見た目を変える"}
  function showProfileState(msg, isError) {
    var st = document.getElementById("profile-status");
    st.textContent = msg;
    st.className = isError ? "status error" : "status";
  }

  // {"責務":"設定を名前を付けて保存する（profile_save を呼ぶ）","処理":["置き場（f-root）・名前・設定の欄の値を集めて検査する","検査が通れば profile_save を呼び、結果を状態の欄に出す"],"副作用":"通信・状態の表示。値は保存しない（成果物フォルダへ保存される）"}
  function saveProfile() {
    var chk = OllLearnOps.buildProfileSaveRequest(document.getElementById("f-root").value, document.getElementById("profile-name").value, readForm(PROFILE_MAP));
    if (!chk.ok) { showProfileState(Object.keys(chk.errors).map(function (k) { return chk.errors[k]; }).join(" / "), true); return; }
    showProfileState("保存しています…", false);
    callOp(chk.op, chk.req).then(function () {
      showProfileState("設定を保存しました: " + chk.req.name, false);
    }).catch(function (e) { showProfileState("保存できません: " + String(e.message || e), true); });
  }

  // {"責務":"名前を付けて保存した設定を読み、画面の欄へ戻す（profile_load を呼ぶ）","処理":["置き場と名前を検査する","読めたら、秘密を除いた値を PROFILE_MAP の欄へ入れる（選択欄は選択肢にある値だけ入れる）"],"副作用":"通信・欄の値の変更・状態の表示"}
  function loadProfile() {
    var chk = OllLearnOps.buildProfileLoadRequest(document.getElementById("f-root").value, document.getElementById("profile-name").value);
    if (!chk.ok) { showProfileState(Object.keys(chk.errors).map(function (k) { return chk.errors[k]; }).join(" / "), true); return; }
    showProfileState("読み込んでいます…", false);
    callOp(chk.op, chk.req).then(function (res) {
      var vals = OllLearnOps.profileToValues(res);
      var applied = 0;
      Object.keys(PROFILE_MAP).forEach(function (k) {
        if (!Object.prototype.hasOwnProperty.call(vals, k)) { return; }
        var el = document.getElementById(PROFILE_MAP[k]);
        var v = String(vals[k]);
        if (el.tagName === "SELECT" && !Array.prototype.some.call(el.options, function (o) { return o.value === v; })) { return; }
        el.value = v;
        el.dispatchEvent(new Event("change")); // 学習率の決め方の切り替えなど、欄に連動する表示を合わせる
        applied++;
      });
      showProfileState(applied > 0 ? "設定を読み込みました（" + applied + " 項目）" : "保存された設定に、この画面で使う項目がありません", applied === 0);
    }).catch(function (e) { showProfileState("読込できません: " + String(e.message || e), true); });
  }

  document.getElementById("profile-save").addEventListener("click", saveProfile);
  document.getElementById("profile-load").addEventListener("click", loadProfile);

  // {"責務":"設定を単独のファイル（profile.json）として書き出す（profile_export を呼ぶ）。既にあれば既存の op が拒否するため、上書きはしない","処理":["置き場（f-root）・名前（profile-name）・書き出し先（profile-file-dest）を検査する","検査が通れば profile_export を呼び、結果を状態の欄に出す"],"副作用":"通信・状態の表示。書き出し先に profile.json を一つ作る"}
  function exportProfileFile() {
    var chk = OllLearnOps.buildProfileExportRequest(document.getElementById("f-root").value, document.getElementById("profile-name").value, document.getElementById("profile-file-dest").value);
    if (!chk.ok) { showProfileState(chk.error, true); return; }
    showProfileState("書き出しています…", false);
    callOp(chk.op, chk.req).then(function () {
      showProfileState("設定を書き出しました（書き出し先: " + chk.req.dest + "）", false);
    }).catch(function (e) { showProfileState("書き出しできません: " + String(e.message || e), true); });
  }

  // {"責務":"指定の設定ファイル（profile.json）を成果物の設定として取り込む（profile_import を呼ぶ）。既にあれば既存の op が拒否するため、上書きはしない","処理":["置き場（f-root）・取り込み先の名前（profile-name）・取り込むファイル（profile-file-source）を検査する","検査が通れば profile_import を呼び、結果を状態の欄に出す（秘密や未知の鍵は op が拒否する）"],"副作用":"通信・状態の表示。取り込み先の成果物に profile.json を一つ作る"}
  function importProfileFile() {
    var chk = OllLearnOps.buildProfileImportRequest(document.getElementById("f-root").value, document.getElementById("profile-name").value, document.getElementById("profile-file-source").value);
    if (!chk.ok) { showProfileState(chk.error, true); return; }
    showProfileState("取り込んでいます…", false);
    callOp(chk.op, chk.req).then(function () {
      showProfileState("設定を取り込みました（取り込み先: " + chk.req.name + "）", false);
    }).catch(function (e) { showProfileState("取り込みできません: " + String(e.message || e), true); });
  }

  document.getElementById("profile-export").addEventListener("click", exportProfileFile);
  document.getElementById("profile-import").addEventListener("click", importProfileFile);

  // ---- 待機中だけ学習する常駐監視（U541） ----
  var IDLE_REASONS = { user_active: "パソコンを使っているため一時停止", cpu_busy: "他の処理が忙しいため一時停止", outside_window: "決めた時間帯の外のため一時停止", no_detection: "使用状況を読めないため安全側で一時停止", resume_wait: "再開を待っています", locked: "画面がロック中のため動作", idle: "使われていないため動作", window_only: "時間帯の中のため動作", disabled: "制約なし" };
  var IDLE_START_REQ = { os_readers: true, idle_threshold_seconds: 300, idle_cpu_threshold_percent: 20, interval_seconds: 30 }; // 一般の人（類型 B・C・F）の既定。入力が 300 秒ない・CPU 20% 以下

  // {"責務":"常駐監視の状態を、停止中・待機中・動作中・一時停止の表示にする（U541）","引数":{"m":"idle_monitor の辞書（無ければ null）"},"戻り値":"{state, detail}。state は上の 4 つのどれか"}
  function idleLabel(m) {
    if (!m || m.running !== true) { return { state: "停止中", detail: "" }; }
    var err = m.last_error ? "（判定の失敗: " + m.last_error + "）" : "";
    if (!m.last || typeof m.last.run !== "boolean") { return { state: "待機中", detail: "最初の判定を待っています" + err }; }
    var why = IDLE_REASONS[m.last.reason] || m.last.reason || "";
    return { state: m.last.run ? "動作中" : "一時停止", detail: why + err };
  }

  // {"責務":"常駐監視の状態を画面に出し、ボタンの可否を合わせる（U541）","引数":{"m":"idle_monitor の辞書"},"副作用":"表示を更新する"}
  function renderIdle(m) {
    var lab = idleLabel(m);
    var on = !!(m && m.running === true);
    document.getElementById("idle-state").textContent = lab.state;
    document.getElementById("idle-detail").textContent = lab.detail;
    document.getElementById("idle-start").disabled = on;
    document.getElementById("idle-stop").disabled = !on;
  }

  // {"責務":"常駐監視を開始・停止し、返った状態を表示する（U541）","引数":{"name":"idle_start か idle_stop"},"副作用":"通信・表示。値は保存しない"}
  function toggleIdle(name) {
    var detail = document.getElementById("idle-detail");
    fetch("/ops/" + name, { method: "POST", headers: ENV_OPS_HEADERS(), body: JSON.stringify(name === "idle_start" ? IDLE_START_REQ : {}) }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (doc) {
        if (r.status === 401) { document.getElementById("token-box").hidden = false; throw new Error("認証が必要です。トークンを入力してください"); }
        if (!r.ok) { throw failError(doc, "失敗しました（" + r.status + "）"); }
        renderIdle(doc);
      });
    }).catch(function (e) { detail.textContent = String(e.message || e) + (e && e.hint ? " " + e.hint : ""); }); // 失敗の対処文があれば添える（U711）
  }

  // {"責務":"常駐監視の状態だけを定期的に読み直す（U541）","副作用":"通信・表示。動いている間だけ読む"}
  function pollIdle() {
    if (document.getElementById("idle-stop").disabled) { return; }
    fetchResources().then(function (res) { if (res) { renderIdle(res.idle_monitor); } });
  }


  // ---- 成果物フォルダの探索と削除（U553） ----
  // {"責務":"置き場の入力を確かめ、artifact_list へ送る要求を作る","引数":{"v":"{root}"},"戻り値":"{ok, req, errors}。root が空なら拒否"}
  function validateFilesList(v) {
    var root = String(v.root || "").trim();
    return root ? { ok: true, req: { root: root }, errors: {} } : { ok: false, req: {}, errors: { root: "成果物の置き場のフォルダを指定してください" } };
  }

  // {"責務":"削除の入力を確かめ、artifact_delete へ送る要求を作る。確認（confirmed）が真でなければ要求を作らない","処理":["置き場と名前が空なら拒否","名前に .. ・絶対パス・区切り文字・: を含めば拒否（サーバーも同じ検査をする）","確認が真の時だけ confirm: true を付ける"],"引数":{"v":"{root, name, confirmed}"},"戻り値":"{ok, req, errors}"}
  function validateFilesDelete(v) {
    var errors = {};
    var root = String(v.root || "").trim();
    var name = String(v.name || "").trim();
    if (!root) { errors.root = "成果物の置き場のフォルダを指定してください"; }
    if (!name) { errors.name = "削除するフォルダの名前を指定してください"; }
    else if (/[\\/:\0]/.test(name) || name === "." || name === "..") { errors.name = "名前は置き場の直下のフォルダ名だけにしてください（.. ・絶対パス・区切り文字は使えません）"; }
    if (!errors.root && !errors.name && v.confirmed !== true) { errors.confirm = "削除の確認が取れていないため、削除しません"; }
    return Object.keys(errors).length ? { ok: false, req: {}, errors: errors } : { ok: true, req: { root: root, name: name, confirm: true }, errors: {} };
  }

  // 一覧で比べる候補に選んだ成果物のフォルダのパス（選んだ順）と、一覧の置き場の実パス（U1408）
  var pickedPaths = [];
  var listedRoot = "";

  // {"責務":"一覧の成果物のうち、使える途中経過（has_checkpoint が真）の件数を数える（W40）","引数":{"entries":"artifact_list の entries（配列でなければ 0 件とみなす）"},"戻り値":"途中経過の件数（数）"}
  function countResumable(entries) {
    return (Array.isArray(entries) ? entries : []).filter(function (e) { return e && e.has_checkpoint === true; }).length;
  }

  // {"責務":"再開を選ぶ前に、途中経過の件数の文を出す。0 件の時は「チェックポイントから再開」を選べないようにする（W40）","引数":{"entries":"artifact_list の entries"},"副作用":"resume-count の文を書き換え、t-resume の可否を変える（0 件では外して選べなくする）"}
  function updateResumeCount(entries) {
    var n = countResumable(entries);
    var txt = document.getElementById("resume-count");
    var box = document.getElementById("t-resume");
    txt.textContent = n > 0 ? "途中経過 " + n + " 件あります" : "途中経過はありません";
    txt.className = "status";
    box.disabled = n === 0;
    if (n === 0) { box.checked = false; }
  }

  // {"責務":"途中経過の件数の文を消し、再開の選択を選べる状態に戻す（一覧が取れなかった時。件数が分からないため）","副作用":"resume-count を空にし、t-resume を選べるようにする"}
  function clearResumeCount() {
    document.getElementById("resume-count").textContent = "";
    document.getElementById("t-resume").disabled = false;
  }

  // {"責務":"置き場の一覧を描く。名前は textContent で入れ、行ごとに比べる候補の選択・評価の欄・削除ボタンを付ける（U1408）","引数":{"entries":"artifact_list の entries"},"戻り値":"行ごとの評価の欄（entries と同じ順）","副作用":"一覧の表示を入れ替え、比べる候補の選択を空にする。途中経過の件数の文も更新する（W40）"}
  function renderFiles(entries) {
    var ul = document.getElementById("files-entries");
    ul.textContent = "";
    pickedPaths = [];
    updatePickState();
    var spans = [];
    (Array.isArray(entries) ? entries : []).forEach(function (e) {
      var li = document.createElement("li");
      var span = document.createElement("span");
      span.className = "path";
      span.textContent = e.name;
      var info = document.createElement("span");
      info.className = "status";
      info.textContent = "種類: " + e.kind + (e.has_checkpoint ? "（チェックポイントあり）" : "") + " / 大きさ: " + formatBytes(e.size_bytes);
      var evalEl = document.createElement("span"); // 評価の要約（U1408）。読み終えるまでは「調べています」
      evalEl.className = "status"; evalEl.textContent = "評価: 調べています…";
      var pick = document.createElement("input"); // 比べる候補に選ぶ（U1408）
      pick.type = "checkbox"; pick.value = OllLearnOps.artifactPath(listedRoot, e.name);
      pick.setAttribute("aria-label", e.name + " を比べる候補にする");
      pick.addEventListener("change", function () { togglePick(pick.value, pick.checked); });
      var del = document.createElement("button");
      del.type = "button"; del.className = "secondary small"; del.textContent = "削除";
      del.setAttribute("aria-label", e.name + " を削除");
      del.addEventListener("click", function () { deleteFile(e.name); });
      li.appendChild(pick); li.appendChild(span); li.appendChild(info); li.appendChild(evalEl);
      if (e.has_checkpoint) { // 途中経過（checkpoint.pt）がある行だけ、そこから再開するボタンを付ける（W15）
        var resumeBtn = document.createElement("button");
        resumeBtn.type = "button"; resumeBtn.className = "secondary small"; resumeBtn.textContent = "この途中経過から再開";
        resumeBtn.setAttribute("aria-label", e.name + " の途中経過から再開する");
        resumeBtn.addEventListener("click", function () { resumeFromList(OllLearnOps.artifactPath(listedRoot, e.name)); });
        li.appendChild(resumeBtn);
        var ckptDel = document.createElement("button"); // 途中経過（checkpoint.pt）だけを消すボタン（W35）。フォルダは残す
        ckptDel.type = "button"; ckptDel.className = "secondary small"; ckptDel.textContent = "途中経過を削除";
        ckptDel.setAttribute("aria-label", e.name + " の途中経過を削除する");
        ckptDel.addEventListener("click", function () { deleteCheckpoint(e.name); });
        li.appendChild(ckptDel);
      }
      li.appendChild(del);
      ul.appendChild(li);
      spans.push(evalEl);
    });
    updateResumeCount(entries); // 再開を選ぶ前に途中経過の件数を出す（W40）
    return spans;
  }

  // {"責務":"一覧で選んだ途中経過の保存先を学習の欄に入れ、「チェックポイントから再開」を選んで学習の入口（train-form）を呼ぶ（W15）","処理":["成果物のフォルダのパスを t-out に入れ、t-resume を真にする","学習の設定は学習の欄の値をそのまま使う（検査は validateTrain に任せる）","train-form の submit を呼び、既存の学習の処理に流す"],"引数":{"p":"途中経過の成果物フォルダのパス"},"副作用":"t-out・t-resume の値を書き換え、files-status に案内を出し、学習を開始する（busy の時は run が何もしない）"}
  function resumeFromList(p) {
    document.getElementById("t-out").value = p;
    document.getElementById("t-resume").checked = true;
    var st = document.getElementById("files-status");
    st.textContent = "「" + p + "」の途中経過から再開します。学習の設定は学習の欄の値を使います。";
    st.className = "status";
    document.getElementById("train-form").dispatchEvent(new Event("submit", { cancelable: true }));
  }

  // 再開ボタンで押せる再開のフォルダ（検査が通った時だけ入る。欄を書き換えたら空に戻す）（G14）
  var resumeStateFolder = "";

  // {"責務":"中断した学習の再開状態を検査し、再開ボタンの可否と理由を画面に出す（G14）","処理":["フォルダの欄が空なら検査せず案内する","resume_state_check を呼び、結果を OllResumeButton.resumeButtonView で判定する","押せる時だけ再開ボタンを有効にする"],"副作用":"resume-state-msg と resume-state-go を書き換え、resumeStateFolder を入れ替える","エラー":"通信の失敗時は再開ボタンを押せなくし、理由を文に出す"}
  function checkResumeState() {
    var folder = document.getElementById("resume-folder").value.trim();
    var msg = document.getElementById("resume-state-msg");
    var go = document.getElementById("resume-state-go");
    resumeStateFolder = "";
    go.disabled = true;
    if (!folder) { msg.textContent = "再開するフォルダを入れてください"; msg.className = "status error"; return Promise.resolve(); }
    msg.textContent = "調べています…"; msg.className = "status";
    return callOp("resume_state_check", { out_dir: folder }).then(function (res) {
      var view = window.OllResumeButton.resumeButtonView((res && res.result) || null);
      resumeStateFolder = view.enabled ? folder : "";
      go.disabled = !view.enabled;
      msg.textContent = view.text;
      msg.className = view.enabled ? "status" : "status error";
    }).catch(function (e) {
      go.disabled = true;
      msg.textContent = "再開の状態を調べられません: " + String(e.message || e);
      msg.className = "status error";
    });
  }

  // {"責務":"比べる候補の選択を一つ足すか外す（選んだ順を保つ）","引数":{"p":"成果物のフォルダのパス","on":"選んだなら真"},"副作用":"pickedPaths と比べるボタンの可否を書き換える"}
  function togglePick(p, on) {
    pickedPaths = pickedPaths.filter(function (x) { return x !== p; });
    if (on) { pickedPaths.push(p); }
    updatePickState();
  }

  // {"責務":"比べるボタンの可否と、選んだ数の文を書き換える（二つ選ばれた時だけ押せる）","副作用":"eval-pick-compare と eval-pick-status を書き換える"}
  function updatePickState() {
    var chk = OllLearnOps.pickPair(pickedPaths);
    document.getElementById("eval-pick-compare").disabled = !chk.ok;
    var st = document.getElementById("eval-pick-status");
    st.textContent = chk.ok ? "比べる二つを選びました。" : chk.error;
    st.className = "status";
  }

  // {"責務":"一覧の各成果物の評価の履歴を一件ずつ読み、行の評価の欄に要約（または「評価なし」・読めない時の理由）を入れる","処理":["成果物ごとに、フォルダのパスから評価の履歴を読む要求を作る（一件ずつ順に送る）","応答の記録から要約の文を作る（OllLearnOps.evalSummary）","読めなければ理由を入れる。行が消えていたら何もしない"],"引数":{"root":"置き場の実パス","entries":"artifact_list の entries","spans":"行ごとの評価の欄（renderFiles の戻り値）"},"副作用":"POST /ops/benchmark_history_read を件数ぶん呼び、評価の欄を書き換える（読むだけ）"}
  function loadEvalSummaries(root, entries, spans) {
    return (Array.isArray(entries) ? entries : []).reduce(function (p, e, i) {
      return p.then(function () {
        var el = spans[i];
        if (!el || !el.isConnected) { return; }
        var built = OllLearnOps.buildEvalHistoryRequest(OllLearnOps.artifactPath(root, e.name));
        return callOp(built.op, built.req).then(function (res) {
          var recs = (res && res.result && res.result.records) || [];
          el.textContent = "評価: " + OllLearnOps.evalSummary(recs);
        }).catch(function (err) {
          el.textContent = "評価の結果を読めません: " + String(err.message || err);
        });
      });
    }, Promise.resolve());
  }

  // {"責務":"選んだ二つを比較の欄（A・B）へ入れ、既存の比較（runCompare）を呼ぶ（U1408）","処理":["比べる二つを pickPair で取り出す（二つでなければ止める）","比較の A・B の欄へ入れる","既存の比較の処理を呼ぶ（評価データの検査は比較の処理に任せる）"],"副作用":"c-a・c-b の値を書き換え、比較を実行する"}
  function comparePicked() {
    var st = document.getElementById("eval-pick-status");
    var chk = OllLearnOps.pickPair(pickedPaths);
    if (!chk.ok) { st.textContent = chk.error; st.className = "status error"; return; }
    document.getElementById("c-a").value = chk.a;
    document.getElementById("c-b").value = chk.b;
    st.textContent = "比較の欄へ入れて比べます。結果は比較の欄に出ます。";
    st.className = "status";
    runCompare();
  }

  document.getElementById("eval-pick-compare").addEventListener("click", comparePicked);
  document.getElementById("ckpt-refresh").addEventListener("click", refreshCkptStatus); // チェックポイントの欄（Z116）は利用者が押した時だけ読む（入力のたびに送らない）
  document.getElementById("ckpt-retention").addEventListener("click", showRetentionSummary); // 保持の結果は利用者が押した時だけ読む（N314）
  document.getElementById("layer-list-btn").addEventListener("click", showLayerList); // 層の大きさは利用者が押した時だけ読む（Z216）

  // {"責務":"チェックポイントの欄（Z116）の入力を確かめ、checkpoint_status へ送る要求を作る。上限の欄が空なら上限なし（0）","処理":["保存先は前後の空白を除いて空でないこと","件数の上限と容量の上限は、空（0 と同じ）か 1 以上の整数であること"],"引数":{"v":"{out_dir, max_count, max_bytes} の文字列"},"戻り値":"{ok, req, errors}。errors は {項目名: 理由}。ok が偽なら req は空"}
  function validateCkptStatus(v) {
    var errors = {};
    var req = {};
    var out = String(v.out_dir || "").trim();
    if (out === "") { errors.out_dir = "保存先が空の時は確かめません"; }
    else { req.out_dir = out; }
    ["max_count", "max_bytes"].forEach(function (k) {
      var raw = String(v[k] || "").trim();
      if (raw === "") { req[k] = 0; return; }
      var n = toInt(raw);
      if (n === null || n < 1) { errors[k] = k + " は 1 以上の整数にしてください（空は上限なし）"; }
      else { req[k] = n; }
    });
    return { ok: Object.keys(errors).length === 0, req: Object.keys(errors).length === 0 ? req : {}, errors: errors };
  }

  // {"責務":"学習の進捗の列から、上限（件数・容量）のために消したチェックポイントの件数を一行の文にする（Z135）。件数が 0 なら空文字を返し、何も出さない","処理":["events のうち name が checkpoint_cap の行の data.delete の個数を足す","0 件なら空文字を返す","1 件以上なら「上限のため古いチェックポイントを N 件消しました。」を返す"],"引数":{"events":"学習の EVENT 行の列（{name, data} の配列）"},"戻り値":"表示用の一行。消していなければ空文字","補足":"checkpoint_cap は削除の前に記録される候補の数で数える。消せなかった候補（OSError）は含まれない場合がある","副作用":"なし"}
  function capRemovedLine(events) {
    // 記録された削除候補の数を足す（checkpoint_cap は消す前に出るため、消せなかった分は数えない）
    var n = 0;
    (events || []).forEach(function (ev) {
      if (ev && ev.name === "checkpoint_cap" && ev.data && Array.isArray(ev.data.delete)) { n += ev.data.delete.length; }
    });
    return n > 0 ? "上限のため古いチェックポイントを " + n + " 件消しました。" : "";
  }

  // {"責務":"チェックポイントの件数・合計容量・上限を一行の文にする（Z116）。消す候補は数だけを書き、まだ消さないことを明記する","引数":{"r":"checkpoint_status の result（count・total_bytes・max_count・max_bytes・delete）"},"戻り値":"表示用の文字列"}
  function ckptStatusText(r) {
    var mb = Math.round((r.total_bytes / 1048576) * 10) / 10;
    var capCount = r.max_count > 0 ? String(r.max_count) + " 件" : "なし";
    var capBytes = r.max_bytes > 0 ? String(r.max_bytes) + " バイト" : "なし";
    var text = "チェックポイント: " + r.count + " 件・合計 " + mb + " MB。上限: 件数 " + capCount + " / 容量 " + capBytes + "。";
    var over = (r.delete || []).length;
    return text + (over > 0 ? "上限を超えています。古い " + over + " 件は消す候補です（まだ消していません）。" : "上限の内です。");
  }

  // {"責務":"保存先のチェックポイントの欄を checkpoint_status で更新する（Z116）。古い応答で新しい表示を上書きしない","処理":["入力を validateCkptStatus で確かめ、誤りは欄に出して送らない","callOp で checkpoint_status を呼ぶ","応答が最新の要求のものだけ表示する","失敗は理由を欄に出す（学習は止めない）"],"副作用":"POST /ops/checkpoint_status を呼び、ckpt-status の表示を書き換える"}
  var ckptSeq = 0;
  function refreshCkptStatus() {
    var statusEl = document.getElementById("ckpt-status");
    if (!statusEl) { return Promise.resolve(); }
    var chk = validateCkptStatus({
      out_dir: document.getElementById("t-out").value,
      max_count: document.getElementById("t-ckpt-count").value,
      max_bytes: document.getElementById("t-ckpt-bytes").value
    });
    if (!chk.ok) {
      var first = Object.keys(chk.errors).map(function (k) { return chk.errors[k]; }).join(" / ");
      statusEl.textContent = chk.errors.out_dir ? "チェックポイント: 保存先を入れてから押してください。" : first;
      statusEl.className = chk.errors.out_dir ? "status" : "status error";
      return Promise.resolve();
    }
    var seq = ++ckptSeq;
    statusEl.textContent = "チェックポイントを調べています…";
    statusEl.className = "status";
    return callOp("checkpoint_status", chk.req).then(function (res) {
      if (seq !== ckptSeq) { return; } // 古い応答は捨てる
      var r = (res && res.result) || {};
      statusEl.textContent = ckptStatusText(r);
      statusEl.className = "status";
      showResumeStatus(r); // 再開の状態（Z217）も同じ応答から出す
    }).catch(function (e) {
      if (seq !== ckptSeq) { return; }
      statusEl.textContent = "チェックポイントを取れません: " + String(e.message || e);
      statusEl.className = "status error";
      var box = document.getElementById("resume-status-box");
      if (box) { box.textContent = ""; } // 古い再開の状態を残さない
    });
  }

  // {"責務":"チェックポイントの応答から再開の状態の一行（Z217）を作り、resume-status-box に出す","処理":["OllResumeStatusText.resumeStatusText に応答の値（has_checkpoint・step）を渡して一行にする","部品が無い時や形が違う時は理由の文を出す"],"引数":{"r":"checkpoint_status の result（has_checkpoint・step を含む）"},"戻り値":"なし","副作用":"resume-status-box の文字を書き換える。通信はしない","エラー":"形が違う時は「再開の状態を読めません」の文を出し、例外は投げない"}
  function showResumeStatus(r) {
    var box = document.getElementById("resume-status-box");
    if (!box) { return; }
    var helper = window.OllResumeStatusText;
    if (!helper || typeof helper.resumeStatusText !== "function") {
      box.textContent = "再開の状態の表示を読み込めません。";
      return;
    }
    try {
      box.textContent = helper.resumeStatusText(r);
    } catch (e) {
      box.textContent = "再開の状態を読めません: " + String(e.message || e);
    }
  }

  // {"責務":"保存先の層の大きさを layer_sizes_op で調べ、層の一覧の文を layer-list-box に出す（Z216）。保存先が空なら通信しない","処理":["t-out の値を前後の空白を除いて読む","空なら「出力先を入力してください」を出し、通信しない","callOp で layer_sizes_op を呼ぶ（model_dir に保存先）","応答の layers を OllLayerListText.layerListText で文にして出す"],"引数":{},"戻り値":"Promise（表示の終わりで解決する）","副作用":"POST /ops/layer_sizes_op を呼び、layer-list-box の文字を書き換える。ファイルには触れない（読むだけの op）","エラー":"通信の失敗や応答の形の違いは箱に理由を出し、例外は投げない"}
  function showLayerList() {
    var outEl = document.getElementById("layer-list-box");
    if (!outEl) { return Promise.resolve(); }
    var dir = document.getElementById("t-out").value.trim();
    if (dir === "") {
      outEl.textContent = "出力先を入力してください";
      return Promise.resolve();
    }
    var helper = window.OllLayerListText;
    if (!helper || typeof helper.layerListText !== "function") {
      outEl.textContent = "層の一覧の表示を読み込めません。";
      return Promise.resolve();
    }
    outEl.textContent = "層の大きさを調べています…";
    return callOp("layer_sizes_op", { model_dir: dir }).then(function (res) {
      var r = (res && res.result) || {};
      outEl.textContent = helper.layerListText(r.layers || []);
    }).catch(function (e) {
      outEl.textContent = "層の大きさを取れません: " + String(e.message || e);
    });
  }

  // {"責務":"保持の結果を見る（N314）。現在の保存先と上限で checkpoint_retention_op を呼び、残す数・上限・削除の予定を日本語の平文にして retention-summary-result に出す","処理":["validateCkptStatus で保存先と上限を確かめ、誤りは欄に出して送らない","保存先と件数・容量の上限が両方 1 以上か確かめる（checkpoint_retention_op は上限 0 を受けない）","callOp で checkpoint_retention_op を呼ぶ（読むだけ。残す・消す の計画を求める op）","結果の {keep, delete, max_count, max_bytes} を window.retentionText.retentionSummaryText で文にする","文が空なら「表示する結果がありません」と出す。通信の失敗は理由を出す"],"引数":{},"戻り値":"なし","副作用":"POST /ops/checkpoint_retention_op を呼び、retention-summary-result の文字を書き換える。ファイルには触れない","エラー":"誤りや通信の失敗は欄に理由を出し、例外は投げない"}
  function showRetentionSummary() {
    var outEl = document.getElementById("retention-summary-result");
    if (!outEl) { return Promise.resolve(); }
    var helper = window.retentionText;
    if (!helper || typeof helper.retentionSummaryText !== "function") {
      outEl.textContent = "保持の結果の表示を読み込めません。";
      return Promise.resolve();
    }
    var chk = validateCkptStatus({
      out_dir: document.getElementById("t-out").value,
      max_count: document.getElementById("t-ckpt-count").value,
      max_bytes: document.getElementById("t-ckpt-bytes").value
    });
    if (!chk.ok) {
      outEl.textContent = chk.errors.out_dir ? "保存先を入れてから押してください。" : Object.keys(chk.errors).map(function (k) { return chk.errors[k]; }).join(" / ");
      return Promise.resolve();
    }
    outEl.textContent = "保持の結果を調べています…";
    if (!chk.req.max_count || !chk.req.max_bytes) {
      outEl.textContent = "件数の上限と容量の上限を、どちらも 1 以上で入れてから押してください。";
      return Promise.resolve();
    }
    return callOp("checkpoint_retention_op", chk.req).then(function (res) {
      var text = helper.retentionSummaryText((res && res.result) || {});
      outEl.textContent = text !== "" ? text : "表示する結果がありません。";
    }).catch(function (e) {
      outEl.textContent = "保持の結果を取れません: " + String(e.message || e);
    });
  }

  // {"責務":"置き場の一覧を取って表示する。続けて各成果物の評価の要約を読む（U1408）","引数":{"keep":"状態の文を残すなら true（削除の直後）"},"副作用":"POST /ops/artifact_list を呼び、表示を更新する。評価の要約は benchmark_history_read を件数ぶん呼ぶ（読むだけ）"}
  function listFiles(keep) {
    var statusEl = document.getElementById("files-status");
    var chk = validateFilesList({ root: document.getElementById("f-root").value });
    if (!keep || !chk.ok) { showErrors({ root: "f-root" }, chk.errors, statusEl); } // 削除の直後は、削除の結果の文を消さない
    if (!chk.ok) { renderFiles([]); clearResumeCount(); return Promise.resolve(); }
    if (!keep) { statusEl.textContent = "調べています…"; }
    return callOp("artifact_list", chk.req).then(function (res) {
      var r = (res && res.result) || {};
      listedRoot = typeof r.root === "string" ? r.root : chk.req.root;
      var spans = renderFiles(r.entries);
      if (!keep) { statusEl.textContent = (r.entries || []).length ? (r.entries.length + " 件のフォルダがあります" + (r.truncated ? "（一部だけ表示）" : "")) : "フォルダはありません"; }
      statusEl.className = "status";
      return loadEvalSummaries(listedRoot, r.entries, spans);
    }).catch(function (e) { renderFiles([]); clearResumeCount(); statusEl.textContent = "一覧を取れません: " + String(e.message || e); statusEl.className = "status error"; });
  }

  // {"責務":"確認のダイアログで了承された時だけ、置き場の直下のフォルダを一つ削除する","処理":["window.confirm で名前を示して確認する（取り消しなら何も送らない）","validateFilesDelete が通った時だけ artifact_delete を呼ぶ","成功したら一覧を読み直す"],"引数":{"name":"削除するフォルダの名前"},"副作用":"通信・表示。成果物の一覧（localStorage）に同じ保存先があっても、そちらは変えない"}
  function deleteFile(name) {
    var statusEl = document.getElementById("files-status");
    var root = document.getElementById("f-root").value;
    var ok = window.confirm("「" + name + "」を削除します。元に戻せません。よろしいですか？");
    var chk = validateFilesDelete({ root: root, name: name, confirmed: ok === true });
    if (!chk.ok) { statusEl.textContent = chk.errors.confirm || Object.keys(chk.errors).map(function (k) { return chk.errors[k]; }).join(" / "); statusEl.className = "status"; return; }
    statusEl.textContent = "削除しています…"; statusEl.className = "status";
    callOp("artifact_delete", chk.req).then(function (res) {
      var r = (res && res.result) || {};
      statusEl.textContent = "「" + (r.deleted || name) + "」を削除しました（" + formatBytes(r.freed_bytes) + "）";
      return listFiles(true);
    }).catch(function (e) { statusEl.textContent = "削除できませんでした: " + String(e.message || e); statusEl.className = "status error"; });
  }

  // {"責務":"途中経過（成果物フォルダの中の checkpoint.pt）だけを削除する要求を作る。フォルダ名の検査は validateFilesDelete に任せる（W35）","処理":["validateFilesDelete で置き場と名前を検査する（確認が無ければ要求を作らない）","通った時だけ path に checkpoint.pt を足す（サーバーの artifact_delete_file が成果物フォルダの中かを再検査する）"],"引数":{"v":"{root, name, confirmed}"},"戻り値":"{ok, req, errors}。req は {root, name, path, confirm}"}
  function validateCheckpointDelete(v) {
    var chk = validateFilesDelete(v);
    if (!chk.ok) { return chk; }
    return { ok: true, req: Object.assign({}, chk.req, { path: "checkpoint.pt" }), errors: {} };
  }

  // {"責務":"確認で了承された時だけ、成果物フォルダの途中経過（checkpoint.pt）を一つ削除し、一覧を読み直す（W35）","処理":["window.confirm で名前と「途中経過だけ」を示して確認する（取り消しなら何も送らない）","validateCheckpointDelete が通った時だけ artifact_delete_file を呼ぶ","成功したら一覧を読み直す（途中経過が無くなれば再開のボタンも消える）"],"引数":{"name":"途中経過を持つ成果物フォルダの名前"},"副作用":"通信・表示。フォルダ自体や他のファイルは消さない"}
  function deleteCheckpoint(name) {
    var statusEl = document.getElementById("files-status");
    var root = document.getElementById("f-root").value;
    var ok = window.confirm("「" + name + "」の途中経過（checkpoint.pt）だけを削除します。元に戻せません。よろしいですか？");
    var chk = validateCheckpointDelete({ root: root, name: name, confirmed: ok === true });
    if (!chk.ok) { statusEl.textContent = chk.errors.confirm || Object.keys(chk.errors).map(function (k) { return chk.errors[k]; }).join(" / "); statusEl.className = "status"; return; }
    statusEl.textContent = "途中経過を削除しています…"; statusEl.className = "status";
    callOp("artifact_delete_file", chk.req).then(function (res) {
      var r = (res && res.result) || {};
      statusEl.textContent = "「" + name + "」の途中経過を削除しました（" + formatBytes(r.freed_bytes) + "）";
      return listFiles(true);
    }).catch(function (e) { statusEl.textContent = "途中経過を削除できませんでした: " + String(e.message || e); statusEl.className = "status error"; });
  }

  document.getElementById("files-form").addEventListener("submit", function (ev) { ev.preventDefault(); });
  document.getElementById("files-list").addEventListener("click", function (ev) { ev.preventDefault(); listFiles(false); });
  document.getElementById("resume-state-check").addEventListener("click", function (ev) { ev.preventDefault(); checkResumeState(); });
  document.getElementById("resume-state-go").addEventListener("click", function (ev) { ev.preventDefault(); if (resumeStateFolder) { resumeFromList(resumeStateFolder); } });
  document.getElementById("resume-folder").addEventListener("input", function () { resumeStateFolder = ""; document.getElementById("resume-state-go").disabled = true; });

  // ---- 成果物の持ち運び（O6: 書き出しと取り込み） ----
  // {"責務":"持ち運びの状態の文を出す（textContent で入れる。エラーの時は error の色にする）","引数":{"msg":"表示する文","isError":"エラーなら真"},"副作用":"bundle-status の文とクラスを書き換える"}
  function showBundleState(msg, isError) {
    var el = document.getElementById("bundle-status");
    el.textContent = msg;
    el.className = isError ? "status error" : "status";
  }

  // {"責務":"成果物を置き場から書き出し先へ写す（bundle_export を呼ぶ）。上書きはしない（既存の op が拒否する）","処理":["置き場（f-root）・成果物の名前・書き出し先を検査する","検査が通れば bundle_export を呼び、成功・失敗を状態の文に出す"],"副作用":"通信・状態の表示。書き出し先にフォルダを作る（大きい成果物は時間がかかりうる）"}
  function exportBundle() {
    var chk = OllLearnOps.buildBundleExportRequest(document.getElementById("f-root").value, document.getElementById("bundle-export-name").value, document.getElementById("bundle-export-dest").value);
    if (!chk.ok) { showBundleState(chk.error, true); return; }
    showBundleState("書き出しています…（大きいフォルダは時間がかかります）", false);
    callOp(OllLearnOps.BUNDLE_EXPORT_OP, chk.req).then(function () {
      showBundleState("「" + chk.req.name + "」を書き出しました（書き出し先: " + chk.req.dest + "）", false);
    }).catch(function (e) { showBundleState("書き出しできません: " + String(e.message || e), true); });
  }

  // {"責務":"持ち運びのフォルダを置き場へ取り込む（bundle_import を呼ぶ）。既にあれば既存の op が拒否するため、上書きはしない","処理":["置き場（f-root）・持ち運びのフォルダ・取り込み後の名前を検査する","検査が通れば bundle_import を呼び、成功・失敗を状態の文に出す"],"副作用":"通信・状態の表示。置き場に新しいフォルダを作る"}
  function importBundle() {
    var root = document.getElementById("f-root").value;
    var chk = OllLearnOps.buildBundleImportRequest(root, document.getElementById("bundle-import-name").value, document.getElementById("bundle-import-bundle").value);
    if (!chk.ok) { showBundleState(chk.error, true); return; }
    showBundleState("取り込んでいます…（大きいフォルダは時間がかかります）", false);
    callOp(OllLearnOps.BUNDLE_IMPORT_OP, chk.req).then(function () {
      showBundleState("「" + chk.req.name + "」を取り込みました（取り込み先: " + chk.req.root + "/" + chk.req.name + "）", false);
    }).catch(function (e) { showBundleState("取り込みできません: " + String(e.message || e), true); });
  }

  document.getElementById("bundle-export").addEventListener("click", exportBundle);
  document.getElementById("bundle-import").addEventListener("click", importBundle);

  // ---- 入力データの検査（W39: dataset_check op の結果を要約して出す） ----
  // {"責務":"データ検査の状態の文を出し、結果の行の一覧を空にする（エラーの時は error の色にする）","引数":{"text":"画面に出す文","isError":"失敗なら真"},"副作用":"dcheck-status の文と印、dcheck-result の行を書き換える"}
  function showDatasetCheckState(text, isError) {
    var el = document.getElementById("dcheck-status");
    el.textContent = text;
    el.className = isError ? "status error" : "status";
  }

  // {"責務":"検査の結果の行（summarizeDatasetCheck の文字列）を一覧に出す。文は textContent で入れる","引数":{"lines":"文字列の配列"},"副作用":"dcheck-result の子要素を作り直す"}
  function showDatasetCheckLines(lines) {
    var list = document.getElementById("dcheck-result");
    list.textContent = "";
    lines.forEach(function (line) {
      var li = document.createElement("li");
      li.textContent = line;
      list.appendChild(li);
    });
  }

  // {"責務":"入力データの検査を dataset_check に依頼し、要約を画面に出す。検査はファイルを読むだけで、学習はしない","処理":["種類とパスを OllDatasetCheckView.buildDatasetCheckRequest で確かめ、誤りは状態に出して送らない","検査が通れば dataset_check を呼び、結果を summarizeDatasetCheck で行にして出す","失敗（ValueError の理由など）は状態にエラーとして出す"],"副作用":"通信・表示"}
  function runDatasetCheck() {
    var view = window.OllDatasetCheckView;
    var chk = view.buildDatasetCheckRequest(document.getElementById("dc-kind").value, document.getElementById("dc-path").value);
    if (!chk.ok) { showDatasetCheckState(chk.error, true); showDatasetCheckLines([]); return; }
    showDatasetCheckState("検査しています…", false);
    showDatasetCheckLines([]);
    callOp(view.OP_NAME, chk.req).then(function (res) {
      showDatasetCheckLines(view.summarizeDatasetCheck(res));
      showDatasetCheckState("検査が終わりました（学習はしていません）", false);
      runPreflight(document.getElementById("dc-path").value.trim());
    }).catch(function (e) { showDatasetCheckState("検査できません: " + String(e.message || e), true); });
  }

  // {"責務":"ラベル付きテキストの事前検査（preflight op）を呼び、報告を日本語の行にして検査の結果の一覧の末尾に足す。ラベル付き以外の種類では呼ばない","処理":["データの種類が labelled でなければ何もしない","callOp(\"preflight\", {dataset: path}) を呼ぶ（dataset 以外の req は送らない）","報告（res.result、無ければ res）を preflightView.preflightText で行にし、dcheck-result の末尾に足す","失敗は行の末尾に失敗の文を足す。preflightView が読まれていない時は何もしない"],"引数":{"path":"検査するデータのパス（dc-path の値）"},"副作用":"通信・dcheck-result への追記"}
  function runPreflight(path) {
    if (document.getElementById("dc-kind").value !== "labelled" || !path || !window.preflightView) { return; }
    var list = document.getElementById("dcheck-result");
    callOp("preflight", { dataset: path }).then(function (res) {
      var report = res && res.result ? res.result : res;
      window.preflightView.preflightText(report).forEach(function (line) {
        var li = document.createElement("li");
        li.textContent = "事前検査: " + line;
        list.appendChild(li);
      });
    }).catch(function (e) {
      var li = document.createElement("li");
      li.textContent = "事前検査できません: " + String(e.message || e);
      list.appendChild(li);
    });
  }

  document.getElementById("dcheck-form").addEventListener("submit", function (ev) { ev.preventDefault(); runDatasetCheck(); });

  // {"責務":"GGUF の書き出しの状態の文を出す。失敗の時は欄の印（エラー）を付ける","引数":{"text":"画面に出す文","isError":"失敗なら true"},"副作用":"gguf-status の文と印を書き換える"}
  function showGgufState(text, isError) {
    var el = document.getElementById("gguf-status");
    el.textContent = text;
    el.classList.toggle("error", !!isError);
  }

  // {"責務":"成果物を GGUF に書き出す（runtime_export を呼ぶ）。成果物のフォルダが空なら呼ばずに案内を出す。失敗の理由は ggufFailureText で日本語の案内にする","処理":["成果物のフォルダ・書き出し先・形式を OllGgufExportRequest で検査する","検査が通れば runtime_export を呼ぶ","成功なら保存先（gguf のパス）を出す","失敗なら理由を OllGgufFailureText.ggufFailureText に通して出す"],"副作用":"通信・状態の表示。out_dir にファイルを書く"}
  function exportGguf() {
    var chk = OllGgufExportRequest.buildGgufExportRequest(
      document.getElementById("gguf-model-dir").value,
      document.getElementById("gguf-out-dir").value,
      document.getElementById("gguf-target").value
    );
    if (!chk.ok) { showGgufState(chk.error, true); return; }
    showGgufState("GGUF に書き出しています…（大きい成果物は時間がかかります）", false);
    callOp(chk.op, chk.req).then(function (doc) {
      var res = (doc && doc.result) || doc || {};
      var saved = res.gguf || res.modelfile || chk.req.out_dir;
      showGgufState("書き出しました（保存先: " + saved + "）", false);
    }).catch(function (e) {
      showGgufState(OllGgufFailureText.ggufFailureText(String((e && e.message) || "")), true);
    });
  }

  document.getElementById("gguf-export").addEventListener("click", exportGguf);

  // ---- train-all の実行（W25） ----
  // {"責務":"train-all の状態の文と結果の行を画面に出す（textContent で入れ、HTML として解釈させない）","引数":{"msg":"状態の文","isError":"エラーなら真","lines":"結果の文の配列（省略可）"},"副作用":"trainall-status と trainall-result を書き換える"}
  function showTrainAllState(msg, isError, lines) {
    var el = document.getElementById("trainall-status");
    el.textContent = msg;
    el.classList.toggle("error", !!isError);
    var list = document.getElementById("trainall-result");
    while (list.firstChild) { list.removeChild(list.firstChild); }
    (Array.isArray(lines) ? lines : []).forEach(function (line) {
      var li = document.createElement("li");
      li.textContent = line;
      list.appendChild(li);
    });
  }

  // {"責務":"学習・パッケージ化・配信を一度に実行する（train_all を呼ぶ）。入力が足りなければ呼ばずに案内を出す。学習の種類は学習画面の t-kind が空でなければその値を、空なら一括実行の欄（trainall-arch）の値を arch に使う。時間帯の欄は空なら要求に入れず、入れた時だけ window として送る。結果は成否と成果物の場所を画面に出す","処理":["学習の種類（t-kind）が空でなければ arch に使い、空なら一括実行の欄（trainall-arch）の値を使う","入力の欄の値（時間帯を含む）を OllTrainAllRequest.buildTrainAllRequest で検査する","通れば callOp(train_all) を呼ぶ（学習の時間がかかる旨を状態の文に出す）","成功・失敗の文と成果物の場所を summarizeTrainAll で作って出す","通信の失敗は文言を状態の文に出す"],"副作用":"通信（POST /ops/train_all）・画面の表示・成果物の書き出し（サーバー側）"}
  function runTrainAll() {
    // 学習の種類（t-kind）が選ばれていればその値を優先し、空なら一括実行の欄の値を使う
    var kindValue = document.getElementById("t-kind").value;
    var arch = kindValue ? kindValue : document.getElementById("trainall-arch").value;
    var chk = OllTrainAllRequest.buildTrainAllRequest({
      dataset: document.getElementById("trainall-dataset").value,
      outDir: document.getElementById("trainall-out-dir").value,
      packageDir: document.getElementById("trainall-package-dir").value,
      arch: arch,
      window: document.getElementById("trainall-window").value,
      exportTarget: document.getElementById("trainall-export-target").value,
      exportDir: document.getElementById("trainall-export-dir").value
    });
    if (!chk.ok) { showTrainAllState(chk.error, true, []); return; }
    if (window.LearnGraph && window.LearnGraph.draft().nodes.length > 0) { chk.req.graph = window.graphEditor.toDsl(window.LearnGraph.draft()); } // 一括実行でもグラフエディタの節が一つ以上あれば、DSL を graph の鍵で足す（N204）
    showTrainAllState("train-all を実行しています…（学習の時間がかかります）", false, []);
    callOp(chk.op, chk.req).then(function (doc) {
      var res = (doc && doc.result) || doc || {};
      var sum = OllTrainAllRequest.summarizeTrainAll(res);
      showTrainAllState(sum.ok ? "完了しました。" : "失敗しました。", !sum.ok, sum.lines);
    }).catch(function (e) {
      showTrainAllState("train-all を実行できませんでした: " + String((e && e.message) || "通信の失敗"), true, []);
    });
  }

  document.getElementById("trainall-run").addEventListener("click", runTrainAll);

  // ---- 監査記録の閲覧（U1404） ----
  // {"責務":"監査記録の状態の文を出す（textContent で入れる。エラーの時は error の色にする）","引数":{"msg":"表示する文","isError":"エラーなら真"},"副作用":"audit-status の文とクラスを書き換える"}
  function showAuditState(msg, isError) {
    var el = document.getElementById("audit-status");
    el.textContent = msg;
    el.className = isError ? "status error" : "status";
  }

  // {"責務":"監査記録の一覧を表の行にする。利用者の入力や記録の値は textContent で入れ、HTML として解釈させない","処理":["既存の行を消す","記録ごとに 時刻・利用者・操作・結果 の 4 セルを作る"],"引数":{"records":"記録の辞書の配列"},"副作用":"audit-rows の子要素を書き換える"}
  function renderAuditRows(records) {
    var body = document.getElementById("audit-rows");
    while (body.firstChild) { body.removeChild(body.firstChild); }
    (Array.isArray(records) ? records : []).forEach(function (rec) {
      var tr = document.createElement("tr");
      ["time", "user", "op", "result"].forEach(function (key) {
        var td = document.createElement("td");
        td.textContent = rec && rec[key] !== undefined && rec[key] !== null ? String(rec[key]) : "";
        tr.appendChild(td);
      });
      body.appendChild(tr);
    });
  }

  // {"責務":"欄の条件で監査記録を閲覧する（audit_view を呼ぶ）。絞り込みの要求は作って送るだけで、記録は変えない","処理":["欄の値から buildAuditRequest で要求を作る","callOp(audit_view) の結果を表に出し、件数を状態の文に出す","理由の文があればそれを状態の文に出す。失敗は状態の文に出す"],"副作用":"通信・表示"}
  function viewAudit() {
    var chk = OllLearnOps.buildAuditRequest({
      since: document.getElementById("audit-since").value,
      until: document.getElementById("audit-until").value,
      user: document.getElementById("audit-user").value,
      op: document.getElementById("audit-op").value
    });
    showAuditState("読んでいます…", false);
    callOp(chk.op, chk.req).then(function (res) {
      var result = (res && res.result) || {};
      var records = Array.isArray(result.records) ? result.records : [];
      renderAuditRows(records);
      if (result.reason) { showAuditState(result.reason, false); return; }
      showAuditState(records.length === 0 ? "条件に合う記録はありません" : records.length + " 件を表示しました", false);
    }).catch(function (e) {
      renderAuditRows([]);
      showAuditState("閲覧できません: " + String(e.message || e), true);
    });
  }

  document.getElementById("audit-view").addEventListener("click", viewAudit);

  // ---- 環境の導入（U561） ----
  // {"責務":"導入の要求を作る。計画（plan）は確認なしで作れるが、実行（run）は確認（confirmed）が真の時だけ confirm: true を付けて作る","引数":{"v":"{mode, force, confirmed}"},"戻り値":"{ok, req, errors}。run で確認が無ければ要求を作らない"}
  function validateEnvSetup(v) {
    if (v.mode !== "plan" && v.mode !== "run") { return { ok: false, req: {}, errors: { mode: "mode は plan か run です" } }; }
    var req = { mode: v.mode };
    if (v.force === true) { req.force = true; }
    if (v.mode === "run") {
      if (v.confirmed !== true) { return { ok: false, req: {}, errors: { confirm: "確認の欄にチェックを入れてください。確認なしでは実行しません" } }; }
      req.confirm = true;
    }
    return { ok: true, req: req, errors: {} };
  }

  // {"責務":"導入の出力を追記する（textContent で入れる）","引数":{"line":"一行の文字列"},"副作用":"出力欄を更新する"}
  function appendEnvLine(line) {
    var out = document.getElementById("envsetup-out");
    out.textContent += line + "\n";
  }

  // {"責務":"計画の表示、または確認つきの実行を行う。実行は進捗を一行ずつ出す","引数":{"mode":"plan か run"},"副作用":"POST /ops/env_setup を呼び、表示を更新する"}
  function envSetup(mode) {
    var statusEl = document.getElementById("envsetup-status");
    var chk = validateEnvSetup({ mode: mode, force: document.getElementById("envsetup-force").checked, confirmed: document.getElementById("envsetup-confirm").checked });
    if (!chk.ok) { statusEl.textContent = chk.errors.confirm || chk.errors.mode; statusEl.className = "status error"; return Promise.resolve(); }
    document.getElementById("envsetup-out").textContent = "";
    statusEl.className = "status";
    statusEl.textContent = mode === "plan" ? "計画を調べています…" : "導入を実行しています…";
    var onEvent = mode === "run" ? function (ev) { if (ev && ev.data && typeof ev.data.line === "string") { appendEnvLine(ev.data.line); } } : undefined;
    return callOp("env_setup", chk.req, onEvent).then(function (res) {
      var r = (res && res.result) || {};
      if (mode === "plan") { (r.lines || []).forEach(appendEnvLine); statusEl.textContent = "計画を表示しました（何も入れていません）"; }
      else { statusEl.textContent = r.ok ? "導入が終わりました" : "導入が終了コード " + r.exit_code + " で終わりました。出力を確かめてください"; statusEl.className = r.ok ? "status" : "status error"; }
    }).catch(function (e) { statusEl.textContent = "失敗しました: " + String(e.message || e); statusEl.className = "status error"; });
  }

  document.getElementById("envsetup-plan").addEventListener("click", function () { envSetup("plan"); });
  document.getElementById("envsetup-run").addEventListener("click", function () { envSetup("run"); });

  document.getElementById("trial-form").addEventListener("submit", runTrial);
  document.getElementById("env-refresh").addEventListener("click", checkEnv);
  document.getElementById("idle-start").addEventListener("click", function () { toggleIdle("idle_start"); });
  document.getElementById("spill-check").addEventListener("click", checkSpillOffer);
  document.getElementById("spill-yes").addEventListener("click", function () { chooseSpill("はい"); });
  document.getElementById("spill-no").addEventListener("click", function () { chooseSpill("いいえ"); });
  document.getElementById("spill-later").addEventListener("click", function () { chooseSpill("あとで"); });
  document.getElementById("idle-stop").addEventListener("click", function () { toggleIdle("idle_stop"); });
  setInterval(pollIdle, 5000);
  checkEnv();
  showPrivacyNotice();

  // ---- 補助機能（U2805） ----
  // {"責務":"話者ごとの区間の表（話者・開始・終了・本文）を結果の欄の代わりに出す。表は textContent で組み、HTML の文字列連結は使わない","引数":{"rows":"行（4 個の文字列の配列）の列"},"処理":["結果の JSON 欄を隠す","表の欄を空にして、見出しの行を作る","行ごとに td を作って文字を入れる"],"戻り値":"なし","副作用":{"画面":"util-table の中身を作り直し、util-out を隠す"}}
  function showUtilityTable(rows) {
    var outEl = document.getElementById("util-out");
    var box = document.getElementById("util-table");
    outEl.hidden = true;
    box.textContent = "";
    var table = document.createElement("table");
    var thead = document.createElement("thead");
    var headRow = document.createElement("tr");
    ["話者", "開始", "終了", "本文"].forEach(function (h) {
      var th = document.createElement("th");
      th.scope = "col";
      th.textContent = h;
      headRow.appendChild(th);
    });
    thead.appendChild(headRow);
    table.appendChild(thead);
    var tbody = document.createElement("tbody");
    rows.forEach(function (cells) {
      var tr = document.createElement("tr");
      cells.forEach(function (c) {
        var td = document.createElement("td");
        td.textContent = c;
        tr.appendChild(td);
      });
      tbody.appendChild(tr);
    });
    table.appendChild(tbody);
    box.appendChild(table);
  }

  // {"責務":"話者ごとの区間の表を消し、結果の JSON 欄を見える状態に戻す","引数":{},"戻り値":"なし","副作用":{"画面":"util-table を空にし、util-out を表示に戻す"}}
  function clearUtilityTable() {
    document.getElementById("util-table").textContent = "";
    document.getElementById("util-lr-table").textContent = "";
    document.getElementById("util-check-table").textContent = "";
    document.getElementById("util-pair-table").textContent = "";
    document.getElementById("util-rule-table").textContent = "";
    document.getElementById("error-pairs").textContent = ""; // 前の検証の報告の誤り組の一覧を消す（Z212）
    document.getElementById("error-example-box").textContent = "";
    document.getElementById("error-example-box").hidden = true;
    document.getElementById("util-out").hidden = false;
  }

  // {"責務":"補助機能の選択欄に 12 個の op を並べ、選んだ op の入力欄を作り直す（入力の定義は utility_panel.js の UTILITY_FIELDS）","処理":["選択欄の値の op の入力欄の定義を求める","入力欄（文字・数・テキストエリア・選択）を作って並べる","結果と状態の文を空にする"],"副作用":{"画面":"補助機能の入力欄・結果の欄を作り直す"}}
  function renderUtilityFields() {
    var UP = window.OllUtilityPanel;
    var op = document.getElementById("util-op").value;
    var box = document.getElementById("util-fields");
    box.textContent = "";
    (UP.UTILITY_FIELDS[op] || []).forEach(function (f) {
      var id = "util-f-" + f.key;
      var label = document.createElement("label");
      label.setAttribute("for", id);
      label.textContent = f.label;
      var input;
      if (f.kind === "textarea" || f.kind === "json") {
        input = document.createElement("textarea");
        input.rows = f.kind === "json" ? 3 : 5;
      } else if (f.kind === "select") {
        input = document.createElement("select");
        f.options.forEach(function (pair) {
          var opt = document.createElement("option");
          opt.value = pair[0];
          opt.textContent = pair[1];
          input.appendChild(opt);
        });
      } else {
        input = document.createElement("input");
        input.type = "text";
        input.autocomplete = "off";
        if (f.kind === "number") { input.inputMode = "decimal"; }
        if (f.kind === "integer") { input.inputMode = "numeric"; }
      }
      input.id = id;
      if (f.placeholder && f.kind !== "select") { input.placeholder = f.placeholder; }
      box.appendChild(label);
      box.appendChild(input);
    });
    document.getElementById("util-out").textContent = "";
    clearUtilityTable();
    document.getElementById("util-status").textContent = "";
    document.getElementById("util-status").className = "status";
  }

  // {"責務":"入力欄の値を検査し、通れば既存の callOp で補助機能の op を呼んで結果を表示する。誤りは状態の文と欄の印で示し、送らない","処理":["欄の値を集める（欄の印は外す）","validateUtility で検査し、誤りなら欄に印をつけて文言を出して止める","通れば callOp(op, req) で送る","成功なら結果を JSON として表示する。失敗はサーバーの文言（無ければ通信の文言）を出す"],"副作用":{"通信":"POST /ops/<補助機能の名前>","画面":"結果と状態の文を更新する"}}
  function runUtility() {
    var UP = window.OllUtilityPanel;
    var op = document.getElementById("util-op").value;
    var statusEl = document.getElementById("util-status");
    var outEl = document.getElementById("util-out");
    var values = {};
    (UP.UTILITY_FIELDS[op] || []).forEach(function (f) {
      var el = document.getElementById("util-f-" + f.key);
      el.removeAttribute("aria-invalid");
      values[f.key] = el.value;
    });
    var chk = UP.validateUtility(op, values);
    if (!chk.ok) {
      var msgs = Object.keys(chk.errors).map(function (k) {
        var el = document.getElementById("util-f-" + k);
        if (el) { el.setAttribute("aria-invalid", "true"); }
        return chk.errors[k];
      });
      statusEl.textContent = msgs.join("。");
      statusEl.className = "status error";
      return Promise.resolve();
    }
    outEl.textContent = "";
    clearUtilityTable();
    statusEl.className = "status";
    statusEl.textContent = "実行しています…";
    return callOp(op, chk.req).then(function (res) {
      var payload = res && res.result !== undefined ? res.result : res;
      // 発言の区間の結果は表にし、それ以外は従来どおり JSON で表示する
      var rows = op === "utility_speaker_turns" ? UP.speakerTurnRows(payload) : null;
      if (rows !== null) {
        showUtilityTable(rows);
      } else {
        // 結果の要点（op_summary_view）を先頭の行に出し、JSON は従来どおり続けて出す
        outEl.textContent = window.opSummaryView.opSummaryText(op, payload) + "\n\n" + JSON.stringify(payload, null, 2);
      }
      if (op === "utility_lr_pick") { // 学習率の比較は JSON の下に小さな表も出す（U3905）
        UP.renderResultTable(document, document.getElementById("util-lr-table"), UP.lrResultRows(payload));
      }
      if (op === "utility_pair_stats") { // 対訳データの統計は件数・平均の長さ・空の件数を項目と値の表にする（H06）。JSON は従来どおり util-out に残る
        UP.renderResultTable(document, document.getElementById("util-pair-table"), UP.pairStatsRows(payload));
        statusEl.textContent = "対訳データの統計を表示しました";
        return;
      }
      if (op === "utility_rule_table_check") { // 規則表の検査は問題の一覧を表にし、件数を一行で出す（W17）。JSON は従来どおり util-out に残る
        UP.renderResultTable(document, document.getElementById("util-rule-table"), UP.ruleTableRows(payload));
        statusEl.textContent = UP.ruleTableSummary(payload);
        return;
      }
      if (op === "utility_translation_check") { // 翻訳データの検査は正しい行の数と、誤りの行番号・理由の表を出す（U4003）
        UP.renderResultTable(document, document.getElementById("util-check-table"), UP.translationCheckRows(payload));
        statusEl.textContent = UP.translationCheckSummary(payload);
        return;
      }
      if (op === "utility_validation_report_op") { // 検証の報告は学習の結果の欄（Z207）と頻出の誤り組の一覧（Z212）に出す。JSON は従来どおり util-out に残る
        renderValidationReport(payload);
        renderErrorPairs(payload, chk.req.records); // 押された組の照合には、要求に送った records（JSON を読んだもの）を使う
        statusEl.textContent = "検証の報告を表示しました";
        return;
      }
      statusEl.textContent = "結果を表示しました";
    }).catch(function (e) {
      statusEl.textContent = "失敗しました: " + String(e.message || e);
      statusEl.className = "status error";
    });
  }

  // {"責務":"計算の関数の欄を動かす。一覧を読み、探す語で絞り、選んだ関数を引数の JSON で utility_call に送る","処理":["一覧を utility_call_list から読み選択欄に入れる","探す語が変わったら絞り込んで選択欄を作り直す","実行で引数を検査し、通れば utility_call を呼んで結果を出す"],"引数":{},"戻り値":"なし","エラー":"一覧の読込や実行の失敗は欄の文に出す"}
  (function initCallFunctions() {
    var V = window.OllUtilityCallView;
    var all = [];
    var qEl = document.getElementById("ucall-q");
    var listEl = document.getElementById("ucall-list");
    var argsEl = document.getElementById("ucall-args");
    var statusEl = document.getElementById("ucall-status");
    var outEl = document.getElementById("ucall-out");
    function refresh() {
      listEl.textContent = "";
      V.filterEntries(all, qEl.value, 200).forEach(function (e) {
        var opt = document.createElement("option");
        opt.value = String(all.indexOf(e));
        opt.textContent = V.describeEntry(e);
        listEl.appendChild(opt);
      });
    }
    function selected() {
      var i = parseInt(listEl.value, 10);
      return isNaN(i) ? null : all[i];
    }
    callOp("utility_call_list", {}).then(function (res) {
      var payload = res && res.result !== undefined ? res.result : res;
      all = (payload && payload.entries) || [];
      statusEl.textContent = "計算の関数 " + all.length + " 件を読み込みました";
      refresh();
    }).catch(function (e) {
      statusEl.className = "status error";
      statusEl.textContent = "一覧を読めませんでした: " + String(e.message || e);
    });
    qEl.addEventListener("input", refresh);
    document.getElementById("ucall-run").addEventListener("click", function () {
      var e = selected();
      var chk = V.buildCallRequest(e, argsEl.value);
      if (!chk.ok) {
        statusEl.className = "status error";
        statusEl.textContent = Object.keys(chk.errors).map(function (k) { return chk.errors[k]; }).join("。");
        return;
      }
      statusEl.className = "status";
      statusEl.textContent = "実行しています…";
      callOp("utility_call", chk.req).then(function (res) {
        var payload = res && res.result !== undefined ? res.result : res;
        outEl.textContent = JSON.stringify(payload, null, 2);
        statusEl.textContent = payload && payload.error ? payload.error : "結果を表示しました";
      }).catch(function (err) {
        statusEl.className = "status error";
        statusEl.textContent = "失敗しました: " + String(err.message || err);
      });
    });
  })();

  (function initUtilityPanel() {
    var UP = window.OllUtilityPanel;
    var sel = document.getElementById("util-op");
    UP.UTILITY_OPS.forEach(function (name) {
      var opt = document.createElement("option");
      opt.value = name;
      opt.textContent = (UP.UTILITY_TITLES[name] || name) + "（" + name + "）";
      sel.appendChild(opt);
    });
    sel.addEventListener("change", renderUtilityFields);
    document.getElementById("util-run").addEventListener("click", runUtility);
    renderUtilityFields();
  })();

  window.LearnApp = { renderValidationReport: renderValidationReport, errorExamplesForPair: errorExamplesForPair, renderErrorPairs: renderErrorPairs,progressCountLine: progressCountLine, renderResourceWindow: renderResourceWindow, validateCkptStatus: validateCkptStatus,ckptStatusText: ckptStatusText, capRemovedLine: capRemovedLine, refreshCkptStatus: refreshCkptStatus, envSummary: envSummary, idleLabel: idleLabel, validateTrain: validateTrain, validateEval: validateEval, eventLine: eventLine, formatBytes: formatBytes, describeSummary: describeSummary, instructionSummary: instructionSummary, validateTrial: validateTrial, validateFilesList: validateFilesList, validateFilesDelete: validateFilesDelete, validateCheckpointDelete: validateCheckpointDelete, validateEnvSetup: validateEnvSetup, localityWarning: localityWarning, renderLocality: renderLocality, gatePauseText: gatePauseText, isOutsideWindowPause: isOutsideWindowPause };
  renderArtifacts();
})();

// ノードグラフ編集の画面部分（G3）。graph_editor.js の純粋な関数を呼び、節と接続の一覧と DSL の欄を更新する。通信はしない。
(function initGraphEditor() {
  "use strict";
  var GE = window.graphEditor;
  // 画面で編集中の DSL の辞書（節と接続だけを持つ。操作のたびに新しい辞書に置き換える）
  var graphDraft = { format: "text-eater.graph", version: 1, nodes: [], edges: [] };

  // 編集中の DSL の辞書を、他の画面の処理（学習・一括実行）が読むための口。操作のたびに置き換わるので、呼ぶたびに最新を返す
  // {"責務":{"graphDraftNow":"今の編集中の DSL の辞書を返す"},"処理":["graphDraft をそのまま返す"],"引数":{},"戻り値":"DSL の辞書（nodes・edges を持つ）","副作用":"なし（返した辞書を変えても graphDraft は変わらない前提で読む）","エラー":"例外は投げない"}
  function graphDraftNow() {
    return graphDraft;
  }
  window.LearnGraph = { draft: graphDraftNow };

  // {"責務":{"graphRenderList":"エラーがあれば先頭に出し、続けて graphPanelText の要約（節の数・循環・入力の不足・節の一覧）を graph-list に表示する"},
  //  "処理":["graph-list の中身を空にする","errorText があれば error の段落を先頭に加える","graphPanelText の各行を段落にして加える（graph_panel.js が無ければ要約は出さない）"],
  //  "引数":{"graph":"表示する DSL の辞書","errorText":"直前の操作の日本語のエラー。無い時は null"},
  //  "戻り値":"なし",
  //  "副作用":"graph-list の子要素を書き換える",
  //  "エラー":"例外は投げない"}
  function graphRenderList(graph, errorText) {
    var box = document.getElementById("graph-list");
    box.textContent = "";
    if (errorText) {
      var err = document.createElement("p");
      err.className = "status error";
      err.textContent = errorText;
      box.appendChild(err);
    }
    var summary = window.graphPanel ? window.graphPanel.graphPanelText(graph) : [];
    summary.forEach(function (line) {
      var p = document.createElement("p");
      p.textContent = line;
      box.appendChild(p);
    });
  }

  // {"責務":{"graphAddNode":"選んだ種類の節を graphDraft に加え、一覧を更新する"},
  //  "処理":["select の値を種類として GE.addNode を呼ぶ","成功なら graphDraft を新しい辞書に置き換えて一覧を出す","失敗なら例外の文言を一覧の先頭に出す"],
  //  "引数":{},
  //  "戻り値":"なし",
  //  "副作用":"graphDraft を置き換え、graph-list を書き換える",
  //  "エラー":"GE.addNode の Error は外へ出さず、graph-list にその文言を出す"}
  function graphAddNode() {
    var kind = document.getElementById("graph-kind").value;
    try {
      graphDraft = GE.addNode(graphDraft, kind);
      graphRenderList(graphDraft, null);
    } catch (e) {
      graphRenderList(graphDraft, String(e.message || e));
    }
  }

  // {"責務":{"graphConnectNodes":"from と to の欄の id をつなぎ、接続を graphDraft に加えて一覧を更新する"},
  //  "処理":["from と to の欄の値の前後の空白を除く","GE.connect で接続を作る","成功なら graphDraft を置き換えて一覧を出す","失敗ならエラーの文言を一覧の先頭に出す"],
  //  "引数":{},
  //  "戻り値":"なし",
  //  "副作用":"graphDraft を置き換え、graph-list を書き換える",
  //  "エラー":"未知の id・循環は GE.connect の Error の文言を graph-list に出す（外へは投げない）"}
  function graphConnectNodes() {
    var fromId = document.getElementById("graph-from").value.trim();
    var toId = document.getElementById("graph-to").value.trim();
    try {
      graphDraft = GE.connect(graphDraft, fromId, toId);
      graphRenderList(graphDraft, null);
    } catch (e) {
      graphRenderList(graphDraft, String(e.message || e));
    }
  }

  // {"責務":{"graphShowDsl":"graphDraft を DSL の JSON にして graph-dsl の欄に表示する"},
  //  "処理":["GE.toDsl で DSL の辞書を作る","JSON.stringify で整形した文字列にする","graph-dsl の値に入れる"],
  //  "引数":{},
  //  "戻り値":"なし",
  //  "副作用":"graph-dsl の値を書き換える。サーバーへは送らない",
  //  "エラー":"例外は投げない（循環などは追加と接続の時点で拒否済み）"}
  function graphShowDsl() {
    document.getElementById("graph-dsl").value = JSON.stringify(GE.toDsl(graphDraft), null, 2);
  }

  // {"責務":{"graphApplyDsl":"DSL の欄の文字を読み、正しければ graphDraft をその内容に置き換えて一覧を更新する。誤りなら graphDraft は変えず、理由を一覧に出す"},
  //  "処理":["graph-dsl の値を graph_panel.js の applyDslText に渡す","ok なら graphDraft を結果の graph に置き換えて一覧を出す","ok でなければ graphDraft はそのままにし、error の文言を一覧の先頭に出す"],
  //  "引数":{},
  //  "戻り値":"なし",
  //  "副作用":"成功時は graphDraft を置き換え、graph-list を書き換える。通信はしない",
  //  "エラー":"読めない・形式が違う・端点が無い・循環の時は、日本語の理由を graph-list に出し、外へは投げない"}
  function graphApplyDsl() {
    var text = document.getElementById("graph-dsl").value;
    var res = window.graphPanel.applyDslText(graphDraft, text);
    if (!res.ok) {
      graphRenderList(graphDraft, res.error);
      return;
    }
    graphDraft = res.graph;
    graphRenderList(graphDraft, null);
  }

  // {"責務":{"initGraphControls":"種類の選択肢を作り、ボタンに操作を結び、空の一覧を表示する"},
  //  "処理":["select に GE.KINDS の各値を選択肢として入れる","ボタンの click に各操作を結ぶ","一覧を空の状態で表示する"],
  //  "引数":{},
  //  "戻り値":"なし",
  //  "副作用":"select の選択肢と各ボタンの click 登録を行う",
  //  "エラー":"要素が無い時は null 参照の例外になる（index.html の id と対応させる）"}
  function initGraphControls() {
    var sel = document.getElementById("graph-kind");
    GE.KINDS.forEach(function (kind) {
      var opt = document.createElement("option");
      opt.value = kind;
      opt.textContent = kind;
      sel.appendChild(opt);
    });
    document.getElementById("graph-add").addEventListener("click", graphAddNode);
    document.getElementById("graph-connect").addEventListener("click", graphConnectNodes);
    document.getElementById("graph-show").addEventListener("click", graphShowDsl);
    document.getElementById("graph-apply").addEventListener("click", graphApplyDsl);
    graphRenderList(graphDraft, null);
  }

  initGraphControls();

  // ---- 設定の確認・GPU の退避の記録・利用者の設定の保存（N316・N317・N318）----

  // {"責務":"学習の欄の現在の値を、TRAIN_MAP の鍵ごとに集める（空の欄と欄の無い鍵は入れない）","処理":["TRAIN_MAP の各鍵について、対応する入力欄の値を読む","値が空、または欄が無ければ飛ばす"],"戻り値":"{鍵: 値} の dict","副作用":"なし","エラー":"例外は投げない"}
  function trainFormSnapshot() {
    var out = {};
    Object.keys(TRAIN_MAP).forEach(function (key) {
      var el = document.getElementById(TRAIN_MAP[key]);
      if (el && el.value !== "") { out[key] = el.value; }
    });
    return out;
  }

  // {"責務":"学習の前に設定の解決を確かめる。学習の欄の値を既定値にして utility_config_resolve_op を呼び、結果の文を欄に出す（N316）","処理":["学習の欄の値を defaults にし、override は空の dict にする","callOp で utility_config_resolve_op を呼ぶ","結果を OllResolvePanel.previewText で文にして resolve-out に出す"],"引数":{},"戻り値":"なし","副作用":"通信（/ops/utility_config_resolve_op）と resolve-out の文字の書き換え。学習は始めない","エラー":"通信の失敗は resolve-out に理由を出す"}
  function resolveCheckClick() {
    var out = document.getElementById("resolve-out");
    out.value = "確かめています…";
    callOp("utility_config_resolve_op", { defaults: trainFormSnapshot(), override: {} }).then(function (res) {
      var payload = res && res.result !== undefined ? res.result : res;
      out.value = window.OllResolvePanel.previewText(payload);
    }).catch(function (err) {
      out.value = "失敗しました: " + (err && err.message ? err.message : err);
    });
  }

  // {"責務":"GPU の退避の記録の要約を資源の欄に出す（N317）。読むだけで記録は変えない","処理":["callOp で utility_vram_record_op を action summarize・state_path vram_records.json で呼ぶ","結果を VramText.vramRecordText で行の配列にし、改行でつないで vram-out に出す"],"戻り値":"なし","副作用":"通信（/ops/utility_vram_record_op）と vram-out の文字の書き換え","エラー":"通信の失敗は vram-out に理由を出す"}
  function vramCheckClick() {
    var out = document.getElementById("vram-out");
    out.textContent = "確かめています…";
    callOp("utility_vram_record_op", { action: "summarize", state_path: "vram_records.json" }).then(function (res) {
      var payload = res && res.result !== undefined ? res.result : res;
      out.textContent = window.VramText.vramRecordText(payload).join("\n");
    }).catch(function (err) {
      out.textContent = "失敗しました: " + (err && err.message ? err.message : err);
    });
  }

  // {"責務":"利用者の設定の保存・読込・一覧を utility_user_preset_op で行い、結果の一行を up-out に出す（N318）","処理":["名前は save と load で必須にする（空なら通信せず案内する）","save は学習の欄の値を config に入れる","結果を文にして up-out に出す"],"引数":{"action":"save・load・list のどれか"},"戻り値":"なし","副作用":"通信（/ops/utility_user_preset_op）と保存先 presets への書き込み（save の時だけ）、up-out の文字の書き換え","エラー":"名前の空や通信の失敗は up-out に理由を出す"}
  function userPresetClick(action) {
    var out = document.getElementById("up-out");
    var name = document.getElementById("up-name").value.trim();
    var req = { action: action, store_dir: "presets" };
    if (action !== "list") {
      if (name === "") { out.textContent = "設定の名前を入力してください"; return; }
      req.name = name;
    }
    if (action === "save") { req.config = trainFormSnapshot(); }
    out.textContent = "実行しています…";
    callOp("utility_user_preset_op", req).then(function (res) {
      var payload = res && res.result !== undefined ? res.result : res;
      if (action === "list") {
        var names = payload && Array.isArray(payload.names) ? payload.names : [];
        out.textContent = names.length > 0 ? "保存済みの設定: " + names.join("、") : "保存済みの設定はありません";
      } else if (action === "save") {
        out.textContent = "保存しました: " + name;
      } else {
        out.textContent = "読み込みました: " + name + "（" + JSON.stringify(payload && payload.config !== undefined ? payload.config : {}) + "）";
      }
    }).catch(function (err) {
      out.textContent = "失敗しました: " + (err && err.message ? err.message : err);
    });
  }

  document.getElementById("resolve-check").addEventListener("click", resolveCheckClick);
  document.getElementById("vram-check").addEventListener("click", vramCheckClick);
  document.getElementById("up-save").addEventListener("click", function () { userPresetClick("save"); });
  document.getElementById("up-load").addEventListener("click", function () { userPresetClick("load"); });
  document.getElementById("up-list").addEventListener("click", function () { userPresetClick("list"); });
})();
