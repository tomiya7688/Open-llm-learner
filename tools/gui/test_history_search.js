// gui/chat/history_search.js（U2905）の試験。会話履歴の中から検索語を含む発言を探す純粋な関数を確かめる。
// 確かめること: (a) 一致の位置・役割・抜粋が返る、(b) 大文字小文字を区別しない、(c) 一致が無ければ空の列、
// (d) 空の query は拒否される、(e) history が列でない時は拒否される、(f) 抜粋は一致の前後 20 文字まで、
// (g) 画面の検索欄・結果の一覧・script の配線が index.html と app.js にある。通信と DOM は使わない。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const search = require('../../gui/chat/history_search.js');

const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');
const HTML = fs.readFileSync(path.join(CHAT_DIR, 'index.html'), 'utf8');
const APP_SRC = fs.readFileSync(path.join(CHAT_DIR, 'app.js'), 'utf8');

const HISTORY = [
  { role: 'user', text: 'Python の関数について教えて' },
  { role: 'bot', text: 'Python では def で関数を書きます。' },
  { role: 'user', text: '別の話題です' },
];

test('一致した発言の位置・役割・抜粋が返る', () => {
  const hits = search.searchHistory(HISTORY, '関数');
  assert.strictEqual(hits.length, 2);
  assert.deepStrictEqual(hits[0].index, 0);
  assert.strictEqual(hits[0].role, 'user');
  assert.strictEqual(hits[1].index, 1);
  assert.strictEqual(hits[1].role, 'bot');
  assert.ok(hits[1].excerpt.includes('関数'));
});

test('大文字小文字を区別しない', () => {
  const hits = search.searchHistory(HISTORY, 'python');
  assert.deepStrictEqual(hits.map((h) => h.index), [0, 1]);
  const upper = search.searchHistory(HISTORY, 'PYTHON');
  assert.strictEqual(upper.length, 2);
});

test('一致が無ければ空の列を返す', () => {
  assert.deepStrictEqual(search.searchHistory(HISTORY, '存在しない語'), []);
  assert.deepStrictEqual(search.searchHistory([], '関数'), []);
});

test('空の query は Error になる（空文字・空白だけ）', () => {
  assert.throws(() => search.searchHistory(HISTORY, ''), Error);
  assert.throws(() => search.searchHistory(HISTORY, '   '), Error);
  assert.throws(() => search.searchHistory(HISTORY, undefined), Error);
});

test('history が列でない時は Error になる', () => {
  assert.throws(() => search.searchHistory(null, '関数'), Error);
  assert.throws(() => search.searchHistory({ role: 'user', text: '関数' }, '関数'), Error);
});

test('抜粋は一致の前後 20 文字までに切られる', () => {
  const long = 'あ'.repeat(50) + 'ターゲット' + 'い'.repeat(50);
  const hits = search.searchHistory([{ role: 'user', text: long }], 'ターゲット');
  assert.strictEqual(hits.length, 1);
  assert.strictEqual(hits[0].excerpt, 'あ'.repeat(20) + 'ターゲット' + 'い'.repeat(20));
});

test('画面の検索欄・結果の一覧・script の配線が index.html と app.js にある', () => {
  assert.ok(HTML.includes('id="assist-history-query"'));
  assert.ok(HTML.includes('id="assist-history-list"'));
  assert.ok(HTML.includes('src="/static/history_search.js"'));
  assert.ok(APP_SRC.includes('oll.chat.history.v1') || APP_SRC.includes('HISTORY_KEY'));
  assert.ok(APP_SRC.includes('searchHistory('));
  assert.ok(APP_SRC.includes('assist-history-query'));
});
