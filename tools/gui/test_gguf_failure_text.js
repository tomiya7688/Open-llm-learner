// 学習画面の GGUF 書き出しの失敗の理由（W20）の試験。gui/learn/gguf_failure_text.js の純粋な関数を確かめる（通信と画面は使わない）。
// 確かめること: (a) n-gram（model.pt が無い）の理由が日本語の案内になる、(b) 既知の理由は案内の文になる、
// (c) 未知の理由はそのまま添えられる、(d) 空・null は理由が返らなかった旨の文になる。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const gfx = require('../../gui/learn/gguf_failure_text.js');

test('n-gram の成果物（model.pt が無い）の理由は、GGUF を作れない旨の日本語になる', () => {
  const reason = '成果物のフォルダに config.json と model.pt（または疎な保存の sparse.pt）がありません（train で作った out_dir を指定してください）';
  const text = gfx.ggufFailureText('GGUF にできない成果物のため、書き出しを拒否します: ' + reason);
  assert.match(text, /n-gram の成果物では GGUF は作れません/);
});

test('GGUF にできない成果物の理由は、書き出しを拒否した旨の案内になる', () => {
  const text = gfx.ggufFailureText('GGUF にできない成果物のため、書き出しを拒否します: 別の理由');
  assert.match(text, /書き出しを拒否しました/);
  assert.match(text, /llama の構造/);
});

test('torch が無い時と GGUF が複数ある時の理由は、それぞれの案内になる', () => {
  assert.match(gfx.ggufFailureText('GGUF を作れません（torch が使えません）: No module named torch'), /torch が使えない/);
  assert.match(gfx.ggufFailureText('model_dir に .gguf が複数あります。一つにしてください: a.gguf, b.gguf'), /GGUF が複数/);
});

test('未知の理由はそのまま添えられ、空の理由は理由が返らなかった旨になる', () => {
  assert.strictEqual(gfx.ggufFailureText('  想定外の理由  '), 'GGUF の書き出しに失敗しました: 想定外の理由');
  assert.match(gfx.ggufFailureText(''), /理由が返されませんでした/);
  assert.match(gfx.ggufFailureText(null), /理由が返されませんでした/);
});
