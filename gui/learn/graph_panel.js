// ノードグラフの要約の行を作る。graphPanelText は純粋な関数（画面・通信・ファイルに触れない）。
// 画面の欄（「ノードグラフを組み立てる」の graph-list）は app.js が graphPanelText の行を表示する。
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

  var api = { graphPanelText: graphPanelText };
  root.graphPanel = api;
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
})(typeof globalThis !== "undefined" ? globalThis : this);
