// ノードグラフの編集欄の要約（gui/learn/graph_panel.js の graphPanelText）の試験。
// 確かめること: 空のグラフの案内、循環の表示、入力が繋がっていない節の表示、節の id 変更（renameNode）が要約に出ること、要約が入力を変えないこと。
// 実行: node tools/gui/test_graph_panel.js  成功時は「OK <件数>件」を出す。失敗時は内容を出して終了コード 1。
'use strict';
const fs = require('fs');
const path = require('path');
const assert = require('assert');

const G = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'graph_editor.js'));
const P = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'graph_panel.js'));

// 空の DSL を作る（画面で最初に開いた時の状態に相当）
// {"責務":{"emptyGraph":"節と接続が無い DSL の辞書を作る"},"処理":["format・version と空の nodes・edges を返す"],"引数":{},"戻り値":"空の DSL の辞書","副作用":"なし","エラー":"例外は投げない"}
function emptyGraph() {
  return { format: 'text-eater.graph', version: 1, nodes: [], edges: [] };
}

// 直列の鎖（embed → block → head）を作る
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
    name: '空のグラフは案内と件数 0 を出し、循環と未接続は出さない',
    run() {
      const lines = P.graphPanelText(emptyGraph());
      assert.ok(lines.includes('節がまだありません。ノードを追加してください。'));
      assert.ok(lines.includes('節 0 件・接続 0 件'));
      assert.ok(lines.includes('循環はありません'));
      assert.ok(lines.includes('入力の不足はありません'));
      assert.strictEqual(lines.some((l) => l.startsWith('節: ')), false);
    },
  },
  {
    name: '循環がある時は経路を「循環があります」の行に出す',
    run() {
      // connect は循環を拒否するため、循環を含む DSL を直接作って要約だけを確かめる
      const g = { format: 'text-eater.graph', version: 1,
        nodes: [{ id: 'a', type: 'block', params: {} }, { id: 'b', type: 'block', params: {} }],
        edges: [['a', 'b'], ['b', 'a']] };
      const lines = P.graphPanelText(g);
      assert.ok(lines.includes('循環があります: a → b → a'), lines.join('\n'));
      assert.ok(!lines.includes('循環はありません'));
    },
  },
  {
    name: '入力が繋がっていない節は id を一覧にして出す',
    run() {
      let g = G.addNode(emptyGraph(), 'embed');
      g = G.addNode(g, 'block');
      g = G.addNode(g, 'head');
      g = G.connect(g, 'embed1', 'block1');
      const lines = P.graphPanelText(g);
      assert.ok(lines.includes('入力が繋がっていない節: head1'), lines.join('\n'));
      assert.ok(lines.includes('節: block1（block）'));
      assert.ok(lines.includes('節 3 件・接続 1 件'));
    },
  },
  {
    name: '節の id 変更（renameNode）が要約の節と接続の表示に反映される',
    run() {
      const renamed = G.renameNode(chainGraph(), 'block1', 'mid');
      const lines = P.graphPanelText(renamed);
      assert.ok(lines.includes('節: mid（block）'), lines.join('\n'));
      assert.ok(!lines.some((l) => l.includes('block1')), '古い id が残っている');
      assert.ok(lines.includes('循環はありません'));
      assert.ok(lines.includes('入力の不足はありません'));
    },
  },
  {
    name: '画面のグラフ節は graph-editor-section の一つだけで、重複する「グラフの編集」欄（gp-）は無い',
    run() {
      // 画面の HTML を文字列として読み、節の id を確かめる（DOM は作らない）
      // {"責務":{"graphSectionIds":"index.html に graph-editor-section が一つだけあり、gp- と graph-edit-section が無いことを確かめる"},"処理":["index.html を読む","graph-editor-section の出現が 1 回であることを確かめる","graph-edit-section と id=\"gp-\" が無いことを確かめる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"違えば assert が例外を上げる"}
      const html = fs.readFileSync(path.join(__dirname, '..', '..', 'gui', 'learn', 'index.html'), 'utf8');
      assert.strictEqual(html.split('id="graph-editor-section"').length - 1, 1);
      assert.strictEqual(html.indexOf('graph-edit-section'), -1, '重複する節が残っている');
      assert.strictEqual(html.indexOf('id="gp-'), -1, '重複する欄（gp-）が残っている');
    },
  },
  {
    name: '要約は入力の graph を変えない',
    run() {
      const g = chainGraph();
      const before = JSON.stringify(g);
      P.graphPanelText(g);
      assert.strictEqual(JSON.stringify(g), before);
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
