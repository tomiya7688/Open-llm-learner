// 学習画面の補助機能（G12）の用語集の検査（utility_glossary_check）と校正の差分（utility_proofread_diff）の試験。
// 入力欄の定義・要求の作り方・誤りの文言を、gui/learn/utility_panel.js の純粋な部品で確かめる（通信と本物の画面は使わない）。
// 確かめること: (a) 二つの op が一覧・表示名・入力欄に一度ずつ入る、(b) 正常系の要求の形が assist_ops8.py の引数と合う、
// (c) 対訳や用語集の形の誤りは errors に入り要求は作られない、(d) 空の入力は拒否される、(e) serve_main の許可リストに登録されている。
// 実行: cd tools/gui && node --test test_utility_g12.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const panel = require('../../gui/learn/utility_panel.js');

// G12 の二つの op の名前
const G12_OPS = ['utility_glossary_check', 'utility_proofread_diff'];

// 正常系の入力（欄の値は画面と同じく文字列）と、assist_ops8.py に渡る要求の形
const CASES = {
  utility_glossary_check: {
    values: { pairs: '[{"source": "猫が好き", "target": "I like cats"}]', glossary: '{"猫": "cat"}' },
    req: { pairs: [{ source: '猫が好き', target: 'I like cats' }], glossary: { '猫': 'cat' } },
  },
  utility_proofread_diff: {
    values: { original: '猫が好き', revised: '犬が好き' },
    req: { original: '猫が好き', revised: '犬が好き' },
  },
};

// 誤りの入力と、誤りの欄の名前（errors に入ること）
const BAD = [
  ['utility_glossary_check', { pairs: 'not json', glossary: '{}' }, 'pairs'],
  ['utility_glossary_check', { pairs: '{"source": "a", "target": "b"}', glossary: '{}' }, 'pairs'],
  ['utility_glossary_check', { pairs: '[{"source": "a"}]', glossary: '{"a": "b"}' }, 'pairs'],
  ['utility_glossary_check', { pairs: '[{"source": "a", "target": "b", "extra": "c"}]', glossary: '{"a": "b"}' }, 'pairs'],
  ['utility_glossary_check', { pairs: '[{"source": 1, "target": "b"}]', glossary: '{"a": "b"}' }, 'pairs'],
  ['utility_glossary_check', { pairs: '[{"source": "a", "target": "b"}]', glossary: '[]' }, 'glossary'],
  ['utility_glossary_check', { pairs: '[{"source": "a", "target": "b"}]', glossary: '{"a": ""}' }, 'glossary'],
  ['utility_glossary_check', { pairs: '[{"source": "a", "target": "b"}]', glossary: '{"": "x"}' }, 'glossary'],
  ['utility_glossary_check', { pairs: '[{"source": "a", "target": "b"}]', glossary: '{"a": 1}' }, 'glossary'],
];

// 空の入力（欄をすべて空にする）
const EMPTY = { pairs: '', glossary: '', original: '', revised: '' };

test('(a) 二つの op は UTILITY_OPS・表示名・入力欄に一度ずつ入る', () => {
  for (const name of G12_OPS) {
    assert.strictEqual(panel.UTILITY_OPS.filter((x) => x === name).length, 1, `${name} は UTILITY_OPS に一度だけ入る`);
    assert.ok(typeof panel.UTILITY_TITLES[name] === 'string' && panel.UTILITY_TITLES[name].length > 0, `${name} に表示名がある`);
    assert.ok(Array.isArray(panel.UTILITY_FIELDS[name]) && panel.UTILITY_FIELDS[name].length > 0, `${name} に入力欄がある`);
  }
  // 用語集の検査は JSON の欄 2 つ、校正の差分は本文の欄 2 つ（画面の入力は 2 つ程度）
  assert.deepStrictEqual(panel.UTILITY_FIELDS.utility_glossary_check.map((f) => f.key), ['pairs', 'glossary']);
  assert.deepStrictEqual(panel.UTILITY_FIELDS.utility_proofread_diff.map((f) => f.key), ['original', 'revised']);
});

test('(b) 正常系の入力は要求の形が assist_ops8.py の引数と合う', () => {
  for (const name of G12_OPS) {
    const chk = panel.validateUtility(name, CASES[name].values);
    assert.strictEqual(chk.ok, true, `${name} は通る: ${JSON.stringify(chk.errors)}`);
    assert.deepStrictEqual(chk.req, CASES[name].req, `${name} の要求`);
  }
});

test('(b) 校正の差分は前後の空白や改行を消さずに送る', () => {
  const chk = panel.validateUtility('utility_proofread_diff', { original: ' 猫\n', revised: '犬 ' });
  assert.strictEqual(chk.ok, true);
  assert.strictEqual(chk.req.original, ' 猫\n');
  assert.strictEqual(chk.req.revised, '犬 ');
});

test('(c) 対訳や用語集の形の誤りは errors に入り、要求は作られない', () => {
  for (const [name, values, field] of BAD) {
    const chk = panel.validateUtility(name, values);
    assert.strictEqual(chk.ok, false, `${name}: ${field} の誤りを拒否する`);
    assert.ok(Object.prototype.hasOwnProperty.call(chk.errors, field), `${name} の errors に ${field} がある`);
    assert.ok(chk.errors[field].length > 0, `${field} の文言が空でない`);
    assert.deepStrictEqual(chk.req, {}, `${name} は要求を作らない`);
  }
});

test('(d) 空の入力は両方の op で拒否され、欄ごとの文言が出る', () => {
  for (const name of G12_OPS) {
    const empty = {};
    panel.UTILITY_FIELDS[name].forEach((f) => { empty[f.key] = EMPTY[f.key]; });
    const chk = panel.validateUtility(name, empty);
    assert.strictEqual(chk.ok, false, `${name} は空を拒否する`);
    assert.deepStrictEqual(chk.req, {});
    for (const f of panel.UTILITY_FIELDS[name]) {
      assert.ok(typeof chk.errors[f.key] === 'string', `${name}.${f.key} の文言がある`);
    }
  }
  // 空白だけの本文も空とみなす
  assert.strictEqual(panel.validateUtility('utility_proofread_diff', { original: '  ', revised: 'a' }).ok, false);
});

test('(e) serve_main の許可リストに二つの op が登録されている', () => {
  const src = fs.readFileSync(path.join(__dirname, '..', '..', 'core', 'cmd', 'mods', 'train', 'serve_main.py'), 'utf8');
  for (const name of G12_OPS) {
    assert.ok(src.indexOf(`"${name}"`) >= 0, `${name} が serve_main.py にある`);
  }
});
