// エージェント設定の実行の要求（utility_agent_config_op）を頼む小さな欄（A101）。
// 純粋な関数 configRequestText は、要求の結果（{config, log}）を日本語の行の配列にする。画面の部分は、読み込まれた時に一つの欄を main に足すだけで、既存の app.js には触れない。
(function (root) {
  "use strict";

  // 操作の名前（core/cmd/mods/train/wire_agent_config_check.py の OP_NAME と同じ）
  var OP_NAME = "utility_agent_config_op";
  // 実行の操作の名前（core/cmd/mods/train/main.go の agent_config_run）
  var RUN_OP_NAME = "agent_config_run";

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

  // {"責務":"現在のトークンを返す。app.js が出す window.OllAgentToken.get を読む。取れなければ null（401 の時に欄を出す従来の経路を使う）","処理":["window.OllAgentToken.get が関数ならその戻り値を読む","空でない文字列ならそのまま返す","それ以外は null"],"引数":{},"戻り値":{"型":"string または null","内容":"トークン、または無し"},"副作用":"なし","エラー":"なし"}
  function currentToken() {
    // 補足: agent 画面のトークンは app.js の閉包にあるため、取得口 window.OllAgentToken を経由して読む
    var g = typeof window !== "undefined" ? window : undefined;
    var src = g && g.OllAgentToken;
    if (!src || typeof src.get !== "function") { return null; }
    var t = src.get();
    return typeof t === "string" && t !== "" ? t : null;
  }

  // {"責務":"ops の一つを POST /ops/<name> で呼び、応答の辞書を返す。フォームと実行ボタンが共に使う","処理":["authHeaders で要求ヘッダーを作る（トークンは currentToken）","body を JSON にして POST /ops/<name> を送る","401 ならトークン欄を出し、失敗にする","非 2xx なら応答の error か状態の番号で失敗にする","成功なら応答の辞書を返す"],"引数":{"name":"op の名前","body":"要求の辞書"},"戻り値":{"型":"Promise","内容":"応答の辞書"},"副作用":"通信する。401 の時は token-box を出す","エラー":"通信の失敗・非 2xx は Error で失敗する"}
  function postOp(name, body) {
    return fetch("/ops/" + name, {
      method: "POST",
      headers: authHeaders(currentToken()),
      body: JSON.stringify(body)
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
    });
  }

  // {"責務":"utility_agent_config_op の結果から、agent_config_run へ送る要求を作る","処理":["result が辞書で config が空でない文字列なら {config} を作る","log が空でない文字列なら要求に加える","それ以外は null"],"引数":{"result":"utility_agent_config_op の result（{config, log（省略可）}）"},"戻り値":{"型":"object または null","内容":"{config, log（省略可）}、または null"},"副作用":"なし","エラー":"なし"}
  function runRequestOf(result) {
    if (!result || typeof result !== "object" || typeof result.config !== "string" || result.config === "") { return null; }
    var req = { config: result.config };
    if (typeof result.log === "string" && result.log !== "") { req.log = result.log; }
    return req;
  }

  // {"責務":"設定どおりに実行する。設定の要求を確かめ（utility_agent_config_op）、次に agent_config_run を呼ぶ。表示は configRequestText の行と、実行の状態の一行","処理":["二つの欄から要求を作り、空なら案内を出す","utility_agent_config_op で設定ファイルの絶対パスを得る","runRequestOf で実行の要求を作り、agent_config_run を呼ぶ","configRequestText の行に実行の状態の一行を足して表示する"],"引数":{},"戻り値":{"型":"なし","内容":"なし"},"副作用":"二回通信する。表示欄を書き換える","エラー":"通信・検査の失敗は表示欄に一行で出す"}
  function runConfig() {
    var status = document.getElementById("c-status");
    var box = document.getElementById("c-result");
    var req = buildRequest(document.getElementById("c-root").value, document.getElementById("c-rel").value);
    if (req === null) {
      status.textContent = "設定フォルダと設定ファイルの両方を入れてください。";
      return;
    }
    status.textContent = "実行しています…";
    postOp(OP_NAME, req).then(function (doc) {
      var resolved = doc && doc.result;
      var runReq = runRequestOf(resolved);
      if (runReq === null) { throw new Error(configRequestText(resolved)[0]); }
      var lines = configRequestText(resolved);
      return postOp(RUN_OP_NAME, runReq).then(function (rd) {
        var r = (rd && rd.result) || {};
        var n = Array.isArray(r.steps) ? r.steps.length : 0;
        lines.push("実行の状態: " + (r.status || "不明") + "（" + n + " ステップ）");
        return lines;
      });
    }).then(function (lines) {
      status.textContent = "";
      renderLines(box, lines);
    }, function (e) {
      status.textContent = "";
      renderLines(box, [e && e.message ? e.message : "失敗しました"]);
    });
  }

  // {"責務":"設定の要求の欄を main に足し、送信で utility_agent_config_op を呼ぶ","処理":["main が無ければ何もしない","fieldset と二つの入力と送信ボタンと表示欄を作る","送信時に要求を作り、postOp で utility_agent_config_op を呼ぶ","成功なら configRequestText で表示し、失敗なら一行の案内を出す"],"引数":{},"戻り値":{"型":"なし","内容":"なし"},"副作用":"DOM に欄を足す。送信時に通信する","エラー":"通信の失敗は表示欄に出す"}

  // {"責務":"結果の行を、表示欄の子要素として並べ直す","処理":["欄の中身を空にする","行ごとに p 要素を作って足す"],"引数":{"box":"表示欄の要素","lines":"行の配列"},"戻り値":{"型":"なし","内容":"なし"},"副作用":"DOM の中身を書き換える","エラー":"なし"}
  function renderLines(box, lines) {
    box.textContent = "";
    lines.forEach(function (line) {
      var p = document.createElement("p");
      p.textContent = line;
      box.appendChild(p);
    });
  }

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
      '<button id="c-exec" type="button" class="secondary small">設定どおりに実行</button>' +
      '<span class="status" role="status" aria-live="polite" id="c-status"></span></div>' +
      '</form>' +
      '<div id="c-result" class="status" aria-live="polite"></div>';
    main.appendChild(section);

    var form = document.getElementById("agent-config-form");
    var status = document.getElementById("c-status");
    var box = document.getElementById("c-result");
    document.getElementById("c-exec").addEventListener("click", runConfig);
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var req = buildRequest(document.getElementById("c-root").value, document.getElementById("c-rel").value);
      if (req === null) {
        status.textContent = "設定フォルダと設定ファイルの両方を入れてください。";
        return;
      }
      status.textContent = "確かめています…";
      postOp(OP_NAME, req).then(function (doc) {
        status.textContent = "";
        renderLines(box, configRequestText(doc && doc.result));
      }, function (e) {
        status.textContent = "";
        renderLines(box, [e && e.message ? e.message : "失敗しました"]);
      });
    });
  }

  var api = { configRequestText: configRequestText, buildRequest: buildRequest, authHeaders: authHeaders, currentToken: currentToken, runRequestOf: runRequestOf, OP_NAME: OP_NAME, RUN_OP_NAME: RUN_OP_NAME };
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
