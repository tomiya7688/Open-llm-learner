// チャット画面。送信のたびに POST /package へ {"kind":"text","text":...} を送り、返答を表示する。
(function () {
  "use strict";
  var log = document.getElementById("log");
  var form = document.getElementById("form");
  var input = document.getElementById("input");
  var send = document.getElementById("send");
  var status = document.getElementById("status");
  var model = document.getElementById("model");

  // 会話に一つの発言を足す（textContent で入れ、HTML として解釈させない）
  function add(role, text) {
    var div = document.createElement("div");
    div.className = "msg " + role;
    div.textContent = text;
    log.appendChild(div);
    log.scrollTop = log.scrollHeight;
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

  // 資源の表示を更新する。少ない時は小さいモデルの候補をボタンで出す（自動では切り替えない）
  function showResources(doc) {
    resText.textContent = "空き RAM: " + fmt(doc.ram_free_bytes) + " / 空き VRAM: " + fmt(doc.vram_free_bytes);
    var low = (typeof doc.ram_free_bytes === "number" && doc.ram_free_bytes < LOW_BYTES) ||
      (typeof doc.vram_free_bytes === "number" && doc.vram_free_bytes < LOW_BYTES);
    var alts = Array.isArray(doc.alternatives) ? doc.alternatives : [];
    choices.textContent = "";
    if (!low || alts.length === 0) { hint.hidden = true; return; }
    hintMsg.textContent = "資源が少なくなっています。より小さいモデルに切り替えられます（選んだ時だけ切り替わります）。";
    alts.forEach(function (alt) {
      var b = document.createElement("button");
      b.type = "button";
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

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var text = input.value.trim();
    if (!text) { return; }
    add("user", text);
    input.value = "";
    send.disabled = true;
    status.textContent = "送信中…";
    // モデルの場所は表示用の入力。配信側のパッケージは起動時に決まるため、要求には含めない。
    fetch("/package", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ kind: "text", text: text })
    }).then(function (res) {
      return res.json().then(function (doc) { return { ok: res.ok, doc: doc }; });
    }).then(function (r) {
      if (!r.ok) { throw new Error(r.doc.error || "エラーです"); }
      add("bot", r.doc.text !== undefined ? String(r.doc.text) : JSON.stringify(r.doc));
      var tps = r.doc.tokens_per_second;
      var speed = typeof tps === "number" ? "速さ: " + tps.toFixed(1) + " トークン/秒" : "速さ: 不明";
      status.textContent = (model.value ? "モデル: " + model.value + " / " : "") + speed;
      refreshResources();
    }).catch(function (err) {
      status.textContent = "失敗しました: " + err.message;
    }).then(function () {
      send.disabled = false;
      input.focus();
    });
  });
})();
