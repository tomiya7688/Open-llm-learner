// 画面での DSL 編集（N204）の試験。graph_panel.js の applyDslText と graph_editor.js の addNode を確かめる。
// 確かめること: DSL の適用の成功（節と接続が入ること）、適用の失敗（JSON の誤り・端点の欠落・循環・id の重複で graph が変わらないこと）、節の追加（既知の種類は増え、未知の種類は失敗すること）。
// 実行: node tools/gui/test_graph_dsl_screen.js  成功時は「OK <件数>件」を出す。失敗時は内容を出して終了コード 1。
'use strict';
const path = require('path');
const assert = require('assert');

const G = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'graph_editor.js'));
const P = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'graph_panel.js'));

// 空の DSL を作る（画面で最初に開いた時の状態に相当）
// {"責務":{"emptyGraph":"節と接続が無い DSL の辞書を作る"},"処理":["format・version と空の nodes・edges を返す"],"引数":{},"戻り値":"空の DSL の辞書","副作用":"なし","エラー":"例外は投げない"}
function emptyGraph() {
  return { format: 'text-eater.graph', version: 1, nodes: [], edges: [] };
}

// 辞書の現在の内容を文字列にして、変更の有無を比べる
// {"責務":{"snapshot":"辞書の現在の内容を文字列にして、変更の有無を比べられるようにする"},"処理":["JSON.stringify の結果を返す"],"引数":{"value":"任意の JSON の値"},"戻り値":"JSON の文字列","副作用":"なし","エラー":"例外は投げない"}
function snapshot(value) {
  return JSON.stringify(value);
}

// embed → block → head の直列の DSL を、画面の操作（addNode・connect）と同じ手順で作る
// {"責務":{"chainGraph":"embed・block・head を直列につないだ DSL を作る"},"処理":["空の DSL に 3 つの節を追加する","embed → block → head の順に接続する"],"引数":{},"戻り値":"直列の DSL の辞書","副作用":"なし","エラー":"追加や接続が失敗した時は例外を上げる"}
function chainGraph() {
  let g = G.addNode(emptyGraph(), 'embed');
  g = G.addNode(g, 'block');
  g = G.addNode(g, 'head');
  const [a, b, c] = g.nodes.map((n) => n.id);
  g = G.connect(g, a, b);
  g = G.connect(g, b, c);
  return g;
}

let count = 0;
const failures = [];

// 一件の試験を実行し、失敗を集める
// {"責務":{"check":"一件の試験を実行し、成功なら件数を数え、失敗なら名前と理由を集める"},"処理":["関数を実行する","例外が出ればその文言を失敗の一覧に入れる"],"引数":{"name":"試験の名前","fn":"確かめる関数"},"戻り値":"なし","副作用":"count と failures を更新する","エラー":"例外は外へ上げず、失敗として扱う"}
function check(name, fn) {
  try {
    fn();
    count += 1;
  } catch (e) {
    failures.push(name + ': ' + (e && e.message ? e.message : e));
  }
}

// 適用の成功: DSL の文字列を読むと、節と接続が画面の graph に入る
check('適用の成功で節と接続が入る', () => {
  const text = JSON.stringify(G.toDsl(chainGraph()), null, 2);
  const current = emptyGraph();
  const res = P.applyDslText(current, text);
  assert.strictEqual(res.ok, true);
  assert.strictEqual(res.error, null);
  assert.strictEqual(res.graph.nodes.length, 3);
  assert.strictEqual(res.graph.edges.length, 2);
  assert.strictEqual(snapshot(current), snapshot(emptyGraph()), '入力は変わらない');
});

// 適用の成功: 直す前の graph と適用後の graph が DSL の往復で同じ内容になる
check('適用の成功で DSL の往復が同じ内容になる', () => {
  const g = chainGraph();
  const res = P.applyDslText(emptyGraph(), JSON.stringify(G.toDsl(g)));
  assert.strictEqual(res.ok, true);
  assert.strictEqual(snapshot(G.toDsl(res.graph)), snapshot(G.toDsl(g)));
});

// 適用の失敗（JSON の誤り）: 日本語の理由が出て、graph は変わらない
check('JSON の誤りでは graph が変わらない', () => {
  const current = chainGraph();
  const before = snapshot(current);
  const res = P.applyDslText(current, '{"format": ');
  assert.strictEqual(res.ok, false);
  assert.ok(/JSON/.test(res.error), '理由に JSON が含まれる: ' + res.error);
  assert.strictEqual(res.graph, current, '失敗時は同じ graph を返す');
  assert.strictEqual(snapshot(current), before);
});

// 適用の失敗（接続の端点が無い）: graph は変わらない
check('端点の欠落では graph が変わらない', () => {
  const current = chainGraph();
  const before = snapshot(current);
  const bad = G.toDsl(current);
  bad.edges.push(['b1', 'nowhere']);
  const res = P.applyDslText(current, JSON.stringify(bad));
  assert.strictEqual(res.ok, false);
  assert.ok(/節にありません/.test(res.error), res.error);
  assert.strictEqual(snapshot(current), before);
});

// 適用の失敗（循環）: graph は変わらない
check('循環では graph が変わらない', () => {
  const current = chainGraph();
  const before = snapshot(current);
  const bad = G.toDsl(current);
  const [a, , c] = bad.nodes.map((n) => n.id);
  bad.edges.push([c, a]);
  const res = P.applyDslText(current, JSON.stringify(bad));
  assert.strictEqual(res.ok, false);
  assert.ok(/循環/.test(res.error), res.error);
  assert.strictEqual(snapshot(current), before);
});

// 適用の失敗（節の id の重複）: graph は変わらない
check('節の id が重複すると graph が変わらない', () => {
  const current = chainGraph();
  const before = snapshot(current);
  const bad = { format: 'text-eater.graph', version: 1, nodes: [{ id: 'x', type: 'embed', params: {} }, { id: 'x', type: 'head', params: {} }], edges: [] };
  const res = P.applyDslText(current, JSON.stringify(bad));
  assert.strictEqual(res.ok, false);
  assert.ok(/重複/.test(res.error), res.error);
  assert.strictEqual(snapshot(current), before);
});

// 節の追加: 既知の種類は一件増え、既定の params を持つ
check('既知の種類の節を追加できる', () => {
  for (const kind of G.KINDS) {
    const before = emptyGraph();
    const after = G.addNode(before, kind);
    assert.strictEqual(after.nodes.length, 1, kind);
    assert.strictEqual(after.nodes[0].type, kind);
    assert.strictEqual(before.nodes.length, 0, '入力は変わらない: ' + kind);
  }
});

// 節の追加の失敗: 未知の種類は例外になり、graph は変わらない（画面では一覧の先頭に理由を出す）
check('未知の種類の節の追加は失敗する', () => {
  const current = emptyGraph();
  const before = snapshot(current);
  assert.throws(() => G.addNode(current, 'no-such-kind'), /節の種類が未知です/);
  assert.strictEqual(snapshot(current), before);
});

if (failures.length > 0) {
  console.error('NG ' + failures.length + '件');
  failures.forEach((f) => console.error('  - ' + f));
  process.exit(1);
}
console.log('OK ' + count + '件');
