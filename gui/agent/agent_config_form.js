// エージェント設定の実行の要求（utility_agent_config_op）を頼む小さな欄（A101）。
// 純粋な関数 configRequestText は、要求の結果（{config, log}）を日本語の行の配列にする。画面の部分は、読み込まれた時に一つの欄を main に足すだけで、既存の app.js には触れない。
(function (root) {
  "use strict";

  // 操作の名前（core/cmd/mods/train/wire_agent_config_check.py の OP_NAME と同じ）
  var OP_NAME = "utility_agent_config_op";

  // {"責務":"要求の結果を、画面に出す日本語の行の配列にする","処理":["結果が辞書でなく config が文字列でなければ、設定の未決の一行を返す","config の行を先頭に置く","log が文字列なら記録の行、無ければ記録を書かない旨の行を置く"],"引数":{"result":"utility_agent_config_op の結果。{config: 文字列, log: 文字列（省略可）}"},"戻り値":{"型":"string の配列","内容":"画面に出す行（一行が一つの文字列）"},"副作用":"なし","エラー":"なし。不正な入力は一行の案内にする"}
  function configRequestText(result) {
    if (!result || typeof result !== "object" || typeof result.config !== "string" || result.config === "") {
      return ["設定ファイルが決まっていません。フォルダと相対パスを入れてください。"];
    }
    var lines = ["設定ファイル: " + result.config];
    if (typeof result.log === "string" && result.log !== "") {
      lines.push("行動の記録: " + result.log);
    } else {
      lines.push("行動の記録: 書きません");
    }
    return lines;
  }

  // {"責務":"入力の文字列の両端の空白を除き、空なら null にする","処理":["文字列でなければ null","trim して空なら null","空でなければ trim した文字列"],"引数":{"v":"入力の値"},"戻り値":{"型":"string または null","内容":"整えた値、または空の印"},"副作用":"なし","エラー":"なし"}
  function clean(v) {
    if (typeof v !== "string") { return null; }
    var t = v.trim();
    return t === "" ? null : t;
  }

  // {"責務":"フォームの入力から要求の辞書を作る。空の欄があれば null を返す","処理":["config_root と rel_path を整える","どちらかが空なら null","二つを持つ辞書を返す"],"引数":{"configRoot":"設定フォルダの絶対パス","relPath":"設定フォルダからの相対パス"},"戻り値":{"型":"object または null","内容":"{config_root, rel_path}"},"副作用":"なし","エラー":"なし"}
  function buildRequest(configRoot, relPath) {
    var root = clean(configRoot);
    var rel = clean(relPath);
    if (root === null || rel === null) { return null; }
    return { config_root: root, rel_path: rel };
  }

  // {"責務":"トークンがあれば Authorization: Bearer の要求ヘッダーを作る（learn 画面と同じ形）","処理":["JSON の Content-Type を入れる","トークンが空でない文字列なら Authorization を足す","ヘッダーの辞書を返す"],"引数":{"token":"メモリに持つトークン。無ければ null か空の文字列"},"戻り値":{"型":"object","内容":"{Content-Type, Authorization（任意）}"},"副作用":"なし","エラー":"なし"}
  function authHeaders(token) {
    var h = { "Content-Type": "application/json" };
    if (typeof token === "string" && token !== "") { h.Authorization = "Bearer " + token; }
    return h;
  }

  // {"責務":"現在のトークンを返す。この欄からは見えないため、取れなければ null（401 の時に欄を出す従来の経路を使う）","処理":["トークンの取得口を確かめる（未接続のため今は null）"],"引数":{},"戻り値":{"型":"string または null","内容":"トークン、または無し"},"副作用":"なし","エラー":"なし"}
  function currentToken() {
    // 補足: agent 画面のトークンは gui/agent/app.js の閉包にあり、この file からは読めない。接続は別作業で行う
    return null;
  }

  // {"責務":"結果の行を、表示欄の子要素として並べ直す","処理":["欄の中身を空にする","行ごとに p 要素を作って足す"],"引数":{"box":"表示欄の要素","lines":"行の配列"},"戻り値":{"型":"なし","内容":"なし"},"副作用":"DOM の中身を書き換える","エラー":"なし"}
  function renderLines(box, lines) {
    box.textContent = "";
    lines.forEach(function (line) {
      var p = document.createElement("p");
      p.textContent = line;
      box.appendChild(p);
    });
  }

  // {"責務":"設定の要求の欄を main に足し、送信で utility_agent_config_op を呼ぶ","処理":["main が無ければ何もしない","fieldset と二つの入力と送信ボタンと表示欄を作る","送信時に要求を作り、POST /ops/utility_agent_config_op を呼ぶ","成功なら configRequestText で表示し、失敗なら一行の案内を出す"],"引数":{},"戻り値":{"型":"なし","内容":"なし"},"副作用":"DOM に欄を足す。送信時に通信する","エラー":"通信の失敗は表示欄に出す"}
  function mountForm() {
    var main = document.querySelector("main.learn");
    if (!main) { return; }
    var section = document.createElement("section");
    section.setAttribute("aria-labelledby", "config-h");
    section.innerHTML =
      '<h2 id="config-h">エージェントの設定</h2>' +
      '<form id="agent-config-form" novalidate>' +
      '<div class="grid">' +
      '<label for="c-root">設定フォルダ（絶対パス）</label>' +
      '<input id="c-root" type="text" autocomplete="off" placeholder="例: /home/user/agent-configs">' +
      '<label for="c-rel">設定ファイル（設定フォルダからの相対パス）</label>' +
      '<input id="c-rel" type="text" autocomplete="off" placeholder="例: runs/night.json">' +
      '</div>' +
      '<div class="toolbar"><button id="c-run" type="submit" class="secondary small">設定を確かめる</button>' +
      '<span class="status" role="status" aria-live="polite" id="c-status"></span></div>' +
      '</form>' +
      '<div id="c-result" class="status" aria-live="polite"></div>';
    main.appendChild(section);

    var form = document.getElementById("agent-config-form");
    var status = document.getElementById("c-status");
    var box = document.getElementById("c-result");
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var req = buildRequest(document.getElementById("c-root").value, document.getElementById("c-rel").value);
      if (req === null) {
        status.textContent = "設定フォルダと設定ファイルの両方を入れてください。";
        return;
      }
      status.textContent = "確かめています…";
      fetch("/ops/" + OP_NAME, {
        method: "POST",
        headers: authHeaders(currentToken()),
        body: JSON.stringify(req)
      }).then(function (r) {
        return r.json().catch(function () { return {}; }).then(function (doc) {
          if (r.status === 401) {
            var tokenBox = document.getElementById("token-box");
            if (tokenBox) { tokenBox.hidden = false; }
            throw new Error("認証が必要です。トークンを入力してから、もう一度試してください。");
          }
          if (!r.ok) { throw new Error((doc && doc.error) || "失敗しました（" + r.status + "）"); }
          return doc;
        });
      }).then(function (doc) {
        status.textContent = "";
        renderLines(box, configRequestText(doc && doc.result));
      }, function (e) {
        status.textContent = "";
        renderLines(box, [e && e.message ? e.message : "失敗しました"]);
      });
    });
  }

  var api = { configRequestText: configRequestText, buildRequest: buildRequest, authHeaders: authHeaders, OP_NAME: OP_NAME };
  if (typeof document !== "undefined" && document.querySelector) {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", mountForm);
    } else {
      mountForm();
    }
  }
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OllAgentConfigForm = api; }
})(typeof window !== "undefined" ? window : (typeof self !== "undefined" ? self : undefined));
