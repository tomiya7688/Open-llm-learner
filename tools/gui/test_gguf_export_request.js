// 学習画面の「GGUF に書き出す」（W20）の要求の試験。gui/learn/gguf_export_request.js の純粋な関数を確かめる（通信と画面は使わない）。
// 確かめること: (a) 成果物のフォルダが空なら呼ばずに案内が出る、(b) 書き出し先が空なら案内が出る、
// (c) 通る時は runtime_export の要求（target・model_dir・out_dir）になる、(d) 未知の形式は ollama になる、
// (e) 失敗の理由は ggufFailureText で日本語の案内になる（n-gram の理由）。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const req = require('../../gui/learn/gguf_export_request.js');
const gfx = require('../../gui/learn/gguf_failure_text.js');

test('成果物のフォルダが空なら、呼ばずに案内を返す', () => {
  const r = req.buildGgufExportRequest('   ', './exports', 'ollama');
  assert.strictEqual(r.ok, false);
  assert.match(r.error, /成果物のフォルダが空です/);
  assert.strictEqual(req.buildGgufExportRequest(null, './exports', 'ollama').ok, false);
});

test('書き出し先が空なら、呼ばずに案内を返す', () => {
  const r = req.buildGgufExportRequest('./models/a', '', 'ollama');
  assert.strictEqual(r.ok, false);
  assert.match(r.error, /書き出し先のフォルダが空です/);
});

test('通る時は runtime_export の要求になり、前後の空白は除かれる', () => {
  const r = req.buildGgufExportRequest('  ./models/a  ', ' ./exports/a ', 'lm_studio');
  assert.strictEqual(r.ok, true);
  assert.strictEqual(r.op, 'runtime_export');
  assert.deepStrictEqual(r.req, { target: 'lm_studio', model_dir: './models/a', out_dir: './exports/a' });
});

test('未知の形式は ollama になる', () => {
  const r = req.buildGgufExportRequest('./models/a', './exports/a', 'unknown');
  assert.strictEqual(r.req.target, 'ollama');
});

test('n-gram の成果物を書き出した時の失敗の理由は、GGUF を作れない旨の案内になる', () => {
  const serverReason = 'GGUF にできない成果物のため、書き出しを拒否します: 成果物のフォルダに config.json と model.pt（または疎な保存の sparse.pt）がありません';
  assert.match(gfx.ggufFailureText(serverReason), /n-gram の成果物では GGUF は作れません/);
});
