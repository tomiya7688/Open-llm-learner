// 学習画面の補助機能の規則表の検査（W17・utility_rule_table_check）の試験。
// 確かめること: (a) op は一覧・表示名・入力欄に一度ずつ入る、(b) 正しい行の JSON は rows の要求になる、
// (c) 不正な JSON・列でない・行がオブジェクトでない時は errors.rows に入り要求は作られない、
// (d) 問題の一覧は「問題」の列の表の行になり、件数の一行を出す、(e) app.js が結果を表に出し、index.html に表の箱がある。
// 実行: cd tools/gui && node --test test_utility_rule_table.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const panel = require('../../gui/learn/utility_panel.js');

const OP = 'utility_rule_table_check';
const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');
const GOOD = '[{"rule_kind": "語", "target": "猫", "content": "cat"}]';

test('(a) op は UTILITY_OPS・表示名・入力欄に一度ずつ入る', () => {
  assert.strictEqual(panel.UTILITY_OPS.filter((x) => x === OP).length, 1);
  assert.ok(panel.UTILITY_TITLES[OP]);
  assert.ok(Array.isArray(panel.UTILITY_FIELDS[OP]) && panel.UTILITY_FIELDS[OP].length === 1);
  assert.strictEqual(panel.UTILITY_FIELDS[OP][0].key, 'rows');
});

test('(b) 正しい行の JSON は rows の要求になる', () => {
  const r = panel.validateUtility(OP, { rows: GOOD });
  assert.strictEqual(r.ok, true);
  assert.deepStrictEqual(r.req, { rows: [{ rule_kind: '語', target: '猫', content: 'cat' }] });
});

test('(c) 不正な入力は errors.rows に入り、要求は作られない', () => {
  const bad = [
    '[{"rule_kind": "語"',
    '{"rule_kind": "語"}',
    '["文字列の行"]',
    '[1, 2]',
  ];
  for (const text of bad) {
    const r = panel.validateUtility(OP, { rows: text });
    assert.strictEqual(r.ok, false, `${text} は誤り`);
    assert.ok(r.errors.rows, `${text} は errors.rows に入る`);
    assert.deepStrictEqual(r.req, {});
  }
});

test('(d) 問題の一覧は「問題」の列の行になり、件数の一行を出す', () => {
  const result = {
    ok: false,
    problems: ['2行目: 対象が空です', '3行目: 内容が空です'],
  };
  assert.deepStrictEqual(panel.ruleTableRows(result), [
    { '問題': '2行目: 対象が空です' },
    { '問題': '3行目: 内容が空です' },
  ]);
  assert.strictEqual(panel.ruleTableSummary(result), '規則表の検査: 問題は 2 件あります');
  assert.strictEqual(panel.ruleTableSummary({ ok: true, problems: [] }), '規則表の検査: 問題はありません');
  assert.deepStrictEqual(panel.ruleTableRows(null), []);
  assert.deepStrictEqual(panel.ruleTableRows({ problems: [1, 'x'] }), [{ '問題': 'x' }]);
});

test('(e) app.js は規則表の結果を表に出し、index.html に表の箱がある', () => {
  const app = fs.readFileSync(path.join(LEARN_DIR, 'app.js'), 'utf8');
  const html = fs.readFileSync(path.join(LEARN_DIR, 'index.html'), 'utf8');
  assert.ok(app.includes('op === "utility_rule_table_check"'));
  assert.ok(app.includes('util-rule-table'));
  assert.ok(html.includes('id="util-rule-table"'));
});
