// gui/chat の補助（片手の並び・注釈の配置）の試験。gui/chat/assist_panel.js の純粋な検査と表の部品を確かめる。
// 確かめること: (a) 片手の正常系で要求の形が assist_ops の引数と合う、(b) 利き手の誤りは拒否される、
// (c) 注釈の正常系で要求の形が合う、(d) 注釈の id の重複は拒否される、(e) 幅が 0 は拒否される、(f) 空の一覧は拒否される、
// (g) 応答から表の行を作れる、(h) 画面の欄と script の配線が index.html と app.js にある。ブラウザと通信は使わない。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const panel = require('../../gui/chat/assist_panel.js');

const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');
const HTML = fs.readFileSync(path.join(CHAT_DIR, 'index.html'), 'utf8');
const APP_SRC = fs.readFileSync(path.join(CHAT_DIR, 'app.js'), 'utf8');

const HAND_OK = JSON.stringify([
  { name: '保存', priority: 3 },
  { name: '開く', priority: 1 },
  { name: '閉じる', priority: 0 },
]);

const ANN_OK = JSON.stringify([
  { id: 'a', x: 10, y: 10, w: 100, h: 40 },
  { id: 'b', x: 20, y: 20, w: 100, h: 40 },
]);

test('片手の並び: 正常系で utility_one_hand_order の要求の形になる', () => {
  const r = panel.validateOneHand({ actions: HAND_OK, handedness: 'right' });
  assert.strictEqual(r.ok, true);
  assert.deepStrictEqual(r.errors, {});
  assert.deepStrictEqual(r.req, {
    actions: [
      { name: '保存', priority: 3 },
      { name: '開く', priority: 1 },
      { name: '閉じる', priority: 0 },
    ],
    handedness: 'right',
  });
  assert.strictEqual(panel.OPS.oneHand, 'utility_one_hand_order');
});

test('片手の並び: 利き手が right・left 以外なら拒否し、要求を作らない', () => {
  for (const hand of ['both', '', 'Right', undefined]) {
    const r = panel.validateOneHand({ actions: HAND_OK, handedness: hand });
    assert.strictEqual(r.ok, false, `利き手 ${hand} は拒否する`);
    assert.ok(r.errors.handedness, '利き手の文言が出る');
    assert.strictEqual(r.req, null);
  }
});

test('片手の並び: 同じ名前の重複・負の優先度・小数の優先度・名前の無い項目は拒否する', () => {
  const dup = JSON.stringify([{ name: 'a', priority: 1 }, { name: 'a', priority: 2 }]);
  assert.match(panel.validateOneHand({ actions: dup, handedness: 'left' }).errors.actions, /重複/);
  const neg = JSON.stringify([{ name: 'a', priority: -1 }]);
  assert.match(panel.validateOneHand({ actions: neg, handedness: 'left' }).errors.actions, /0 以上の整数/);
  const frac = JSON.stringify([{ name: 'a', priority: 1.5 }]);
  assert.match(panel.validateOneHand({ actions: frac, handedness: 'left' }).errors.actions, /0 以上の整数/);
  const noName = JSON.stringify([{ name: '  ', priority: 1 }]);
  assert.match(panel.validateOneHand({ actions: noName, handedness: 'left' }).errors.actions, /名前/);
});

test('注釈の配置: 正常系で utility_annotation_layout の要求の形になる', () => {
  const r = panel.validateAnnotationLayout({ width: ' 800 ', height: '600', annotations: ANN_OK });
  assert.strictEqual(r.ok, true);
  assert.deepStrictEqual(r.req, {
    width: 800,
    height: 600,
    annotations: [
      { id: 'a', x: 10, y: 10, w: 100, h: 40 },
      { id: 'b', x: 20, y: 20, w: 100, h: 40 },
    ],
  });
  assert.strictEqual(panel.OPS.annotation, 'utility_annotation_layout');
});

test('注釈の配置: 注釈の id が重複していれば拒否する', () => {
  const dup = JSON.stringify([
    { id: 'a', x: 1, y: 1, w: 5, h: 5 },
    { id: 'a', x: 2, y: 2, w: 5, h: 5 },
  ]);
  const r = panel.validateAnnotationLayout({ width: '100', height: '100', annotations: dup });
  assert.strictEqual(r.ok, false);
  assert.match(r.errors.annotations, /重複/);
  assert.strictEqual(r.req, null);
});

test('注釈の配置: 幅が 0 や負の数なら拒否し、文言は画面の項目名を使う', () => {
  const zero = panel.validateAnnotationLayout({ width: '0', height: '600', annotations: ANN_OK });
  assert.strictEqual(zero.ok, false);
  assert.match(zero.errors.width, /画面の幅は正の数/);
  assert.strictEqual(zero.errors.height, undefined);
  const neg = panel.validateAnnotationLayout({ width: '-3', height: '600', annotations: ANN_OK });
  assert.ok(neg.errors.width);
  const text = panel.validateAnnotationLayout({ width: 'abc', height: '600', annotations: ANN_OK });
  assert.match(text.errors.width, /数で入力/);
});

test('空の一覧と空の欄: 片手と注釈の両方で拒否する', () => {
  const emptyList = panel.validateOneHand({ actions: '[]', handedness: 'right' });
  assert.match(emptyList.errors.actions, /一つ以上/);
  const emptyText = panel.validateOneHand({ actions: '   ', handedness: 'right' });
  assert.match(emptyText.errors.actions, /入力してください/);
  const notList = panel.validateAnnotationLayout({ width: '10', height: '10', annotations: '{"id":"a"}' });
  assert.match(notList.errors.annotations, /一覧/);
  const badJson = panel.validateAnnotationLayout({ width: '10', height: '10', annotations: '[' });
  assert.match(badJson.errors.annotations, /JSON/);
});

test('表の部品: 応答から並びの行と注釈の表の行を作る（無い時は空）', () => {
  assert.deepStrictEqual(panel.oneHandRows({ names: ['保存', '開く'] }), [
    { no: 1, name: '保存' },
    { no: 2, name: '開く' },
  ]);
  assert.deepStrictEqual(panel.oneHandRows({}), []);
  assert.deepStrictEqual(panel.annotationRows({ placed: [{ id: 'a', x: 10, y: 12, placed: true }] }), [
    { id: 'a', x: '10', y: '12', placed: 'true' },
  ]);
  assert.deepStrictEqual(panel.annotationRows(null), []);
});

test('画面の配線: index.html の欄と script、app.js の送信先（/ops/<名前>）と textContent の使用', () => {
  for (const id of [
    'assist-hand-actions', 'assist-hand-side', 'assist-hand-run', 'assist-hand-list',
    'assist-annot-width', 'assist-annot-height', 'assist-annot-list', 'assist-annot-run', 'assist-annot-table',
  ]) {
    assert.ok(HTML.includes(`id="${id}"`), `${id} がある`);
  }
  assert.ok(HTML.includes('<script src="/static/assist_panel.js"></script>'), 'assist_panel.js を読む');
  assert.ok(HTML.indexOf('assist_panel.js') < HTML.indexOf('/static/app.js'), '部品は app.js より先に読む');
  assert.ok(APP_SRC.includes('fetch("/ops/" + name'), '/ops/<名前> へ POST する');
  const start = APP_SRC.indexOf('function postOp(');
  const end = APP_SRC.indexOf('// ---- 読み上げ（U1917）');
  assert.ok(start > 0 && end > start, '補助の処理の区間が見つかる');
  assert.ok(!APP_SRC.slice(start, end).includes('innerHTML'), '補助の処理に innerHTML を使わない');
});
