// 配信の文脈の予算の値（W14）を画面の上限に使う試験。
// 確かめること: (a) 上限の既定は 4096（値が無い・null・不正な値の時）、(b) 配信の値（正の整数）があればそれを上限にする、
// (c) 上限を変えると contextUsage の残りが変わる、(d) app.js が /v1/models から値を取って updateBudget で使う。
// {"責務":{"module":"resolveBudget の既定と上書き、contextUsage への反映、app.js の配線を試験する"},
//  "処理":["既定と不正な値は 4096 になることを確かめる","正の整数は上書きとして使われることを確かめる","app.js に /v1/models の取得と resolveBudget の利用があることを確かめる"],
//  "引数":{},"戻り値":"なし（失敗時は node:test の失敗）","副作用":"gui/chat のファイルを読むだけ"}
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const budget = require('../../gui/chat/context_budget.js');

const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');

test('上限の既定: 値が無い・null・不正な値は画面の既定 4096 になる', () => {
  assert.strictEqual(budget.resolveBudget(undefined), 4096);
  assert.strictEqual(budget.resolveBudget(null), 4096);
  assert.strictEqual(budget.resolveBudget(0), 4096);
  assert.strictEqual(budget.resolveBudget(-5), 4096);
  assert.strictEqual(budget.resolveBudget(12.5), 4096);
  assert.strictEqual(budget.resolveBudget('2048'), 4096);
  assert.strictEqual(budget.DEFAULT_BUDGET_TOKENS, 4096);
});

test('上限の上書き: 配信の値が正の整数ならそれを上限にする', () => {
  assert.strictEqual(budget.resolveBudget(2048), 2048);
  assert.strictEqual(budget.resolveBudget(1), 1);
});

test('上限を変えると残りが変わる（contextUsage の予算に使う）', () => {
  const msgs = [
    { role: 'user', text: 'aaaa' }, // 4
    { role: 'bot', text: 'bbb' },   // 3
    { role: 'user', text: 'cc' }    // 2
  ];
  const small = budget.contextUsage(msgs, budget.resolveBudget(5));
  assert.strictEqual(small.budgetTokens, 5);
  assert.deepStrictEqual(small.kept, [1, 2]); // 3 + 2 = 5 に収まり、4 文字の発言は落ちる
  assert.strictEqual(small.remainTokens, 0);
  const dflt = budget.contextUsage(msgs, budget.resolveBudget(null));
  assert.strictEqual(dflt.budgetTokens, 4096);
  assert.deepStrictEqual(dflt.kept, [0, 1, 2]);
});

test('配線: app.js が /v1/models から値を取り、updateBudget は resolveBudget の値を使う', () => {
  const app = fs.readFileSync(path.join(CHAT_DIR, 'app.js'), 'utf8');
  assert.ok(app.includes('fetch("/v1/models")'));
  assert.ok(app.includes('doc.context_budget_tokens'));
  assert.ok(app.includes('api.resolveBudget(contextBudgetTokens)'));
});
