// ノードグラフ編集の純粋な関数（gui/learn/graph_editor.js）の試験。
// 確かめること: 節の追加、正しい接続、循環の拒否、未知の id の拒否、節の削除で接続も消えること、DSL の往復で同じ内容になること、入力を変えないこと。
// 実行: node tools/gui/test_graph_editor.js  成功時は「OK <件数>件」を出す。失敗時は内容を出して終了コード 1。
'use strict';
const path = require('path');
const assert = require('assert');

const G = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'graph_editor.js'));

// 空の DSL を作る（画面で最初に開いた時の状態に相当）
// {"責務":{"emptyGraph":"節と接続が無い DSL の辞書を作る"},"処理":["format・version と空の nodes・edges を返す"],"引数":{},"戻り値":"空の DSL の辞書","副作用":"なし","エラー":"例外は投げない"}
function emptyGraph() {
  return { format: 'text-eater.graph', version: 1, nodes: [], edges: [] };
}

// 入力を変えないことを確かめるため、呼ぶ前後の JSON 文字列を比べる
// {"責務":{"snapshot":"辞書の現在の内容を文字列にして、変更の有無を比べられるようにする"},"処理":["JSON.stringify の結果を返す"],"引数":{"value":"任意の JSON の値"},"戻り値":"JSON の文字列","副作用":"なし","エラー":"例外は投げない"}
function snapshot(value) {
  return JSON.stringify(value);
}

// 直列の鎖（embed → block → head）を作る。addNode と connect を組み合わせた典型例。
// {"責務":{"chainGraph":"embed・block・head を直列につないだ DSL を作る"},"処理":["空の DSL に 3 つの節を追加する","embed → block → head の順に接続する"],"引数":{},"戻り値":"直列の DSL の辞書","副作用":"なし","エラー":"追加や接続が失敗した時は例外を上げる"}
function chainGraph() {
  let g = emptyGraph();
  g = G.addNode(g, 'embed');
  g = G.addNode(g, 'block');
  g = G.addNode(g, 'head');
  g = G.connect(g, 'embed1', 'block1');
  g = G.connect(g, 'block1', 'head1');
  return g;
}

