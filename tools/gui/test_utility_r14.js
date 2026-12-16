// 学習画面の補助機能（第十四陣の三つの op: ひな形の差し込み・ひな形の一覧・記録の表）の入力欄と要求の検査（U4111〜U4114）、
// ひな形の選択肢の一致（U4120）、表の Markdown の画面表示（U4122）の試験。通信と本物の画面は使わない（DOM は偽物で代える）。
// 確かめること: (a) 三つの op が一覧・表示名・欄・要求の作り方に揃う、(b) 必須と任意の欄の扱い、(c) ひなの選択肢が Python の一覧と一致、
// (d) Markdown の表が表の形になり、欠損は空欄、(e) 表でない文字列は表にしない。
// 実行: cd tools/gui && node --test test_utility_r14.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const panel = require('../../gui/learn/utility_panel.js');

// 第十四陣の三つの op の名前
const R14_OPS = ['utility_template_render', 'utility_template_names', 'utility_records_table'];

// templates.list_names() の結果（Python で求めた固定値。core/cmd/mods/train/test_assist_ops7_r14.py も同じ値を確かめる）
const TEMPLATE_NAMES_FIXED = ['議事録', '報告書', 'お礼状', '保護者への連絡', '案内文', '依頼状', '思い出の文', '手紙', '報告の文'];

// records_table.to_markdown(records=[{name: "a|b", n: 1}, {name: "c"}], columns=["name", "n"]) の結果（Python で求めた固定値）
const MARKDOWN_FIXED = '| name | n |\n| --- | --- |\n| a\\|b | 1 |\n| c |  |\n';

// 偽物の DOM（textContent を組み、子要素を持つ。HTML としては解釈しない）
function fakeDoc() {
  return {
    createElement(tag) {
      const el = { tagName: tag, children: [], text: '' };
      el.appendChild = (c) => { el.children.push(c); return c; };
      Object.defineProperty(el, 'textContent', {
        get() { return el.text; },
        set(v) { el.text = v; if (v === '') { el.children = []; } },
      });
      return el;
    },
  };
}

// {"責務":{"fieldOf":"op の入力欄の定義を名前で取り出す"},"引数":{"op":"op の名前","key":"欄の名前"},"戻り値":"欄の定義。無ければ undefined"}
function fieldOf(op, key) {
  return panel.UTILITY_FIELDS[op].find((f) => f.key === key);
}

test('(a) 三つの op は一覧・表示名・欄の定義・要求の作り方に揃って入る', () => {
  for (const op of R14_OPS) {
    assert.strictEqual(panel.UTILITY_OPS.filter((x) => x === op).length, 1, `${op} は一覧に一度だけ入る`);
    assert.ok(typeof panel.UTILITY_TITLES[op] === 'string' && panel.UTILITY_TITLES[op].length > 0, `${op} の表示名がある`);
    assert.ok(Array.isArray(panel.UTILITY_FIELDS[op]), `${op} の欄の定義がある`);
    assert.ok(panel.validateUtility(op, {}).errors !== undefined, `${op} は検査の関数を持つ`);
  }
});

test('(b) ひな形の差し込み: 名前と値が揃えば要求になり、値は文字列の辞書で送る', () => {
  const chk = panel.validateUtility('utility_template_render', {
    name: '議事録',
    values: '{"日付": "1月5日", "件名": "会議"}',
  });
  assert.strictEqual(chk.ok, true, JSON.stringify(chk.errors));
  assert.deepStrictEqual(chk.req, { name: '議事録', values: { 日付: '1月5日', 件名: '会議' } });
});

test('(b) ひな形の差し込み: 名前が空や選択肢に無い時、値が無い時は拒否する（必須の欄）', () => {
  const noName = panel.validateUtility('utility_template_render', { name: '', values: '{"件名": "x"}' });
  assert.strictEqual(noName.ok, false);
  assert.ok(noName.errors.name, '名前が空は拒否する');
  const unknown = panel.validateUtility('utility_template_render', { name: '未知', values: '{"件名": "x"}' });
  assert.strictEqual(unknown.ok, false);
  assert.ok(unknown.errors.name, '選択肢に無い名前は拒否する');
  const noValues = panel.validateUtility('utility_template_render', { name: '議事録', values: '  ' });
  assert.strictEqual(noValues.ok, false);
  assert.ok(noValues.errors.values, '値が空は拒否する');
  assert.deepStrictEqual(noValues.req, {});
});

test('(b) ひな形の差し込み: 値が JSON のオブジェクトでなければ、または値が文字列でなければ拒否する', () => {
  for (const bad of ['["件名"]', '"件名"', '{"件名": 1}', '{bad json']) {
    const chk = panel.validateUtility('utility_template_render', { name: '議事録', values: bad });
    assert.strictEqual(chk.ok, false, bad);
    assert.ok(chk.errors.values, `values の誤り: ${bad}`);
  }
});

