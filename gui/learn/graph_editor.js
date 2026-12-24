// ノードグラフの編集（G3）の純粋な関数。節の追加・接続・削除と、DSL（JSON）への変換・読み込みを行う。通信・画面の書き換え・ファイルへの作用はない。
// 組み立ての結果は node_graph_compile.compile_graph が受け取る DSL（format・version・nodes・edges）と同じ形にする。
// すべての関数は入力を変更せず、新しいオブジェクトを返す。ブラウザでは globalThis.graphEditor、Node では module.exports から使える。
(function (root) {
  "use strict";

  // DSL の形式名（node_graph_compile.GRAPH_FORMAT と同じ）
  var GRAPH_FORMAT = "text-eater.graph";
  // DSL の版（docs/design/node-graph-composition.md の 2 節と同じ）
  var GRAPH_VERSION = 1;
  // 画面で追加できる節の種類（node_graph_check.KNOWN_TYPES と同じ）
  var KINDS = ["embed", "block", "head"];
  // 種類ごとの既定の params（追加直後に compile_graph の検査を通る最小の値）
  var DEFAULT_PARAMS = {
    embed: { dim: 64 },
    block: { arch: "transformer", dim: 64 },
    head: { dim: 64 }
  };

  // {"責務":{"cloneJson":"JSON として表せる値を、共有しない新しい値に複製する"},
  //  "処理":["JSON の文字列に変換してから読み直す"],
  //  "引数":{"value":"JSON として表せる値（辞書・配列・文字列・数・真偽・null）"},
  //  "戻り値":"複製した値（入力と参照を共有しない）",
  //  "副作用":"なし",
  //  "エラー":"循環参照など JSON にできない値は JSON.stringify の例外をそのまま上げる",
  //  "補足":"入力を変更しないため、戻り値を返す関数はこれで複製してから組み立てる"}
  function cloneJson(value) {
    return JSON.parse(JSON.stringify(value));
  }

  // {"責務":{"hasNode":"指定の id の節が graph にあるかを調べる"},
  //  "処理":["nodes を順に見て、id が一致する節があれば true を返す"],
  //  "引数":{"graph":"DSL の辞書（nodes を持つ）","id":"調べる節の id"},
  //  "戻り値":"ある時は true、無い時は false",
  //  "副作用":"なし",
  //  "エラー":"例外は投げない"}
  function hasNode(graph, id) {
    return graph.nodes.some(function (node) { return node.id === id; });
  }

  // {"責務":{"requireNode":"指定の id の節が無ければ、日本語の例外を投げる"},
  //  "処理":["hasNode で確かめ、無ければ id を示す日本語のエラーを投げる"],
  //  "引数":{"graph":"DSL の辞書","id":"確かめる節の id"},
  //  "戻り値":"なし（ある時は何もしない）",
  //  "副作用":"なし",
  //  "エラー":"id の節が graph に無い時は「節が見つかりません」を含む Error を投げる"}
  function requireNode(graph, id) {
    if (!hasNode(graph, id)) {
      throw new Error("節が見つかりません: " + String(id));
    }
  }

  // {"責務":{"nextNodeId":"種類の名前に数字を付けた、graph で未使用の id を作る"},
  //  "処理":["1 から順に番号を増やし、種類 + 番号 の id が無いものを選ぶ"],
  //  "引数":{"graph":"DSL の辞書","kind":"節の種類（embed・block・head のいずれか）"},
  //  "戻り値":"未使用の id の文字列（例: block3）",
  //  "副作用":"なし",
  //  "エラー":"例外は投げない"}
  function nextNodeId(graph, kind) {
    var n = 1;
    while (hasNode(graph, kind + n)) { n += 1; }
    return kind + n;
  }

  // {"責務":{"reachable":"接続をたどって、from から to に届くかを調べる（循環の検査に使う）"},
  //  "処理":["from を起点に、接続の先を幅優先で広げる","to に届けば true を返す","届く先が尽きれば false を返す"],
  //  "引数":{"edges":"接続の一覧（[from, to] の配列）","from":"起点の節の id","to":"目的の節の id"},
  //  "戻り値":"届く時は true、届かない時は false",
  //  "副作用":"なし",
  //  "エラー":"例外は投げない",
  //  "補足":"直列の鎖を前提に、既に通った節は二度たどらない"}
  function reachable(edges, from, to) {
    var queue = [from];
    var seen = {};
    seen[from] = true;
    while (queue.length > 0) {
      var current = queue.shift();
      if (current === to) { return true; }
      edges.forEach(function (edge) {
        if (edge[0] === current && !seen[edge[1]]) {
          seen[edge[1]] = true;
          queue.push(edge[1]);
        }
      });
    }
    return false;
  }

  // {"責務":{"addNode":"種類を指定して、既定の params を持つ新しい節を graph に加えた新しい graph を返す"},
  //  "処理":["種類が embed・block・head のいずれかか確かめる","未使用の id を作る","既定の params を持つ節を末尾に加えた複製を返す"],
  //  "引数":{"graph":"DSL の辞書（format・version・nodes・edges を持つ）","kind":"節の種類（embed・block・head のいずれか）"},
  //  "戻り値":"節を加えた新しい DSL の辞書（入力は変わらない）",
  //  "副作用":"なし（入力の graph は変更しない）",
  //  "エラー":"種類が未知の時は「節の種類が未知です」を含む Error を投げる"}
  function addNode(graph, kind) {
    if (KINDS.indexOf(kind) < 0) {
      throw new Error("節の種類が未知です: " + String(kind));
    }
    var next = cloneJson(graph);
    next.nodes.push({
      id: nextNodeId(graph, kind),
      type: kind,
      params: cloneJson(DEFAULT_PARAMS[kind])
    });
    return next;
  }

  // {"責務":{"connect":"fromId から toId へ接続を加えた新しい graph を返す。循環と未知の id は拒否する"},
  //  "処理":["両端の id が graph にあるか確かめる","自分自身への接続と、to から from に届く接続（循環）を拒否する","同じ接続が既にあれば変えずに複製を返す","無ければ [fromId, toId] を末尾に加えた複製を返す"],
  //  "引数":{"graph":"DSL の辞書","fromId":"接続の元の節の id","toId":"接続の先の節の id"},
  //  "戻り値":"接続を加えた新しい DSL の辞書（入力は変わらない）",
  //  "副作用":"なし（入力の graph は変更しない）",
  //  "エラー":"未知の id は「節が見つかりません」、循環は「循環になるため接続できません」を含む Error を投げる"}
  function connect(graph, fromId, toId) {
    requireNode(graph, fromId);
    requireNode(graph, toId);
    if (fromId === toId || reachable(graph.edges, toId, fromId)) {
      throw new Error("循環になるため接続できません: " + fromId + " → " + toId);
    }
    var next = cloneJson(graph);
    var exists = next.edges.some(function (edge) {
      return edge[0] === fromId && edge[1] === toId;
    });
    if (!exists) { next.edges.push([fromId, toId]); }
    return next;
  }

  // {"責務":{"removeNode":"指定の id の節と、その節に繋がる接続を取り除いた新しい graph を返す"},
  //  "処理":["id の節が無ければ例外にする","nodes から id の節を除いた複製を作る","id を端点に持つ接続を全て除く"],
  //  "引数":{"graph":"DSL の辞書","id":"取り除く節の id"},
  //  "戻り値":"節と接続を取り除いた新しい DSL の辞書（入力は変わらない）",
  //  "副作用":"なし（入力の graph は変更しない）",
  //  "エラー":"id の節が無い時は「節が見つかりません」を含む Error を投げる",
  //  "補足":"接続は節の削除に合わせて消えるので、端点が欠けた接続は残らない"}
  function removeNode(graph, id) {
    requireNode(graph, id);
    var next = cloneJson(graph);
    next.nodes = next.nodes.filter(function (node) { return node.id !== id; });
    next.edges = next.edges.filter(function (edge) {
      return edge[0] !== id && edge[1] !== id;
    });
    return next;
  }

  // {"責務":{"toDsl":"graph を、node_graph_compile.compile_graph が受け取る DSL（JSON の辞書）として複製する"},
  //  "処理":["format と version を既定値で揃える","nodes と edges を複製して、format・version・nodes・edges の辞書を返す"],
  //  "引数":{"graph":"DSL の辞書（nodes・edges を持つ）"},
  //  "戻り値":"サーバーへ送る DSL の辞書（JSON.stringify で送れる）",
  //  "副作用":"なし",
  //  "エラー":"例外は投げない（形の検査は fromDsl と compile_graph で行う）"}
  function toDsl(graph) {
    return {
      format: GRAPH_FORMAT,
      version: GRAPH_VERSION,
      nodes: cloneJson(graph.nodes),
      edges: cloneJson(graph.edges)
    };
  }

  // {"責務":{"fromDsl":"JSON（文字列または辞書）の DSL を読み、画面で編集する graph に変換する"},
  //  "処理":["文字列なら JSON として読む","format が想定の形式か確かめる","nodes と edges が配列か確かめる","version を既定値で揃えた複製を返す"],
  //  "引数":{"json":"DSL の JSON 文字列、または DSL の辞書"},
  //  "戻り値":"DSL の辞書（toDsl の結果と同じ形）。toDsl(fromDsl(x)) は x と同じ内容になる",
  //  "副作用":"なし（入力は変更しない）",
  //  "エラー":"JSON として読めない・形式が違う・nodes か edges が配列でない時は日本語の Error を投げる"}
  function fromDsl(json) {
    var source = json;
    if (typeof json === "string") {
      try {
        source = JSON.parse(json);
      } catch (e) {
        throw new Error("JSON として読めません: " + e.message);
      }
    }
    if (source === null || typeof source !== "object" || Array.isArray(source)) {
      throw new Error("DSL は JSON の辞書である必要があります");
    }
    if (source.format !== GRAPH_FORMAT) {
      throw new Error("DSL の format は " + GRAPH_FORMAT + " である必要があります");
    }
    if (!Array.isArray(source.nodes)) {
      throw new Error("nodes は配列である必要があります");
    }
    if (!Array.isArray(source.edges)) {
      throw new Error("edges は配列である必要があります");
    }
    return {
      format: GRAPH_FORMAT,
      version: source.version === undefined ? GRAPH_VERSION : source.version,
      nodes: cloneJson(source.nodes),
      edges: cloneJson(source.edges)
    };
  }

  // {"責務":{"renameNode":"節の id を変えた新しい graph を返す。接続の端点も新しい id に付け替える"},
  //  "処理":["oldId の節が有るか確かめる","newId が空でないか確かめる","newId が別の節の id と重ならないか確かめる","nodes の id と edges の端点を newId に置き換えた複製を返す"],
  //  "引数":{"graph":"DSL の辞書（nodes・edges を持つ）","oldId":"変える節の現在の id","newId":"新しい id の文字列"},
  //  "戻り値":"id を変えた新しい DSL の辞書（入力は変わらない）",
  //  "副作用":"なし（入力の graph は変更しない）",
  //  "エラー":"oldId が無い時は「節が見つかりません」、newId が空の時は「節の id は空にできません」、重複の時は「節の id が重複しています」を含む Error を投げる",
  //  "補足":"newId が oldId と同じ時は、変えずに複製を返す"}
  function renameNode(graph, oldId, newId) {
    requireNode(graph, oldId);
    if (typeof newId !== "string" || newId.trim() === "") {
      throw new Error("節の id は空にできません");
    }
    if (newId !== oldId && hasNode(graph, newId)) {
      throw new Error("節の id が重複しています: " + newId);
    }
    var next = cloneJson(graph);
    next.nodes.forEach(function (node) {
      if (node.id === oldId) { node.id = newId; }
    });
    next.edges.forEach(function (edge) {
      if (edge[0] === oldId) { edge[0] = newId; }
      if (edge[1] === oldId) { edge[1] = newId; }
    });
    return next;
  }

  // {"責務":{"setNodeParam":"節の params の一つの値を書き換えた新しい graph を返す"},
  //  "処理":["id の節が有るか確かめる","複製の節の params に key を value で設定する","params が無い節には空の辞書を作ってから設定する"],
  //  "引数":{"graph":"DSL の辞書","id":"値を変える節の id","key":"params の鍵の名前","value":"JSON として表せる新しい値"},
  //  "戻り値":"パラメータを変えた新しい DSL の辞書（入力は変わらない）",
  //  "副作用":"なし（入力の graph は変更しない）",
  //  "エラー":"id の節が無い時は「節が見つかりません」を含む Error を投げる。key が空の時は「パラメータ名は空にできません」を投げる"}
  function setNodeParam(graph, id, key, value) {
    requireNode(graph, id);
    if (typeof key !== "string" || key === "") {
      throw new Error("パラメータ名は空にできません");
    }
    var next = cloneJson(graph);
    next.nodes.forEach(function (node) {
      if (node.id !== id) { return; }
      if (node.params === undefined || node.params === null) { node.params = {}; }
      node.params[key] = cloneJson(value);
    });
    return next;
  }

  // {"責務":{"findCycle":"接続をたどって循環を一つ見つけ、その節の id の並びを返す"},
  //  "処理":["節を順に起点として深さ優先で進む","今の経路上に戻ってきた節があれば、その節から先頭までを循環として返す","循環が無ければ空の配列を返す"],
  //  "引数":{"graph":"DSL の辞書（nodes・edges を持つ）"},
  //  "戻り値":"循環に含まれる節の id の配列（循環の順）。循環が無い時は []",
  //  "副作用":"なし（入力の graph は変更しない）",
  //  "エラー":"例外は投げない",
  //  "補足":"閉じる節は並びに重ねない（a → b → a の循環は [\"a\", \"b\"]）。自分自身への接続は [\"a\"]"}
  function findCycle(graph) {
    var adjacency = {};
    graph.nodes.forEach(function (node) { adjacency[node.id] = []; });
    graph.edges.forEach(function (edge) {
      if (!adjacency[edge[0]]) { adjacency[edge[0]] = []; }
      adjacency[edge[0]].push(edge[1]);
    });
    var done = {};
    var path = [];
    var onPath = {};

    // {"責務":{"visit":"一つの節から深さ優先で進み、循環を見つけたら返す"},"処理":["経路に節を積み、先の節を順にたどる","経路上の節に戻れば、その節から経路の末尾までを返す","行き止まりの節は done にして経路から外す"],"引数":{"id":"今いる節の id"},"戻り値":"循環の id の配列、無ければ null","副作用":"path・onPath・done を更新する","エラー":"例外は投げない"}
    function visit(id) {
      if (onPath[id]) {
        return path.slice(path.indexOf(id));
      }
      if (done[id]) { return null; }
      onPath[id] = true;
      path.push(id);
      var targets = adjacency[id] || [];
      for (var i = 0; i < targets.length; i += 1) {
        var found = visit(targets[i]);
        if (found) { return found; }
      }
      path.pop();
      onPath[id] = false;
      done[id] = true;
      return null;
    }

    for (var j = 0; j < graph.nodes.length; j += 1) {
      var cycle = visit(graph.nodes[j].id);
      if (cycle) { return cycle; }
    }
    return [];
  }

  // 入力の種類ごとに、必須の入力（接続の先になる節）があるかを表す。embed は入力を持たない。
  var REQUIRED_INPUT = { embed: false, block: true, head: true };

  // {"責務":{"unconnectedInputs":"必須の入力があるのに、どの接続も先になっていない節の id を集める"},
  //  "処理":["nodes を順に見て、種類が必須の入力を持つかを REQUIRED_INPUT で調べる","edges の先（2 番目）に id があるかを調べる","必須で先の接続が無い節の id を nodes の順に返す"],
  //  "引数":{"graph":"DSL の辞書（nodes・edges を持つ）"},
  //  "戻り値":"入力が繋がっていない節の id の配列（nodes の順）。全て繋がっていれば []",
  //  "副作用":"なし（入力の graph は変更しない）",
  //  "エラー":"例外は投げない",
  //  "補足":"DSL の接続は [from, to] のみで端子の名前を持たないため、入力の有無は節の種類だけで決める"}
  function unconnectedInputs(graph) {
    var fed = {};
    graph.edges.forEach(function (edge) { fed[edge[1]] = true; });
    return graph.nodes
      .filter(function (node) {
        return REQUIRED_INPUT[node.type] === true && !fed[node.id];
      })
      .map(function (node) { return node.id; });
  }

  var api = {
    addNode: addNode,
    connect: connect,
    removeNode: removeNode,
    renameNode: renameNode,
    setNodeParam: setNodeParam,
    findCycle: findCycle,
    unconnectedInputs: unconnectedInputs,
    toDsl: toDsl,
    fromDsl: fromDsl,
    KINDS: KINDS.slice()
  };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.graphEditor = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
