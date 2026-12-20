// 学習画面の資源の欄（G10・gui/learn/learn_limits_form.js）の試験。
// CPU 占有（1〜100 の整数）と優先度（低・標準・高）の検査、空の扱い、要求への入れ方を確かめる。
// 画面の配線（index.html の欄の id・app.js の対応表と検査の呼び出し）も文字として確かめる。通信と本物の画面は使わない。
// 確かめること: (a) 正常値は要求に入り、空は要求に入らない、(b) 範囲外・小数・文字・未定義の優先度は errors に入る、
// (c) 規則が budget 側（cpu_thread_budget.py・priority_nice.py）と合う、(d) 入力の辞書を変えない、(e) 画面の欄と対応表が揃っている。
// 実行: cd tools/gui && node --test test_learn_limits_form.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const LIM = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'learn_limits_form.js'));

const ROOT = path.join(__dirname, '..', '..');
const read = (rel) => fs.readFileSync(path.join(ROOT, rel), 'utf8');

test('空の欄は指定なしとして、誤りにも要求にもならない', () => {
  assert.deepStrictEqual(LIM.validateLimitsForm({}), { errors: {}, req: {} });
  assert.deepStrictEqual(LIM.validateLimitsForm({ cpu_percent: '', priority: '' }), { errors: {}, req: {} });
  assert.deepStrictEqual(LIM.validateLimitsForm({ cpu_percent: '   ', priority: '  ' }), { errors: {}, req: {} });
  assert.deepStrictEqual(LIM.validateLimitsForm(undefined), { errors: {}, req: {} });
});

test('CPU 占有は 1 から 100 の整数だけ通り、要求の cpu_percent になる', () => {
  for (const s of ['1', '50', '100', ' 75 ']) {
    const r = LIM.validateLimitsForm({ cpu_percent: s });
    assert.deepStrictEqual(r.errors, {}, s);
    assert.strictEqual(r.req.cpu_percent, Number(s.trim()));
  }
});

test('CPU 占有の不正値は画面で止まる（errors に入り、要求には入らない）', () => {
  for (const s of ['0', '101', '-1', '50.5', '1e2', 'abc', '5 0', 'true', '99999999999999999999']) {
    const r = LIM.validateLimitsForm({ cpu_percent: s });
    assert.ok(r.errors.cpu_percent, s);
    assert.strictEqual(r.req.cpu_percent, undefined, s);
  }
});

test('優先度は 低・標準・高 だけ通り、要求の priority になる', () => {
  for (const s of ['低', '標準', '高']) {
    const r = LIM.validateLimitsForm({ priority: s });
    assert.deepStrictEqual(r.errors, {});
    assert.strictEqual(r.req.priority, s);
  }
});

test('優先度の不正値は errors に入り、要求には入らない', () => {
  for (const s of ['中', 'HIGH', '5', '-5', 'low', '高い']) {
    const r = LIM.validateLimitsForm({ priority: s });
    assert.ok(r.errors.priority, s);
    assert.strictEqual(r.req.priority, undefined, s);
  }
});

test('CPU 占有と優先度が両方誤りでも、両方の誤りを集める', () => {
  const r = LIM.validateLimitsForm({ cpu_percent: '0', priority: '中' });
  assert.deepStrictEqual(Object.keys(r.errors).sort(), ['cpu_percent', 'priority']);
  assert.deepStrictEqual(r.req, {});
});

test('正常値と誤りが混ざっても、正しい項目は要求に入る', () => {
  const r = LIM.validateLimitsForm({ cpu_percent: '40', priority: '中' });
  assert.deepStrictEqual(r.req, { cpu_percent: 40 });
  assert.ok(r.errors.priority);
});

test('入力の辞書は変更しない', () => {
  const v = { cpu_percent: '30', priority: '低' };
  const before = JSON.stringify(v);
  LIM.validateLimitsForm(v);
  assert.strictEqual(JSON.stringify(v), before);
});

test('規則が budget 側の定義と合う（優先度の表・占有率の範囲）', () => {
  const prio = read('core/cmd/mods/train/priority_nice.py');
  for (const level of LIM.PRIORITY_LEVELS) {
    assert.ok(prio.includes(`"${level}"`), `priority_nice.py に ${level} が無い`);
  }
  assert.deepStrictEqual(LIM.PRIORITY_LEVELS, ['低', '標準', '高']);
  const budget = read('core/cmd/mods/train/cpu_thread_budget.py');
  assert.ok(budget.includes('percent < 1 or percent > 100'), 'cpu_thread_budget.py の範囲が変わっています');
  assert.strictEqual(LIM.CPU_PERCENT_MIN, 1);
  assert.strictEqual(LIM.CPU_PERCENT_MAX, 100);
});

test('画面の欄と対応表が揃い、新しいスクリプトは app.js より前に読まれる', () => {
  const html = read('gui/learn/index.html');
  assert.ok(html.includes('id="t-cpu-percent"'));
  assert.ok(html.includes('id="t-priority"'));
  const scriptAt = html.indexOf('/learn/static/learn_limits_form.js');
  assert.ok(scriptAt > 0, 'learn_limits_form.js が index.html に無い');
  assert.ok(scriptAt < html.indexOf('/learn/static/app.js'), 'app.js より前に読み込む必要があります');
  const app = read('gui/learn/app.js');
  assert.ok(app.includes('cpu_percent: "t-cpu-percent"'));
  assert.ok(app.includes('priority: "t-priority"'));
  assert.ok(app.includes('window.OllLearnLimitsForm.validateLimitsForm(v)'));
});
