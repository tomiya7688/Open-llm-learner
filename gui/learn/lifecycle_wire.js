// 成果物の段階の操作の画面の配線。実行ボタンの押下で入力を要求に組み立て、window.OllLearnCallOp で utility_artifact_lifecycle_op を呼び、結果を lifecycleText で表示する。
// 通常の script として app.js の後に読み込む。組み立ては lifecycle_panel.js、表示の文は lifecycle_view.js に任せる。
(function (root) {
  "use strict";

  // 送る操作の名前（サーバーの LEARN_OPS に登録された名前）
  var OP_NAME = "utility_artifact_lifecycle_op";

  // {"責務":{"confirmAction":"昇格と巻き戻しは正本を置き換えるため、実行前に利用者へ確かめる"},
  //  "処理":["操作が promote か rollback のときだけ確認を出す","gc（計画のみ）は確認なしで通す","確認の関数が無い環境では通す"],
  //  "引数":{"action":"画面の操作名（promote・rollback・gc）","message":"確認の文（日本語）"},
  //  "戻り値":"実行してよければ true、取りやめなら false",
  //  "副作用":"確認の画面を出す（ブラウザの確認ダイアログ）",
  //  "エラー":"例外は投げない（確認の関数が無ければ true）",
  //  "補足":"正本を置き換える操作だけを止める安全側の既定値（CLAUDE.md の破壊的操作の確認）"}
  function confirmAction(action, message) {
    if (action !== "promote" && action !== "rollback") { return true; }
    if (typeof root.confirm !== "function") { return true; }
    return root.confirm(message);
  }

  // {"責務":{"runLifecycle":"入力を検査して要求を作り、操作を呼んで結果を表示欄に出す"},
  //  "処理":["入力の欄から、操作に応じた欄の値を作る","要求の組み立てが誤りなら、その文を結果欄に出して終わる","正本を置き換える操作は確認し、取りやめなら何もしない","OllLearnCallOp で操作を呼び、結果を lifecycleText で日本語の行にして出す","失敗は結果欄に文で出し、ボタンを元に戻す"],
  //  "引数":{"out":"結果を出す pre 要素","btn":"実行ボタン要素","action":"画面の操作名","path":"成果物のフォルダの欄の値","other":"もう一方のフォルダの欄の値","keep":"件数の欄の値"},
  //  "戻り値":"なし（呼び出しの完了は Promise で扱い、結果は欄に出す）",
  //  "副作用":"結果欄の文字とボタンの無効化を変える。promote・rollback では成果物のフォルダのファイルを置き換える（サーバー側の操作）",
  //  "エラー":"例外は投げず、失敗の文を結果欄に出す",
  //  "補足":"OllLearnCallOp が無い時（app.js が読めていない時）は、その旨を結果欄に出す"}
  function runLifecycle(out, btn, action, path, other, keep) {
    var panel = root.lifecyclePanel, view = root.lifecycleView;
    var chk = panel.buildLifecycleForm(action, panel.formValues(action, path, other, keep));
    if (!chk.ok) { out.textContent = chk.error; return; }
    if (!confirmAction(action, "成果物の「" + action + "」を実行します。正本のファイルが置き換わることがあります。よろしいですか。")) {
      out.textContent = "取りやめました";
      return;
    }
    if (typeof root.OllLearnCallOp !== "function") {
      out.textContent = "操作を呼べません（画面の読み込みを確かめてください）";
      return;
    }
    btn.disabled = true;
    out.textContent = "実行中です…";
    root.OllLearnCallOp(OP_NAME, chk.req).then(function (res) {
      out.textContent = view.lifecycleText(res);
    }).catch(function (e) {
      out.textContent = "失敗しました: " + String((e && e.message) || e);
    }).then(function () { btn.disabled = false; });
  }

  // {"責務":{"init":"画面の欄とボタンを見つけ、実行ボタンに配線する"},
  //  "処理":["必要な欄（操作・成果物・もう一方・件数・ボタン・結果）が無ければ何もしない","実行ボタンの click で runLifecycle を呼ぶ"],
  //  "引数":{},
  //  "戻り値":"なし",
  //  "副作用":"実行ボタンに click の配線を付ける",
  //  "エラー":"例外は投げない（欄が無い時は配線しない）",
  //  "補足":"script は body の末尾で読み込まれるため、読み込み時点で欄が揃っている"}
  function init() {
    var sel = document.getElementById("lifecycle-action");
    var path = document.getElementById("lifecycle-path");
    var other = document.getElementById("lifecycle-other");
    var keep = document.getElementById("lifecycle-keep");
    var btn = document.getElementById("lifecycle-run");
    var out = document.getElementById("lifecycle-result");
    if (!sel || !path || !other || !keep || !btn || !out) { return; }
    btn.addEventListener("click", function () {
      runLifecycle(out, btn, sel.value, path.value, other.value, keep.value);
    });
  }
  init();
})(typeof window !== "undefined" ? window : globalThis);
