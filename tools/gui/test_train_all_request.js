// 学習画面の train-all（W25）の要求と結果の表示文の試験。gui/learn/train_all_request.js の純粋な関数を確かめる（通信と画面は使わない）。
// 確かめること: (a) 必須の欄が空なら呼ばずに案内が出る、(b) 通る時は train_all の要求になる（配信なし）、
// (c) 配信の形式を選んだのに書き出し先が無いと案内が出る、(d) 成功の結果は成功の文と成果物の場所を出す、
// (e) 失敗の結果は止まった手順の名前と理由を出す。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const t = require('../../gui/learn/train_all_request.js');

const base = { dataset: ' ./data/c.txt ', outDir: './models/a', packageDir: './pkg/a', arch: 'ngram', exportTarget: '', exportDir: '' };

test('必須の欄が空なら、呼ばずに案内を返す', () => {
  assert.strictEqual(t.buildTrainAllRequest({ ...base, dataset: '  ' }).ok, false);
  assert.match(t.buildTrainAllRequest({ ...base, dataset: '' }).error, /テキストのファイル/);
  assert.match(t.buildTrainAllRequest({ ...base, outDir: '' }).error, /成果物のフォルダ/);
  assert.match(t.buildTrainAllRequest({ ...base, packageDir: '' }).error, /パッケージのフォルダ/);
});

test('配信なしの時は train_all の要求になり、前後の空白は除かれ、配信の項目は入らない', () => {
  const r = t.buildTrainAllRequest(base);
  assert.strictEqual(r.ok, true);
  assert.strictEqual(r.op, 'train_all');
  assert.deepStrictEqual(r.req, { dataset: './data/c.txt', out_dir: './models/a', package_dir: './pkg/a', arch: 'ngram' });
});

test('配信の形式を選んだのに書き出し先が無いと、呼ばずに案内を返す', () => {
  const r = t.buildTrainAllRequest({ ...base, exportTarget: 'ollama', exportDir: ' ' });
  assert.strictEqual(r.ok, false);
  assert.match(r.error, /配信の書き出し先/);
});

test('配信の形式と書き出し先が両方あれば、要求に入る。未知の arch は ngram になる', () => {
  const r = t.buildTrainAllRequest({ ...base, arch: 'xx', exportTarget: 'lm_studio', exportDir: './exports/a' });
  assert.strictEqual(r.ok, true);
  assert.strictEqual(r.req.arch, 'ngram');
  assert.strictEqual(r.req.export_target, 'lm_studio');
  assert.strictEqual(r.req.export_dir, './exports/a');
});

test('時間帯の欄が空なら window は要求に入らない（従来どおり）', () => {
  const r = t.buildTrainAllRequest({ ...base, window: '  ' });
  assert.strictEqual(r.ok, true);
  assert.strictEqual('window' in r.req, false);
});

test('時間帯の欄に 開始-終了 を入れると、前後の空白を除いて要求の window に入る', () => {
  const r = t.buildTrainAllRequest({ ...base, window: ' 22-7 ' });
  assert.strictEqual(r.ok, true);
  assert.strictEqual(r.req.window, '22-7');
});

test('時間帯の形や範囲が誤りなら、呼ばずに案内を返す', () => {
  assert.strictEqual(t.buildTrainAllRequest({ ...base, window: '22時' }).ok, false);
  assert.strictEqual(t.buildTrainAllRequest({ ...base, window: '24-3' }).ok, false);
  assert.strictEqual(t.buildTrainAllRequest({ ...base, window: '5-5' }).ok, false);
  assert.match(t.buildTrainAllRequest({ ...base, window: '22-x' }).error, /開始-終了/);
});

test('時間帯の誤りは、理由の文を案内として返し、要求には入らない（Z92）', () => {
  assert.match(t.parseWindowText('24-3').error, /0〜23/);
  assert.match(t.parseWindowText('5-5').error, /別の時/);
  const r = t.buildTrainAllRequest({ ...base, window: '24-3' });
  assert.strictEqual(r.ok, false);
  assert.strictEqual('window' in (r.req || {}), false);
});

test('parseWindowText は空を有効（値は空文字）として返す', () => {
  assert.deepStrictEqual(t.parseWindowText(''), { ok: true, value: '', error: '' });
  assert.deepStrictEqual(t.parseWindowText(undefined), { ok: true, value: '', error: '' });
  assert.strictEqual(t.parseWindowText('0-23').ok, true);
});

test('成功の結果は成功の文と成果物・パッケージ・配信の場所を出す', () => {
  const s = t.summarizeTrainAll({ ok: true, steps: [], artifacts: { model_dir: './models/a', package_dir: './pkg/a', export_dir: null } });
  assert.strictEqual(s.ok, true);
  assert.match(s.lines[0], /完了しました/);
  assert.ok(s.lines.some((l) => l.includes('./models/a')));
  assert.ok(s.lines.some((l) => l === '配信の場所: 配信なし'));
});

test('失敗の結果は、止まった手順の名前と理由を出す', () => {
  const s = t.summarizeTrainAll({ ok: false, steps: [{ op: 'ngram_train', ok: true }, { op: 'package_build', ok: false, error: '書けません' }] });
  assert.strictEqual(s.ok, false);
  assert.match(s.lines[0], /途中で失敗しました（package_build の段階）: 書けません/);
});
