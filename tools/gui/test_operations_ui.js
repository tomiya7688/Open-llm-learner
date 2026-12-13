// 学習画面の操作（U1201・U1202）の試験。gui/learn/operations.js の純粋な部品を確かめる（通信と画面は使わない）。
// 確かめること: (a) 比較の要求は二つの成果物の場所を両方含む、(b) 損失の推移の点は EVENT 行の損失の数だけできる、
// (c) 追加学習の要求は成果物の場所を含み、学習の設定を変えない、(d) 経過時間の表示は秒を分と秒に直す。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const ops = require('../../gui/learn/operations.js');

test('(a) 比較の要求は二つの成果物の場所を両方含む', () => {
  const chk = ops.validateCompare({ a: ' ./models/a ', b: './models/b', dataset: './data/valid.txt', device: 'cpu' });
  assert.strictEqual(chk.ok, true);
  assert.strictEqual(chk.reqs.length, 2);
  assert.strictEqual(chk.reqs[0].model_dir, './models/a');
  assert.strictEqual(chk.reqs[1].model_dir, './models/b');
  // 両方とも同じ評価集合と device で、既存の評価の op を使う
  assert.deepStrictEqual(chk.reqs.map((r) => r.dataset), ['./data/valid.txt', './data/valid.txt']);
  assert.strictEqual(ops.COMPARE_OP, 'evaluate');
  // 同じ成果物や空の場所は送らない
  assert.strictEqual(ops.validateCompare({ a: './m', b: './m', dataset: 'd', device: 'auto' }).ok, false);
  assert.strictEqual(ops.validateCompare({ a: './m', b: '', dataset: 'd', device: 'auto' }).ok, false);
  assert.strictEqual(ops.validateCompare({ a: './m', b: './n', dataset: 'd', device: 'gpu' }).ok, false);
});

test('(b) 損失の推移の点は EVENT 行の損失の数だけできる', () => {
  const events = [
    { name: 'model', data: { arch: 'transformer' } },
    { name: 'progress', data: { step: 1, steps: 10, loss: 3.5 } },
    { name: 'progress', data: { step: 2, steps: 10, loss: 3.1 } },
    { name: 'warning', data: { message: 'x' } },
    { name: 'progress', data: { step: 3, steps: 10, loss: 'nan' } },
    { name: 'progress', data: { step: 4, steps: 10, loss: 2.7 } },
  ];
  const points = ops.lossPoints(events);
  const withLoss = events.filter((e) => e.data && typeof e.data.loss === 'number').length;
  assert.strictEqual(points.length, withLoss);
  assert.deepStrictEqual(points.map((p) => p.loss), [3.5, 3.1, 2.7]);
  assert.strictEqual(ops.lossPoints([]).length, 0);
  // 折れ線は点の数と同じだけの座標を持つ（一点でも描ける）
  const line = ops.lossPolyline(points, 300, 120, 8);
  assert.strictEqual(line.split(' ').length, points.length);
  assert.strictEqual(ops.lossPolyline([], 300, 120, 8), '');
});

test('(c) 追加学習の要求は成果物の場所を含み、学習の設定を変えない', () => {
  const trainReq = { dataset: './data/train.txt', out_dir: './models/next', arch: 'transformer', steps: 200, batch_size: 16, lr: 0.003, seed: 0, valid_fraction: 0.1, d_model: 64, n_layer: 2, n_head: 4, context: 64, device: 'cpu', precision: 'fp32' };
  const built = ops.buildContinueRequest(trainReq, './models/base');
  assert.strictEqual(built.ok, true);
  assert.strictEqual(built.op, 'train');
  assert.strictEqual(built.req.init_model_dir, './models/base');
  // 学習の設定（追加の一項目を除く）は元の要求と同じ値のまま
  const { init_model_dir, ...rest } = built.req;
  assert.deepStrictEqual(rest, trainReq);
  // 元の成果物と同じ出力先、または空の元は送らない
  assert.strictEqual(ops.buildContinueRequest({ ...trainReq, out_dir: './models/base' }, './models/base').ok, false);
  assert.strictEqual(ops.buildContinueRequest(trainReq, '').ok, false);
});

test('(d) 経過時間の表示は秒を分と秒に直す', () => {
  assert.strictEqual(ops.formatElapsed(0), '0秒');
  assert.strictEqual(ops.formatElapsed(45), '45秒');
  assert.strictEqual(ops.formatElapsed(125), '2分5秒');
  assert.strictEqual(ops.formatElapsed(3600), '60分0秒');
  assert.strictEqual(ops.formatElapsed(59.9), '59秒');
  assert.strictEqual(ops.formatElapsed(-1), '不明');
  assert.strictEqual(ops.formatElapsed(NaN), '不明');
});