// 各ケースを順に実行し、失敗したら例外を投げる
// {"責務":{"cases":"試験の名前と検査の関数の組を並べる"},"処理":["各ケースを順に実行し、失敗したら例外を投げる"],"引数":{},"戻り値":"なし","エラー":"失敗したケースの例外をそのまま上げる"}
const cases = [
  {
    name: '節の追加で種類と既定の params が入る',
    run() {
      const g = G.addNode(emptyGraph(), 'block');
      assert.strictEqual(g.nodes.length, 1);
      assert.strictEqual(g.nodes[0].type, 'block');
      assert.strictEqual(g.nodes[0].id, 'block1');
      assert.strictEqual(g.nodes[0].params.arch, 'transformer');
      assert.strictEqual(g.nodes[0].params.dim, 64);
    },
  },
  {
    name: '同じ種類を続けて追加すると id が重ならない',
    run() {
      let g = G.addNode(emptyGraph(), 'block');
      g = G.addNode(g, 'block');
      assert.deepStrictEqual(g.nodes.map((n) => n.id), ['block1', 'block2']);
    },
  },
  {
    name: '未知の種類の追加は日本語の例外',
    run() {
      assert.throws(() => G.addNode(emptyGraph(), 'lstm'), /節の種類が未知です/);
    },
  },
  {
    name: '正しい接続は接続の一覧に加わる',
    run() {
      const g = chainGraph();
      assert.deepStrictEqual(g.edges, [['embed1', 'block1'], ['block1', 'head1']]);
    },
  },
  {
    name: '循環（後ろから前への接続）は日本語で拒否する',
    run() {
      const g = chainGraph();
      assert.throws(() => G.connect(g, 'head1', 'embed1'), /循環になるため接続できません/);
    },
  },
  {
    name: '自分自身への接続は循環として拒否する',
    run() {
      const g = G.addNode(emptyGraph(), 'block');
      assert.throws(() => G.connect(g, 'block1', 'block1'), /循環になるため接続できません/);
    },
  },
  {
    name: '未知の id の接続は日本語で拒否する',
    run() {
      const g = G.addNode(emptyGraph(), 'block');
      assert.throws(() => G.connect(g, 'block1', 'nope'), /節が見つかりません: nope/);
      assert.throws(() => G.connect(g, 'nope', 'block1'), /節が見つかりません: nope/);
    },
  },
  {
    name: '節の削除で、その節に繋がる接続も消える',
    run() {
      const g = G.removeNode(chainGraph(), 'block1');
      assert.deepStrictEqual(g.nodes.map((n) => n.id), ['embed1', 'head1']);
      assert.deepStrictEqual(g.edges, []);
    },
  },
  {
    name: '未知の id の削除は日本語で拒否する',
    run() {
      assert.throws(() => G.removeNode(chainGraph(), 'zzz'), /節が見つかりません: zzz/);
    },
  },
  {
    name: 'DSL の往復（toDsl → fromDsl）で内容が同じになる',
    run() {
      const g = chainGraph();
      const dsl = G.toDsl(g);
      assert.strictEqual(dsl.format, 'text-eater.graph');
      assert.strictEqual(dsl.version, 1);
      assert.deepStrictEqual(G.fromDsl(dsl), g);
      assert.deepStrictEqual(G.fromDsl(JSON.stringify(dsl)), g);
    },
  },
  {
    name: 'DSL の読み込みは形の違う入力を日本語で拒否する',
    run() {
      assert.throws(() => G.fromDsl('{not json'), /JSON として読めません/);
      assert.throws(() => G.fromDsl({ format: 'other', nodes: [], edges: [] }), /format は text-eater.graph/);
      assert.throws(() => G.fromDsl({ format: 'text-eater.graph', nodes: {}, edges: [] }), /nodes は配列/);
    },
  },
  {
    name: '入力の graph は変更されない（追加・接続・削除・変換）',
    run() {
      const g = chainGraph();
      const before = snapshot(g);
      G.addNode(g, 'head');
      G.connect(g, 'embed1', 'head1');
      G.removeNode(g, 'block1');
      G.toDsl(g);
      assert.strictEqual(snapshot(g), before);
    },
  },
  {
    name: '戻り値は入力と参照を共有しない',
    run() {
      const g = chainGraph();
      const dsl = G.toDsl(g);
      dsl.nodes[0].params.dim = 999;
      dsl.edges.push(['x', 'y']);
      assert.strictEqual(g.nodes[0].params.dim, 64);
      assert.strictEqual(g.edges.length, 2);
    },
  },
  {
    name: '節の改名で id と接続の端点が新しい id に付け替わる',
    run() {
      const g = G.renameNode(chainGraph(), 'block1', 'mid');
      assert.deepStrictEqual(g.nodes.map((n) => n.id), ['embed1', 'mid', 'head1']);
      assert.deepStrictEqual(g.edges, [['embed1', 'mid'], ['mid', 'head1']]);
    },
  },
  {
    name: '節の改名で、同じ id への改名は変えずに返す',
    run() {
      const g = chainGraph();
      assert.deepStrictEqual(G.renameNode(g, 'block1', 'block1'), g);
    },
  },
  {
    name: '節の改名は重複する id を日本語で拒否する',
    run() {
      assert.throws(() => G.renameNode(chainGraph(), 'block1', 'head1'), /節の id が重複しています: head1/);
    },
  },
  {
    name: '節の改名は空の id と未知の節を日本語で拒否する',
    run() {
      assert.throws(() => G.renameNode(chainGraph(), 'block1', '  '), /節の id は空にできません/);
      assert.throws(() => G.renameNode(chainGraph(), 'zzz', 'new'), /節が見つかりません: zzz/);
    },
  },
  {
    name: '改名の前後で入力の graph は変わらない',
    run() {
      const g = chainGraph();
      const before = snapshot(g);
      G.renameNode(g, 'embed1', 'src');
      assert.strictEqual(snapshot(g), before);
    },
  },
  {
    name: 'パラメータの変更で、その節の値だけが書き換わる',
    run() {
      const g = G.setNodeParam(chainGraph(), 'block1', 'dim', 128);
      assert.strictEqual(g.nodes[1].params.dim, 128);
      assert.strictEqual(g.nodes[1].params.arch, 'transformer');
      assert.strictEqual(g.nodes[0].params.dim, 64);
    },
  },
  {
    name: 'パラメータの変更は未知の節を日本語で拒否する',
    run() {
      assert.throws(() => G.setNodeParam(chainGraph(), 'zzz', 'dim', 1), /節が見つかりません: zzz/);
    },
  },
  {
    name: 'パラメータの変更は空の鍵を日本語で拒否する',
    run() {
      assert.throws(() => G.setNodeParam(chainGraph(), 'block1', '', 1), /パラメータ名は空にできません/);
    },
  },
  {
    name: 'パラメータの変更は入力の graph を変えず、値を共有しない',
    run() {
      const g = chainGraph();
      const before = snapshot(g);
      const next = G.setNodeParam(g, 'block1', 'opts', { a: 1 });
      assert.strictEqual(snapshot(g), before);
      next.nodes[1].params.opts.a = 2;
      assert.strictEqual(next.nodes[1].params.opts.a, 2);
    },
  },
  {
    name: '直列の鎖には循環が無いので空の配列を返す',
    run() {
      assert.deepStrictEqual(G.findCycle(chainGraph()), []);
      assert.deepStrictEqual(G.findCycle(emptyGraph()), []);
    },
  },
  {
    name: '循環を含む辺の並びから、循環の節の id を返す',
    run() {
      const g = {
        format: 'text-eater.graph',
        version: 1,
        nodes: [
          { id: 'a', type: 'block', params: {} },
          { id: 'b', type: 'block', params: {} },
          { id: 'c', type: 'block', params: {} },
        ],
        edges: [['a', 'b'], ['b', 'c'], ['c', 'b']],
      };
      assert.deepStrictEqual(G.findCycle(g), ['b', 'c']);
    },
  },
  {
    name: '自分自身への辺は長さ 1 の循環として返す',
    run() {
      const g = { format: 'text-eater.graph', version: 1, nodes: [{ id: 'a', type: 'block', params: {} }], edges: [['a', 'a']] };
      assert.deepStrictEqual(G.findCycle(g), ['a']);
    },
  },
  {
    name: '入力の不足は必須の入力を持つ節（block・head）だけ返す',
    run() {
      const g = G.addNode(G.addNode(G.addNode(emptyGraph(), 'embed'), 'block'), 'head');
      assert.deepStrictEqual(G.unconnectedInputs(g), ['block1', 'head1']);
      assert.deepStrictEqual(G.unconnectedInputs(chainGraph()), []);
    },
  },
  {
    name: '入力の不足は一部だけ繋がった時、繋がっていない節の id を返す',
    run() {
      let g = G.addNode(emptyGraph(), 'embed');
      g = G.addNode(g, 'block');
      g = G.addNode(g, 'head');
      g = G.connect(g, 'embed1', 'block1');
      assert.deepStrictEqual(G.unconnectedInputs(g), ['head1']);
    },
  },
];

let passed = 0;
for (const c of cases) {
  try {
    c.run();
    passed += 1;
  } catch (e) {
    console.error('NG ' + c.name);
    console.error(e && e.message ? e.message : e);
    process.exit(1);
  }
}
console.log('OK ' + passed + '件');
