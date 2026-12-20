// gui/chat の画像の添付（U3723）と文脈の予算の表示（G11）の試験。
// 確かめること: (a) 画像の検査が許す形式を通し、許さない形式と空の画像を拒否する、
// (b) 文脈の予算が trim_context と同じ規則で新しい発言から残す、(c) 最新の 1 件は予算を超えても残る、
// (d) 空の会話・不正な引数の扱い、(e) 表示の文に目安と残りが入る、(f) index.html と app.js に配線がある。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const attach = require('../../gui/chat/image_attach.js');
const budget = require('../../gui/chat/context_budget.js');

const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');

test('画像の添付: 許す形式は通り、許さない形式と 0 バイトは拒否される', () => {
  assert.strictEqual(attach.checkImageAttach('a.png', 10, 'image/png').ok, true);
  assert.strictEqual(attach.checkImageAttach('a.bmp', 10, 'image/bmp').ok, false);
  assert.strictEqual(attach.checkImageAttach('a.png', 0, 'image/png').ok, false);
});

test('目安のトークン数は文字数（コードポイント）で、文字列以外は 0', () => {
  assert.strictEqual(budget.estimateTokens('abc'), 3);
  assert.strictEqual(budget.estimateTokens('あい😀'), 3);
  assert.strictEqual(budget.estimateTokens(undefined), 0);
});

test('文脈の予算: 新しい発言から予算内に収まる分だけ残し、古い順に並べる', () => {
  const msgs = [
    { role: 'user', text: 'aaaa' }, // 4
    { role: 'bot', text: 'bbb' },   // 3
    { role: 'user', text: 'cc' }    // 2
  ];
  const r = budget.contextUsage(msgs, 6);
  assert.deepStrictEqual(r.kept, [1, 2]);
  assert.strictEqual(r.dropped, 1);
  assert.strictEqual(r.totalTokens, 5);
  assert.strictEqual(r.remainTokens, 1);
});

test('文脈の予算: 途中で収まらない発言より古いものは、収まっても落とす', () => {
  const msgs = [
    { role: 'user', text: 'x' },        // 1（収まるが、途中で止まるので落ちる）
    { role: 'bot', text: 'yyyyyyyy' },  // 8
    { role: 'user', text: 'zz' }        // 2
  ];
  const r = budget.contextUsage(msgs, 5);
  assert.deepStrictEqual(r.kept, [2]);
  assert.strictEqual(r.dropped, 2);
});

test('文脈の予算: 最新の 1 件は予算を超えても残り、残りは 0 になる', () => {
  const r = budget.contextUsage([{ role: 'user', text: 'abcdef' }], 2);
  assert.deepStrictEqual(r.kept, [0]);
  assert.strictEqual(r.totalTokens, 6);
  assert.strictEqual(r.remainTokens, 0);
  assert.strictEqual(r.dropped, 0);
});

test('文脈の予算: 空の会話は 0 件で、表示は会話がまだ無い旨になる', () => {
  const r = budget.contextUsage([], 100);
  assert.deepStrictEqual(r.kept, []);
  assert.strictEqual(r.totalTokens, 0);
  assert.strictEqual(r.remainTokens, 100);
  assert.ok(budget.describeBudget(r).includes('会話はまだありません'));
});

test('文脈の予算: 引数が不正なら Error を投げる', () => {
  assert.throws(() => budget.contextUsage('x', 10), Error);
  assert.throws(() => budget.contextUsage([{ role: 'user' }], 10), Error);
  assert.throws(() => budget.contextUsage([], 0), Error);
  assert.throws(() => budget.contextUsage([], 1.5), Error);
  assert.throws(() => budget.contextUsage([], true), Error);
});

test('表示の文: 目安である旨と使用・残りが入り、落ちた件数があれば示す', () => {
  const msgs = [{ role: 'user', text: 'aaaa' }, { role: 'bot', text: 'bb' }];
  const text = budget.describeBudget(budget.contextUsage(msgs, 3));
  assert.ok(text.includes('目安'));
  assert.ok(text.includes('使用 2 / 3 トークン、残り 1 トークン'));
  assert.ok(text.includes('古い 1 件は予算の外です'));
});

test('配線: index.html に表示の欄と純粋な関数の読込みがあり、app.js が updateBudget を呼ぶ', () => {
  const html = fs.readFileSync(path.join(CHAT_DIR, 'index.html'), 'utf8');
  const app = fs.readFileSync(path.join(CHAT_DIR, 'app.js'), 'utf8');
  assert.ok(html.includes('id="context-budget"'));
  assert.ok(html.includes('/static/context_budget.js'));
  assert.ok(app.includes('function updateBudget()'));
  assert.ok(app.includes('contextUsage(history, api.resolveBudget(contextBudgetTokens))'));
});
