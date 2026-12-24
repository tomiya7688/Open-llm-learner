// ノードグラフの編集欄（「グラフの編集」）の表示。graph_editor.js の純粋な関数で節と接続を組み立て、要約の行と DSL（JSON）の欄を出す。
// graphPanelText は純粋な関数（画面・通信・ファイルに触れない）。mount だけが DOM を書き換え、通信はしない。
// ブラウザでは globalThis.graphPanel、Node では module.exports から使える。
(function (root) {
  "use strict";

  // {"責務":{"graphPanelText":"graph の要約を、画面に出す日本語の行の配列にする（節の数・循環・入力の不足・節の一覧）"},
  //  "処理":["節と接続が無ければ案内の行を先頭に入れる","節と接続の件数を一行にする","循環があれば経路を、無ければ循環が無い旨を一行にする","入力が繋がっていない節を一行にする（無ければ無い旨）","節ごとに「節: id（種類）」の行を入れる"],
  //  "引数":{"graph":"DSL の辞書（nodes・edges を持つ）"},
  //  "戻り値":"表示する行の文字列の配列",
  //  "副作用":"なし（入力の graph は変更しない）",
  //  "エラー":"例外は投げない（循環や未接続の検査は graph_editor.js の関数に任せる）",
  //  "補足":"循環と入力の不足は graph_editor.js の findCycle と unconnectedInputs の結果をそのまま使う"}
  function graphPanelText(graph) {
    var GE = globalThis.graphEditor;
    var nodes = graph.nodes || [];
    var edges = graph.edges || [];
    var lines = [];
    if (nodes.length === 0 && edges.length === 0) {
      lines.push("節がまだありません。ノードを追加してください。");
    }
    lines.push("節 " + nodes.length + " 件・接続 " + edges.length + " 件");
    var cycle = GE.findCycle(graph);
    if (cycle.length > 0) {
      lines.push("循環があります: " + cycle.concat([cycle[0]]).join(" → "));
    } else {
      lines.push("循環はありません");
    }
    var unfed = GE.unconnectedInputs(graph);
    if (unfed.length > 0) {
      lines.push("入力が繋がっていない節: " + unfed.join("、"));
    } else {
      lines.push("入力の不足はありません");
    }
    nodes.forEach(function (node) {
      lines.push("節: " + node.id + "（" + node.type + "）");
    });
    return lines;
  }

  // {"責務":{"mount":"グラフの編集欄の要素に、節の追加・接続・DSL の表示を結ぶ。欄が無い画面では何もしない"},
  //  "処理":["必要な要素（gp-list など）と graphEditor が無ければ null を返す","空の DSL を作り、追加の種類の選択肢を入れる","追加・接続の操作を結び、一覧と DSL の欄を描く"],
  //  "引数":{"doc":"要素を探す document。省略時は画面の document"},
  //  "戻り値":"描画を行った時は {getGraph}（現在の DSL の辞書を返す関数）。欄が無い時は null",
  //  "副作用":"欄の選択肢・一覧・DSL の値を書き換え、ボタンの click を登録する。通信はしない",
  //  "エラー":"追加や接続の失敗は gp-error に文言を出し、例外は外へ投げない"}
  function mount(doc) {
    var d = doc || (typeof document !== "undefined" ? document : null);
    var GE = root.graphEditor;
    if (!d || !GE || !d.getElementById("gp-list")) { return null; }
    // 編集中の DSL の辞書（操作のたびに新しい辞書に置き換える）
    var draft = { format: "text-eater.graph", version: 1, nodes: [], edges: [] };
    var kindSel = d.getElementById("gp-kind");

    // {"責務":{"render":"一覧・DSL の欄・エラーの欄を draft の内容で描く"},"処理":["graphPanelText の行を一覧に入れる","DSL を整形した JSON にして gp-dsl に入れる","errorText があれば gp-error に出す"],"引数":{"errorText":"直前の操作の日本語のエラー。無い時は空文字"},"戻り値":"なし","副作用":"gp-list・gp-dsl・gp-error の内容を書き換える","エラー":"例外は投げない"}
    function render(errorText) {
      var list = d.getElementById("gp-list");
      list.textContent = "";
      graphPanelText(draft).forEach(function (line) {
        var li = d.createElement("li");
        li.textContent = line;
        list.appendChild(li);
      });
      d.getElementById("gp-dsl").value = JSON.stringify(GE.toDsl(draft), null, 2);
      d.getElementById("gp-error").textContent = errorText || "";
    }

    // {"責務":{"addFromForm":"種類の欄の値で節を加え、結果を描く"},"処理":["GE.addNode で節を作る","成功なら draft を置き換えて描く","失敗なら文言を gp-error に出す"],"引数":{},"戻り値":"なし","副作用":"draft と画面を書き換える","エラー":"GE.addNode の例外は文言にして gp-error に出す"}
    function addFromForm() {
      try {
        draft = GE.addNode(draft, kindSel.value);
        render("");
      } catch (e) {
        render(String(e.message || e));
      }
    }

    // {"責務":{"connectFromForm":"from と to の欄の id をつなぎ、結果を描く"},"処理":["前後の空白を除いた id で GE.connect を呼ぶ","成功なら draft を置き換えて描く","失敗（未知の id・循環）は文言を gp-error に出す"],"引数":{},"戻り値":"なし","副作用":"draft と画面を書き換える","エラー":"GE.connect の例外は文言にして gp-error に出す"}
    function connectFromForm() {
      var fromId = d.getElementById("gp-from").value.trim();
      var toId = d.getElementById("gp-to").value.trim();
      try {
        draft = GE.connect(draft, fromId, toId);
        render("");
      } catch (e) {
        render(String(e.message || e));
      }
    }

    // 種類の選択肢を作る（画面の追加欄と graph_editor の種類の一覧を一致させる）
    GE.KINDS.forEach(function (kind) {
      var opt = d.createElement("option");
      opt.value = kind;
      opt.textContent = kind;
      kindSel.appendChild(opt);
    });
    d.getElementById("gp-add").addEventListener("click", addFromForm);
    d.getElementById("gp-connect").addEventListener("click", connectFromForm);
    render("");
    return { getGraph: function () { return draft; } };
  }

  var api = { graphPanelText: graphPanelText, mount: mount };
  root.graphPanel = api;
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
})(typeof globalThis !== "undefined" ? globalThis : this);
