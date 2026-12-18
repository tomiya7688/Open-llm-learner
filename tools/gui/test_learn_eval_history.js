// 学習の評価結果の履歴（W31・gui/learn/eval_history.js と app.js の接続）の試験。
// 件数の上限 20、新しい順、壊れた値・保存できない時の空扱い、画面の欄と接続を確かめる。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');

const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');
const EH = require(path.join(LEARN_DIR, 'eval_history.js'));

// {"責務":{"memStorage":"getItem・setItem を持つ、メモリ上の localStorage の代わりを作る"},"戻り値":"{getItem, setItem, data}"}
function memStorage() {
  const data = {};
  return {
    data: data,
    getItem: (k) => (Object.prototype.hasOwnProperty.call(data, k) ? data[k] : null),
    setItem: (k, v) => { data[k] = String(v); },
  };
}

test('キーと件数は仕様どおり（oll.learn.eval.history.v1・20 件）', () => {
  assert.strictEqual(EH.KEY, 'oll.learn.eval.history.v1');
  assert.strictEqual(EH.MAX, 20);
});

test('add は新しい評価を先頭に足し、20 件を超えた古い分を落とす', () => {
  let list = [];
  for (let i = 1; i <= 25; i++) {
    list = EH.add(list, { loss: i, perplexity: i * 2, tokens: 10 }, 1000 + i);
  }
  assert.strictEqual(list.length, 20);
  assert.strictEqual(list[0].loss, 25, '最新が先頭');
  assert.strictEqual(list[19].loss, 6, '古い 5 件が落ちる');
});

test('loss が無い評価は履歴に入れない', () => {
  const before = EH.add([], { loss: 1.5, perplexity: 4.4, tokens: 3 }, 1);
  const after = EH.add(before, { perplexity: 2 }, 2);
  assert.strictEqual(after.length, 1);
  assert.strictEqual(EH.add(before, null, 2).length, 1);
});

test('parse は壊れた値・配列でない値を空として扱い、不正な一件は飛ばす', () => {
  assert.deepStrictEqual(EH.parse(null), []);
  assert.deepStrictEqual(EH.parse('{壊れた'), []);
  assert.deepStrictEqual(EH.parse('{"loss":1}'), []);
  const got = EH.parse(JSON.stringify([{ loss: 2, perplexity: 'x' }, { perplexity: 3 }, 5]));
  assert.strictEqual(got.length, 1);
  assert.strictEqual(got[0].loss, 2);
  assert.strictEqual(got[0].perplexity, null, '数でない値は null');
});

test('load と save は往復できる。保存できない storage は false で落とさない', () => {
  const st = memStorage();
  const list = EH.add([], { loss: 0.5, perplexity: 1.6, tokens: 7 }, 42);
  assert.strictEqual(EH.save(st, list), true);
  assert.strictEqual(EH.load(st)[0].loss, 0.5);

  const full = { getItem: () => null, setItem: () => { throw new Error('QuotaExceededError'); } };
  assert.strictEqual(EH.save(full, list), false, '容量の上限では false');
  const broken = { getItem: () => { throw new Error('denied'); } };
  assert.deepStrictEqual(EH.load(broken), [], '読めなければ空');
  assert.deepStrictEqual(EH.load(undefined), [], 'storage が無ければ空');
  assert.strictEqual(EH.save(undefined, list), false);
});

test('save は 20 件を超える配列を 20 件までにして書く', () => {
  const st = memStorage();
  const many = [];
  for (let i = 0; i < 30; i++) many.push({ loss: i });
  EH.save(st, many);
  assert.strictEqual(JSON.parse(st.data[EH.KEY]).length, 20);
});

test('describe は loss を必ず出し、値のある項目だけを足す', () => {
  const s = EH.describe({ loss: 1.23456, perplexity: 3.5, tokens: 99, at: null });
  assert.ok(s.startsWith('loss 1.2346'));
  assert.ok(s.includes('perplexity 3.5000'));
  assert.ok(s.includes('tokens 99'));
  assert.strictEqual(EH.describe({ perplexity: 1 }), '', '不正な一件は空文字');
});

test('画面: 履歴の欄があり、app.js は評価の完了で履歴を残して描く', () => {
  const html = fs.readFileSync(path.join(LEARN_DIR, 'index.html'), 'utf8');
  const app = fs.readFileSync(path.join(LEARN_DIR, 'app.js'), 'utf8');
  assert.ok(html.includes('id="eval-history"'), '一覧の欄');
  assert.ok(html.includes('id="eval-history-empty"'), '空の案内');
  const scriptAt = html.indexOf('/learn/static/eval_history.js');
  const appAt = html.indexOf('/learn/static/app.js');
  assert.ok(scriptAt > 0 && scriptAt < appAt, '履歴の部品は app.js より前に読む');
  assert.ok(app.includes('recordEvalHistory(r)'), '評価の完了で記録する');
  assert.ok(app.includes('EvalHistory.save('), '保存を通す');
});
