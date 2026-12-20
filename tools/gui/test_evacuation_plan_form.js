// 学習画面の退避欄の「退避の見積もり」（W16・gui/learn/evacuation_plan_form.js と utility_evacuation_plan）の試験。
// 確かめること: (a) 正しい入力は generations・free_bytes・need_bytes の要求になる、(b) 世代が JSON の列でなければ誤り、
// (c) 空きと必要量は 0 以上の整数だけ通す、(d) summary の一行を取り出す、(e) index.html と app.js に配線がある。
// 実行: cd tools/gui && node --test test_evacuation_plan_form.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const form = require('../../gui/learn/evacuation_plan_form.js');

const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');
const GENS_TEXT = '[{"name": "g1", "step": 1, "bytes": 1000}, {"name": "g2", "step": 2, "bytes": 2000}]';

test('(a) 正しい入力は generations・free_bytes・need_bytes の要求になる', () => {
  const r = form.buildRequest(GENS_TEXT, ' 0 ', '2500');
  assert.strictEqual(r.ok, true);
  assert.deepStrictEqual(r.req, {
    generations: [{ name: 'g1', step: 1, bytes: 1000 }, { name: 'g2', step: 2, bytes: 2000 }],
    free_bytes: 0,
    need_bytes: 2500,
  });
});

test('(b) 世代が JSON でない・列でない時は誤りになり、要求は作られない', () => {
  for (const bad of ['', '[1, 2', '{"name": "g1"}', '"x"']) {
    const r = form.buildRequest(bad, '0', '0');
    assert.strictEqual(r.ok, false, `世代 ${JSON.stringify(bad)} は誤り`);
    assert.ok(r.error.includes('JSON'));
    assert.strictEqual(r.req, undefined);
  }
});

test('(c) 空きと必要量は 0 以上の整数だけを通す', () => {
  for (const bad of ['', '-1', '1.5', '1e3', 'abc', '12 34']) {
    assert.strictEqual(form.buildRequest('[]', bad, '0').ok, false, `空き ${JSON.stringify(bad)} は誤り`);
    assert.strictEqual(form.buildRequest('[]', '0', bad).ok, false, `必要量 ${JSON.stringify(bad)} は誤り`);
  }
  assert.strictEqual(form.parseBytes('0'), 0);
  assert.strictEqual(form.parseBytes(' 42 '), 42);
  assert.strictEqual(form.parseBytes(undefined), null);
});

test('(d) summary の一行を取り出し、無い・不正な結果は空文字', () => {
  assert.strictEqual(
    form.summaryText({ items: [], total_bytes: 0, summary: '退避対象は 0 件、合計 0 バイトです。' }),
    '退避対象は 0 件、合計 0 バイトです。',
  );
  assert.strictEqual(form.summaryText({ items: [] }), '');
  assert.strictEqual(form.summaryText(null), '');
  assert.strictEqual(form.summaryText('x'), '');
});

test('(e) index.html は部品と見積もりの欄を読み、app.js は utility_evacuation_plan を呼ぶ', () => {
  const html = fs.readFileSync(path.join(LEARN_DIR, 'index.html'), 'utf8');
  const app = fs.readFileSync(path.join(LEARN_DIR, 'app.js'), 'utf8');
  assert.ok(html.includes('/learn/static/evacuation_plan_form.js'));
  assert.ok(html.includes('id="eviction-plan-summary"'));
  assert.ok(html.includes('id="eviction-plan-run"'));
  assert.ok(app.includes('callOp("utility_evacuation_plan"'));
  assert.ok(app.includes('OllEvacuationForm'));
});
