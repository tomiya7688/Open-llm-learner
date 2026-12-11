// 学習画面（U397）。POST /ops/train・/ops/evaluate を呼ぶ。値は trainer.py の既定と検査（settings）に合わせ、不正な値は送らない。
// トークンは入力欄からメモリに持つだけで、保存しない。成果物の一覧は保存先の文字列だけを localStorage に覚える。
(function () {
  "use strict";

  var LIST_KEY = "oll-learn-artifacts"; // 成果物の保存先の一覧（秘密は入れない）
  var MAX_SEED = 4294967295; // trainer.MAX_SEED と同じ上限（32bit）
  var token = null; // メモリだけ。保存しない
  var busy = false;
  var runningOut = null; // 実行中の学習の保存先（停止ボタンが宛先に使う。U482）
  var stopSentFor = null; // 今の学習で停止を送った保存先。同じ学習に二度送らないため（U489）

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

  // {"責務":"学習の入力（フォームの値）を trainer.settings の検査に合わせて確かめ、送る要求を作る","引数":{"v":"{dataset,out_dir,arch,steps,batch_size,lr,seed,valid_fraction,d_model,n_layer,n_head,context,device,precision} の文字列"},"戻り値":"{ok, req, errors}。errors は {項目名: 理由}。ok が偽なら req は空"}
  function validateTrain(v) {
    var errors = {};
    var req = {};
    ["dataset", "out_dir"].forEach(function (k) {
      if (typeof v[k] !== "string" || v[k].trim() === "") { errors[k] = k + " は空でない文字列で指定してください"; } else { req[k] = v[k].trim(); }
    });
    if (["transformer", "lstm"].indexOf(v.arch) < 0) { errors.arch = "arch は transformer か lstm にしてください"; } else { req.arch = v.arch; }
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
    var seed = toInt(v.seed);
    if (seed === null || seed < 0 || seed > MAX_SEED) { errors.seed = "seed は 0 から " + MAX_SEED + " までの整数で指定してください"; } else { req.seed = seed; }
    var lr = toNum(v.lr);
    if (lr === null || !(lr > 0 && lr < 1)) { errors.lr = "lr は 0 より大きく 1 未満の数にしてください"; } else { req.lr = lr; }
    var vf = toNum(v.valid_fraction);
    if (vf === null || !(vf >= 0 && vf < 0.5)) { errors.valid_fraction = "valid_fraction は 0 以上 0.5 未満にしてください"; } else { req.valid_fraction = vf; }
    if (req.d_model && req.n_head && !errors.d_model && !errors.n_head && req.d_model % req.n_head !== 0) {
      errors.d_model = "d_model は n_head で割り切れる値にしてください";
    }
    return Object.keys(errors).length ? { ok: false, req: {}, errors: errors } : { ok: true, req: req, errors: {} };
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
    return fetch("/ops/" + name, { method: "POST", headers: headers, body: JSON.stringify(body) }).then(function (r) {
      var ctype = r.headers.get("Content-Type") || "";
      if (r.ok && onEvent && ctype.indexOf("application/x-ndjson") === 0 && r.body && r.body.getReader) {
        return readStream(r.body.getReader(), onEvent);
      }
      return r.json().catch(function () { return {}; }).then(function (doc) {
        if (r.status === 401) { document.getElementById("token-box").hidden = false; throw new Error("認証が必要です。トークンを入力してください"); }
        if (!r.ok) { throw new Error(doc.error || ("失敗しました（" + r.status + "）")); }
        return doc;
      });
    }, function () { throw disconnectError("接続が切れました"); }); // 送信の段階での通信の失敗（U489）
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
      else if (doc.error) { throw new Error(doc.error); }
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
      }, function () { throw disconnectError("学習の接続が切れました"); }); // 読みの途中で通信が切れた（U489）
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
      var del = document.createElement("button");
      del.type = "button"; del.className = "secondary small"; del.textContent = "一覧から外す";
      del.addEventListener("click", function () { saveList(loadList().filter(function (x) { return x !== p; })); renderArtifacts(); });
      var desc = document.createElement("button");
      desc.type = "button"; desc.className = "secondary small"; desc.textContent = "種類と大きさ";
      var info = document.createElement("span");
      info.className = "status"; info.setAttribute("role", "status");
      desc.addEventListener("click", function () {
        info.textContent = "調べています…";
        callOp("package_describe", { package_dir: p }).then(function (res) {
          info.textContent = describeSummary(res.result);
        }).catch(function (e) { info.textContent = "調べられません: " + String(e.message || e); });
      });
      li.appendChild(span); li.appendChild(use); li.appendChild(desc); li.appendChild(del); li.appendChild(info);
      ul.appendChild(li);
    });
  }

  // {"責務":"操作中の表示とボタンの可否を切り替える","引数":{"on":"操作中なら true"}}
  function setBusy(on) {
    busy = on;
    document.getElementById("train-start").disabled = on;
    document.getElementById("eval-start").disabled = on;
    document.getElementById("train-stop").disabled = !on || runningOut === null;
  }

  // {"責務":"実行中の学習へ停止を要求する（POST /ops/stop。U482）","処理":["宛先は実行中の学習の保存先だけ","受け付けられたら状態を「停止を要求しました」にする"],"副作用":"通信・表示"}
  function requestStop() {
    var statusEl = document.getElementById("train-status");
    if (runningOut === null || stopSentFor === runningOut) { return; }
    stopSentFor = runningOut;
    document.getElementById("train-stop").disabled = true;
    sendStop(runningOut).then(function (doc) {
      if (!busy) { return; } // 応答より先に学習が終わっていたら、終了の表示を上書きしない
      statusEl.textContent = doc.accepted ? "停止を要求しました。次の反復の終わりに止まります…" : "実行中の学習がありません";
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

  var TRAIN_MAP = { dataset: "t-dataset", out_dir: "t-out", arch: "t-arch", steps: "t-steps", batch_size: "t-batch", lr: "t-lr", seed: "t-seed", valid_fraction: "t-valid", d_model: "t-dmodel", n_layer: "t-layer", n_head: "t-head", context: "t-context", device: "t-device", precision: "t-precision", resume: "t-resume" };
  var EVAL_MAP = { model_dir: "e-model", dataset: "e-dataset", device: "e-device" };

  // {"責務":"検査を通った入力だけを op に送り、結果を状態に出す","引数":{"op":"op の名前","validate":"検査の関数","map":"入力欄の対応","statusId":"状態の要素の id","done":"(res, req)=>文字列。成功時の表示と後処理","onEvent":"進捗を一件ずつ受ける関数（省略可。U478）"},"副作用":"通信・表示"}
  function run(op, validate, map, statusId, done, onEvent) {
    var statusEl = document.getElementById(statusId);
    if (busy) { return; }
    var chk = validate(readForm(map));
    showErrors(map, chk.errors, statusEl);
    if (!chk.ok) { return; } // 不正な値は送らない
    runningOut = op === "train" ? chk.req.out_dir : null;
    var out = runningOut; // 切れた時に止める宛先（この実行の中で固定する）
    stopSentFor = null; // 新しい実行は、まだ停止を送っていない（U489）
    setBusy(true);
    statusEl.textContent = "実行中です…";
    callOp(op, chk.req, onEvent).then(function (res) {
      statusEl.textContent = done(res, chk.req);
      statusEl.className = "status";
    }).catch(function (e) {
      statusEl.textContent = String(e.message || e);
      statusEl.className = "status error";
      if (e && e.disconnected && out !== null) { stopAfterDisconnect(out, statusEl); } // 学習の途中で切れた時だけ止める（U489）
    }).then(function () { runningOut = null; setBusy(false); });
  }

  // {"責務":"数値を表示用に丸める","引数":{"x":"数"},"戻り値":"文字列"}
  function fmt(x) { return typeof x === "number" ? String(Math.round(x * 10000) / 10000) : String(x); }

  document.getElementById("train-form").addEventListener("submit", function (ev) {
    ev.preventDefault();
    var progress = document.getElementById("train-progress");
    if (!busy) { progress.textContent = ""; }
    run("train", validateTrain, TRAIN_MAP, "train-status", function (res, req) {
      var r = res.result || {};
      if (r.stopped) { return "学習を停止しました（step " + r.stopped_at_step + "）。「チェックポイントから再開」を選んで開始すると続きから学習します。保存先: " + req.out_dir; } // 完走していないので一覧には入れない
      var list = loadList().filter(function (x) { return x !== req.out_dir; });
      list.unshift(req.out_dir);
      saveList(list);
      renderArtifacts();
      return "学習が終わりました。保存先: " + req.out_dir + (r.perplexity !== undefined ? "（perplexity " + fmt(r.perplexity) + "）" : "");
    }, function (ev) { addProgress(eventLine(ev)); });
  });
  document.getElementById("train-stop").addEventListener("click", requestStop);
  document.getElementById("eval-form").addEventListener("submit", function (ev) {
    ev.preventDefault();
    run("evaluate", validateEval, EVAL_MAP, "eval-status", function (res) {
      var r = res.result || {};
      return "loss " + fmt(r.loss) + " / perplexity " + fmt(r.perplexity) + " / tokens " + r.tokens;
    });
  });
  document.getElementById("token-box").addEventListener("submit", function (ev) {
    ev.preventDefault();
    var el = document.getElementById("token-input");
    token = el.value || null;
    el.value = "";
    document.getElementById("token-box").hidden = true;
  });

  window.LearnApp = { validateTrain: validateTrain, validateEval: validateEval, eventLine: eventLine, formatBytes: formatBytes, describeSummary: describeSummary };
  renderArtifacts();
})();
