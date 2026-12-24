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

  // {"責務":{"applyDslText":"画面の DSL の文字列を読み、適用できる時だけ新しい graph を返す。失敗時は現在の graph を変えずに日本語の理由を返す"},
  //  "処理":["GE.fromDsl で JSON を読み、形式の違いを拒否する","節の id の重複を確かめる","接続の端点が節に無い時は拒否する","GE.findCycle で循環を確かめる","すべて通れば {ok: true, graph} を返す"],
  //  "引数":{"current":"今の編集中の DSL の辞書（失敗時にそのまま返す）","text":"画面の DSL の欄の JSON 文字列"},
  //  "戻り値":"成功は {ok: true, graph: 新しい DSL の辞書, error: null}、失敗は {ok: false, graph: current, error: 日本語の理由}",
  //  "副作用":"なし（current と text は変更しない）",
  //  "エラー":"例外は投げず、失敗は戻り値の error に入れる",
  //  "補足":"接続の端点の検査は findCycle より前に行う（findCycle は未知の端点を扱えないため）"}
  function applyDslText(current, text) {
    var GE = globalThis.graphEditor;
    var fail = function (message) { return { ok: false, graph: current, error: message }; };
    var next;
    try {
      next = GE.fromDsl(String(text));
    } catch (e) {
      return fail(String(e.message || e));
    }
    var ids = {};
    for (var i = 0; i < next.nodes.length; i++) {
      var id = next.nodes[i] && next.nodes[i].id;
      if (typeof id !== "string" || id === "") { return fail("節の id は空でない文字列である必要があります"); }
      if (ids[id]) { return fail("節の id が重複しています: " + id); }
      ids[id] = true;
    }
    for (var j = 0; j < next.edges.length; j++) {
      var edge = next.edges[j];
      if (!Array.isArray(edge) || edge.length !== 2) { return fail("接続は [元の id, 先の id] の形である必要があります"); }
      if (!ids[edge[0]] || !ids[edge[1]]) {
        return fail("接続の端点が節にありません: " + edge[0] + " → " + edge[1]);
      }
    }
    var cycle = GE.findCycle(next);
    if (cycle.length > 0) {
      return fail("循環があるため適用できません: " + cycle.concat([cycle[0]]).join(" → "));
    }
    return { ok: true, graph: next, error: null };
  }

  var api = { graphPanelText: graphPanelText, applyDslText: applyDslText };
  root.graphPanel = api;
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
})(typeof globalThis !== "undefined" ? globalThis : this);
