// gui/chat/response_notes.js（W15）の試験。応答の文から Markdown 警告（W09）を分け、注記の位置（W10）と並べる純粋な関数を確かめる。
// 確かめること: (a) 警告の無い文は本文をそのまま返す、(b) 末尾の警告を分けて本文は変えない、(c) 本文中の同じ区切りに惑わされない、
// (d) 型が違う文は空を返す、(e) 注記の位置は正しい一件だけ行になる、(f) 字数はコードポイントで数える、(g) 警告の行は先頭に並ぶ、
// (h) positions が列でなければ注記の位置の行は出ない、(i) buildResponseNotes は本文と行をまとめて返す。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const notes = require('../../gui/chat/response_notes.js');

// {"責務":"警告の区切りを付けた応答の文を作る（serve_openai.add_markdown_warning と同じ形）","引数":{"body":"本文","warning":"警告の文"},"戻り値":"応答の文"}
function withWarning(body, warning) {
  return body + '\n\n[表示の注意] ' + warning;
}

// {"責務":"警告の無い文は本文として、そのまま返す（本文は変えない）"}
test('警告の無い文は本文をそのまま返し、警告は空', () => {
  const text = '# 見出し\n\n本文です。\n\n- 項目';
  const r = notes.splitMarkdownWarning(text);
  assert.strictEqual(r.body, text);
  assert.strictEqual(r.warning, '');
});

// {"責務":"末尾の警告を分けて、本文は警告より前の文と一字も違わないことを確かめる"}
test('末尾の警告を分け、本文は警告より前と一字も違わない', () => {
  const body = '表の例:\n\n| a | b |\n|---|';
  const r = notes.splitMarkdownWarning(withWarning(body, '表の列数が合いません'));
  assert.strictEqual(r.body, body);
  assert.strictEqual(r.warning, '表の列数が合いません');
});

// {"責務":"本文の中に同じ区切りがあっても、最後に付け足された警告を採ることを確かめる"}
test('本文中の区切りに惑わされず、最後の警告を採る', () => {
  const inner = 'a\n\n[表示の注意] 本文の一部';
  const r = notes.splitMarkdownWarning(withWarning(inner, '未閉のコードブロック'));
  assert.strictEqual(r.body, inner);
  assert.strictEqual(r.warning, '未閉のコードブロック');
});

// {"責務":"文字列でない値は空の本文・空の警告として扱う"}
test('型が違う文は空の本文と空の警告を返す', () => {
  for (const v of [null, undefined, 1, {}, []]) {
    const r = notes.splitMarkdownWarning(v);
    assert.deepStrictEqual(r, { body: '', warning: '' });
  }
});

// {"責務":"注記の位置は正しい一件だけ行になり、警告の行は先頭に並ぶことを確かめる"}
test('警告の行は先頭、注記の位置は正しい一件だけ行になる', () => {
  const lines = notes.noteLines('abc一二三', '警告A', [
    { term: '一二', position: 5 },
    { term: '', position: 1 },        // 空の語は除く
    { term: 'x', position: -1 },      // 負の位置は除く
    { term: 'y', position: 1.5 },     // 整数でない位置は除く
    { term: 'z', position: 99 },      // 本文を超える位置は除く
    'not-object',                     // 辞書でない一件は除く
  ]);
  assert.deepStrictEqual(lines, [
    '表示の注意: 警告A',
    '注記の位置: 「一二」の後ろ（先頭から 5 字）',
  ]);
});

// {"責務":"位置の上限は字数（コードポイント）で判定することを確かめる（W10 の position と同じ単位）"}
test('字数はコードポイントで数え、絵文字 1 字は 1 として扱う', () => {
  const body = '😀abc'; // コードポイント 4 字・UTF-16 5 単位
  const ok = notes.noteLines(body, '', [{ term: 'c', position: 4 }]);
  assert.strictEqual(ok.length, 1, '末尾の位置 4 は許す');
  const ng = notes.noteLines(body, '', [{ term: 'c', position: 5 }]);
  assert.deepStrictEqual(ng, [], '5 は字数を超えるので除く');
});

// {"責務":"警告も注記の位置も無い時は行を作らない"}
test('警告も注記の位置も無ければ行は空', () => {
  assert.deepStrictEqual(notes.noteLines('本文', '', []), []);
  assert.deepStrictEqual(notes.noteLines('本文', '', undefined), []);
});

// {"責務":"positions が列でない時は注記の位置の行を出さず、警告だけを出す"}
test('positions が列でなければ注記の位置は出さず、警告だけ出る', () => {
  const lines = notes.noteLines('本文', '警告B', { term: '本', position: 1 });
  assert.deepStrictEqual(lines, ['表示の注意: 警告B']);
});

// {"責務":"本文が変わらないことを、警告の有無と注記の位置の有無の両方で確かめる"}
test('buildResponseNotes は本文を変えず、行をまとめて返す', () => {
  const body = '## 題\n\n本文 abc';
  const withW = notes.buildResponseNotes(withWarning(body, '注意'), [{ term: 'abc', position: 11 }]);
  assert.strictEqual(withW.body, body);
  assert.deepStrictEqual(withW.lines, [
    '表示の注意: 注意',
    '注記の位置: 「abc」の後ろ（先頭から 11 字）',
  ]);

  const plain = notes.buildResponseNotes(body, undefined);
  assert.strictEqual(plain.body, body);
  assert.deepStrictEqual(plain.lines, []);
});

// {"責務":"警告の行が出るのは、本文に警告の区切りがある時だけであることを確かめる"}
test('区切りの無い応答は警告の行を作らない', () => {
  const r = notes.buildResponseNotes('普通の応答', []);
  assert.deepStrictEqual(r, { body: '普通の応答', lines: [] });
});
