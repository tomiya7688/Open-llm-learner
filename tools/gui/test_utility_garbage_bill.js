// 学習画面の補助機能（第百陣の二つの op: ごみの収集日・支払い期限の分類）の入力欄と要求の検査の試験。通信と画面は使わない。
// 確かめること: (a) 二つの op が一覧・表示名・欄の定義・要求の作り方に揃う、(b) 正常な入力で要求の形が Python の引数と合う、
// (c) 日付・曜日・項目の誤りは errors に入り要求は作られない、(d) 空の入力は拒否される。
// 実行: cd tools/gui && node --test test_utility_garbage_bill.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const panel = require('../../gui/learn/utility_panel.js');

// 第百陣の二つの op の名前
const WIRE_OPS = ['utility_garbage_schedule_op', 'utility_bill_due_op'];

test('(a) 二つの op は一覧に一度だけ入り、表示名・欄の定義・検査の関数が揃う', () => {
  for (const op of WIRE_OPS) {
    assert.strictEqual(panel.UTILITY_OPS.filter((x) => x === op).length, 1, `${op} は一覧に一度だけ入る`);
    assert.ok(typeof panel.UTILITY_TITLES[op] === 'string' && panel.UTILITY_TITLES[op].length > 0, `${op} の表示名がある`);
    assert.ok(Array.isArray(panel.UTILITY_FIELDS[op]) && panel.UTILITY_FIELDS[op].length > 0, `${op} の欄の定義がある`);
    assert.ok(panel.validateUtility(op, {}).errors !== undefined, `${op} は検査の関数を持つ`);
  }
});

test('(b) ごみの収集日: 正常な入力は start・days_of_week・until の要求になる', () => {
  const chk = panel.validateUtility('utility_garbage_schedule_op', {
    start: '2026-12-01',
    days_of_week: '[0, 3]',
    until: '2026-12-15',
  });
  assert.strictEqual(chk.ok, true, JSON.stringify(chk.errors));
  assert.deepStrictEqual(chk.req, { start: '2026-12-01', days_of_week: [0, 3], until: '2026-12-15' });
});

test('(c) ごみの収集日: 存在しない日付・曜日の範囲外・整数でない曜日は拒否される', () => {
  const badDate = panel.validateUtility('utility_garbage_schedule_op', { start: '2026-02-30', days_of_week: '[0]', until: '2026-12-15' });
  assert.strictEqual(badDate.ok, false);
  assert.ok(badDate.errors.start, '開始日の文言が出る');
  const badDay = panel.validateUtility('utility_garbage_schedule_op', { start: '2026-12-01', days_of_week: '[7]', until: '2026-12-15' });
  assert.strictEqual(badDay.ok, false);
  assert.ok(badDay.errors.days_of_week, '曜日の文言が出る');
  const fracDay = panel.validateUtility('utility_garbage_schedule_op', { start: '2026-12-01', days_of_week: '[1.5]', until: '2026-12-15' });
  assert.strictEqual(fracDay.ok, false);
  assert.deepStrictEqual(fracDay.req, {});
});

test('(d) ごみの収集日: 空の入力は全部の欄で拒否される', () => {
  const chk = panel.validateUtility('utility_garbage_schedule_op', { start: '', days_of_week: '', until: '' });
  assert.strictEqual(chk.ok, false);
  assert.ok(chk.errors.start && chk.errors.until && chk.errors.days_of_week, '三つの欄の文言が出る');
});

test('(b) 支払い期限: 正常な入力は items と today の要求になる（値は画面の入力のまま）', () => {
  const chk = panel.validateUtility('utility_bill_due_op', {
    today: '2026-12-10',
    items: '[{"name": "電気", "due": "2026-12-20"}, {"name": "水道", "due": "2026-12-01"}]',
  });
  assert.strictEqual(chk.ok, true, JSON.stringify(chk.errors));
  assert.deepStrictEqual(chk.req, {
    items: [{ name: '電気', due: '2026-12-20' }, { name: '水道', due: '2026-12-01' }],
    today: '2026-12-10',
  });
});

test('(c) 支払い期限: 名前が空・期限が日付でない項目、一覧でない入力は拒否される', () => {
  const noName = panel.validateUtility('utility_bill_due_op', { today: '2026-12-10', items: '[{"name": " ", "due": "2026-12-20"}]' });
  assert.strictEqual(noName.ok, false);
  assert.ok(noName.errors.items, '項目の文言が出る');
  const badDue = panel.validateUtility('utility_bill_due_op', { today: '2026-12-10', items: '[{"name": "電気", "due": "2026-13-01"}]' });
  assert.strictEqual(badDue.ok, false);
  const notList = panel.validateUtility('utility_bill_due_op', { today: '2026-12-10', items: '{"name": "電気"}' });
  assert.strictEqual(notList.ok, false);
  assert.deepStrictEqual(notList.req, {});
});

test('(d) 支払い期限: 空の入力は今日と項目の両方が拒否される', () => {
  const chk = panel.validateUtility('utility_bill_due_op', { today: '', items: '' });
  assert.strictEqual(chk.ok, false);
  assert.ok(chk.errors.today && chk.errors.items, '二つの欄の文言が出る');
});
