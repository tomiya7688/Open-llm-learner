// 実行前の設定の解決の表示（N311・gui/learn/resolve_panel.js）の試験。
// 確かめること: (a) 変わった項目を「、」で並べる、(b) 変わった項目が無ければ「なし」、(c) 解決後の値を行にする、
// (d) 結果の形が違えば「結果がありません」、(e) 値の表し方（文字列・配列・未設定）。通信と DOM は使わない。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const path = require('path');

const PANEL = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'resolve_panel.js'));

test('previewText: 変わった項目を「、」で並べ、一行目に書く', () => {
  const text = PANEL.previewText({ resolved: { layers: 6, hidden_size: 512 }, changed_keys: ['layers', 'hidden_size'] });
  assert.ok(text.split('\n')[0] === '変わった項目: layers、hidden_size', text);
});

test('previewText: 変わった項目が無ければ「なし」と書く', () => {
  const text = PANEL.previewText({ resolved: { layers: 4 }, changed_keys: [] });
  assert.strictEqual(text.split('\n')[0], '変わった項目: なし');
});

test('previewText: 解決後の値を「キー: 値」の行として並べる', () => {
  const text = PANEL.previewText({ resolved: { layers: 6, name: 'tiny' }, changed_keys: ['layers'] });
  const lines = text.split('\n');
  assert.strictEqual(lines[1], '解決後の値:');
  assert.ok(lines.includes('  layers: 6'));
  assert.ok(lines.includes('  name: tiny'));
});

test('previewText: 結果の形が違えば「設定の解決の結果がありません」を返す', () => {
  assert.strictEqual(PANEL.previewText(null), '設定の解決の結果がありません');
  assert.strictEqual(PANEL.previewText({ resolved: {} }), '設定の解決の結果がありません');
  assert.strictEqual(PANEL.previewText({ resolved: 3, changed_keys: [] }), '設定の解決の結果がありません');
  assert.strictEqual(PANEL.previewText('text'), '設定の解決の結果がありません');
});

test('formatValue: 文字列はそのまま、配列と数は JSON、undefined は「未設定」', () => {
  assert.strictEqual(PANEL.formatValue('abc'), 'abc');
  assert.strictEqual(PANEL.formatValue([1, 'a']), '[1,"a"]');
  assert.strictEqual(PANEL.formatValue(0.5), '0.5');
  assert.strictEqual(PANEL.formatValue(undefined), '未設定');
});

test('previewText: 解決後の値が配列でも行に表す', () => {
  const text = PANEL.previewText({ resolved: { tags: ['a', 'b'] }, changed_keys: ['tags'] });
  assert.ok(text.includes('  tags: ["a","b"]'), text);
});
