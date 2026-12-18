// 学習画面の配信先（W26）の到達の試験。学習画面の配信先の選択欄と書き出し先の欄が、
// サーバーの runtime_export の op（cli_pipeline の --export-target と同じ op）へ届くことを確かめる。
// 確かめること: (a) 選択欄の値が cli_pipeline.py の EXPORT_TARGETS と同じ、(b) 書き出し先の欄と配線（app.js）がある、
// (c) 選んだ配信先ごとに runtime_export の要求（target・model_dir・out_dir）になる、(d) 書き出し先が空なら呼ばない。
// 通信と画面は使わない（HTML と JS の文字列と純粋な関数だけを見る）。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const req = require('../../gui/learn/gguf_export_request.js');

const ROOT = path.resolve(__dirname, '..', '..');
const html = fs.readFileSync(path.join(ROOT, 'gui/learn/index.html'), 'utf8');
const appJs = fs.readFileSync(path.join(ROOT, 'gui/learn/app.js'), 'utf8');
const pipelinePy = fs.readFileSync(path.join(ROOT, 'core/cmd/mods/train/cli_pipeline.py'), 'utf8');

// {"責務":"HTML の配信先の選択欄（gguf-target）の値を取り出す","引数":{},"戻り値":"option の value の配列"}
function selectValues() {
  const m = html.match(/<select id="gguf-target">([\s\S]*?)<\/select>/);
  assert.ok(m, '配信先の選択欄（gguf-target）が無い');
  return [...m[1].matchAll(/<option value="([^"]+)"/g)].map((x) => x[1]);
}

test('配信先の選択欄の値は cli_pipeline の EXPORT_TARGETS と同じ', () => {
  const m = pipelinePy.match(/EXPORT_TARGETS = \(([^)]*)\)/);
  assert.ok(m, 'EXPORT_TARGETS が無い');
  const cli = [...m[1].matchAll(/"([^"]+)"/g)].map((x) => x[1]);
  assert.deepStrictEqual(selectValues(), cli);
});

test('書き出し先の欄と配線（click → exportGguf → callOp）がある', () => {
  assert.match(html, /<input id="gguf-out-dir"/);
  assert.match(html, /<input id="gguf-model-dir"/);
  assert.match(appJs, /getElementById\("gguf-export"\)\.addEventListener\("click", exportGguf\)/);
  assert.match(appJs, /callOp\(chk\.op, chk\.req\)/);
});

test('選んだ配信先ごとに runtime_export の要求になり、書き出し先が決まる', () => {
  for (const target of selectValues()) {
    const r = req.buildGgufExportRequest('./models/a', './exports/a', target);
    assert.strictEqual(r.ok, true);
    assert.strictEqual(r.op, 'runtime_export');
    assert.deepStrictEqual(r.req, { target, model_dir: './models/a', out_dir: './exports/a' });
  }
});

test('書き出し先が空なら、サーバーを呼ばずに案内を返す', () => {
  const r = req.buildGgufExportRequest('./models/a', '  ', 'lm_studio');
  assert.strictEqual(r.ok, false);
  assert.match(r.error, /書き出し先のフォルダが空です/);
});
