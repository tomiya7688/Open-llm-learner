// gui/chat の回答の複数案（U2010）の試験。案の数の丸め、送信の要求の形、案の一覧の取り出し、画面の部品の有無を確かめる。
// app.js は vm で読み、純粋な関数だけを取り出す（test_chat_history.js と同じ方式）。ブラウザや通信は使わない。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');
const APP_SRC = fs.readFileSync(path.join(CHAT_DIR, 'app.js'), 'utf8');
const HTML = fs.readFileSync(path.join(CHAT_DIR, 'index.html'), 'utf8');
const CSS = fs.readFileSync(path.join(CHAT_DIR, 'style.css'), 'utf8');

/**
 * {"責務":"何をしても例外にならない偽の DOM の要素を返す（初期化の処理を流すため）","戻り値":"Proxy（関数としても呼べる）"}
 */
function stub() {
  const fn = () => {};
  const p = new Proxy(fn, {
    get(t, k) {
      if (k === Symbol.toPrimitive) { return () => ''; }
      return p;
    },
    set() { return true; },
    apply() { return p; },
  });
  return p;
}

/**
 * {"責務":"app.js を vm で読み、純粋な関数を取り出す","戻り値":"module.exports の中身","副作用":"なし"}
 */
function loadExports() {
  const sandbox = { module: { exports: {} }, window: stub(), document: stub(), fetch: stub() };
  vm.createContext(sandbox);
  vm.runInContext(APP_SRC, sandbox, { filename: 'app.js' });
  return sandbox.module.exports;
}

const EXP = loadExports();
// vm の中で作られた値は別の realm なので、比べる前に通常の値へ直す
const plain = (v) => JSON.parse(JSON.stringify(v));

test('案の数は 1 から 3 に丸め、数でない時は 1 にする', () => {
  assert.strictEqual(EXP.altBodyCount(2), 2);
  assert.strictEqual(EXP.altBodyCount(0), 1);
  assert.strictEqual(EXP.altBodyCount(-5), 1);
  assert.strictEqual(EXP.altBodyCount(7), 3);
  assert.strictEqual(EXP.altBodyCount('2'), 1);
  assert.strictEqual(EXP.altBodyCount(NaN), 1);
  assert.strictEqual(EXP.altBodyCount(2.9), 2);
});

test('案が一つの送信は従来の要求の形（alternatives を含まない）', () => {
  assert.deepStrictEqual(plain(EXP.altBody('こんにちは', 1)), { kind: 'text', text: 'こんにちは' });
  assert.strictEqual('alternatives' in EXP.altBody('a', 1), false);
});

test('案が二つ以上の送信は alternatives を足す', () => {
  assert.deepStrictEqual(plain(EXP.altBody('a', 3)), { kind: 'text', text: 'a', alternatives: 3 });
  assert.deepStrictEqual(plain(EXP.altBody('a', 2)), { kind: 'text', text: 'a', alternatives: 2 });
});

test('案の一覧は二つ以上の文字列の配列の時だけ取り出す', () => {
  assert.deepStrictEqual(plain(EXP.altList({ text: 'a', alternatives: ['a', 'b'] })), ['a', 'b']);
  assert.strictEqual(EXP.altList({ text: 'a' }), null);
  assert.strictEqual(EXP.altList({ text: 'a', alternatives: ['a'] }), null);
  assert.strictEqual(EXP.altList({ text: 'a', alternatives: ['a', 3] }), null);
  assert.strictEqual(EXP.altList(null), null);
});

test('画面に案の数の選び物と、既定の 1 案がある', () => {
  assert.match(HTML, /<select id="alt-count"/);
  assert.match(HTML, /<option value="1" selected>/);
  assert.match(HTML, /<option value="3">/);
});

test('案の切替の見た目の規則がある（押した案を太字と下線で示す）', () => {
  assert.match(CSS, /\.alt-switch\s*\{/);
  assert.match(CSS, /\.alt-btn\[aria-pressed="true"\]/);
});