test('(b) ひな形の一覧は入力欄が無く、空の入力で要求が空の辞書になる', () => {
  assert.deepStrictEqual(panel.UTILITY_FIELDS.utility_template_names, []);
  const chk = panel.validateUtility('utility_template_names', {});
  assert.strictEqual(chk.ok, true);
  assert.deepStrictEqual(chk.req, {});
});

test('(b) 記録の表: 記録と列と形式が揃えば要求になり、形式は markdown か csv に限る', () => {
  const v = { records: '[{"name": "a", "n": 1}]', columns: '["name", "n"]', format: 'csv' };
  const chk = panel.validateUtility('utility_records_table', v);
  assert.strictEqual(chk.ok, true, JSON.stringify(chk.errors));
  assert.deepStrictEqual(chk.req, { records: [{ name: 'a', n: 1 }], columns: ['name', 'n'], format: 'csv' });
  const html = panel.validateUtility('utility_records_table', { records: '[{"a": 1}]', columns: '["a"]', format: 'html' });
  assert.strictEqual(html.ok, false);
  assert.ok(html.errors.format, '形式が markdown でも csv でもなければ拒否する');
});

test('(b) 記録の表: 記録が辞書の列でない、列が文字列の列でない、空の入力は拒否する（必須の欄）', () => {
  const notObjects = panel.validateUtility('utility_records_table', { records: '["a"]', columns: '["a"]', format: 'csv' });
  assert.strictEqual(notObjects.ok, false);
  assert.ok(notObjects.errors.records);
  const badColumns = panel.validateUtility('utility_records_table', { records: '[{"a": 1}]', columns: '[1]', format: 'csv' });
  assert.strictEqual(badColumns.ok, false);
  assert.ok(badColumns.errors.columns);
  const empty = panel.validateUtility('utility_records_table', { records: '', columns: '', format: '' });
  assert.strictEqual(empty.ok, false);
  for (const key of ['records', 'columns', 'format']) {
    assert.ok(empty.errors[key], `${key} の文言が出る`);
  }
});

test('(c) U4120: ひなの選択肢は templates.list_names() の固定の一覧と同じ並び', () => {
  const opts = fieldOf('utility_template_render', 'name').options.map((o) => o[0]);
  assert.deepStrictEqual(opts, TEMPLATE_NAMES_FIXED);
  // 選択肢の名前は、どれも検査を通る（選択肢と検査の名前が食い違わない）
  for (const name of opts) {
    const chk = panel.validateUtility('utility_template_render', { name: name, values: '{}' });
    assert.strictEqual(chk.errors.name, undefined, `${name} は名前の検査を通る`);
  }
});

test('(d) U4122: Markdown の表は表の形になり、区切りのパイプと欠損の空欄が正しく入る', () => {
  const payload = panel.markdownTablePayload(MARKDOWN_FIXED);
  assert.deepStrictEqual(payload, [{ name: 'a|b', n: '1' }, { name: 'c', n: '' }]);
  const doc = fakeDoc();
  const box = doc.createElement('div');
  assert.strictEqual(panel.renderResultTable(doc, box, payload), true);
  assert.strictEqual(box.children.length, 1, '箱の中の表は 1 つ');
  const table = box.children[0];
  assert.strictEqual(table.tagName, 'table');
  const [thead, tbody] = table.children;
  assert.deepStrictEqual(thead.children[0].children.map((th) => th.textContent), ['name', 'n']);
  assert.strictEqual(tbody.children.length, 2, '行数は表のデータ行と同じ');
  assert.deepStrictEqual(tbody.children[0].children.map((td) => td.textContent), ['a|b', '1']);
  assert.deepStrictEqual(tbody.children[1].children.map((td) => td.textContent), ['c', '']);
});

test('(e) U4122: 表でない文字列や見出しだけの表は表にしない（JSON の欄がそのまま残る）', () => {
  assert.strictEqual(panel.markdownTablePayload('ただの文です'), null);
  assert.strictEqual(panel.markdownTablePayload('| name | n |\n| --- | --- |\n'), null, 'データ行が無い');
  assert.strictEqual(panel.markdownTablePayload('| a | a |\n| --- | --- |\n| 1 | 2 |\n'), null, '見出しが重複');
  assert.strictEqual(panel.markdownTablePayload(null), null);
  const doc = fakeDoc();
  const box = doc.createElement('div');
  assert.strictEqual(panel.renderResultTable(doc, box, panel.markdownTablePayload('ただの文です')), false);
  assert.strictEqual(box.children.length, 0);
});
