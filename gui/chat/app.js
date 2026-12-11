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
      status.textContent = model.value ? "モデル: " + model.value : "";
    }).catch(function (err) {
      status.textContent = "失敗しました: " + err.message;
    }).then(function () {
      send.disabled = false;
      input.focus();
    });
  });
})();
