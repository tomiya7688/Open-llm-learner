// 学習画面の「学習の種類（ngram / gru）」の欄（X74）の試験。
// 確かめること: (a) 欄は ngram と gru の二つで、既定は ngram、(b) 欄の値を読んで train_all の要求の arch に入る、
// (c) 画面の配線（app.js）が欄の値を読んでいる、(d) 欄の並びと要求の検査（ARCHES）が一致している。
// 通信と画面は使わず、index.html の欄の定義と gui/learn の純粋な部品だけを見る。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const t = require('../../gui/learn/train_all_request.js');

const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');

// {"責務":"学習画面の index.html から、学習の種類の欄（select#trainall-arch）の開始タグと選択肢の値の一覧を取り出す","引数":{},"戻り値":"{tag, values}。tag は select の開始タグの文字列、values は option の value の配列（記載の順）"}
function readArchSelect() {
  const html = fs.readFileSync(path.join(LEARN_DIR, 'index.html'), 'utf8');
  const m = html.match(/<select id="trainall-arch"[^>]*>([\s\S]*?)<\/select>/);
  assert.ok(m, '学習の種類の欄（select#trainall-arch）が index.html にある');
  const tag = m[0].slice(0, m[0].indexOf('>') + 1);
  const values = [...m[1].matchAll(/<option value="([^"]*)"/g)].map((x) => x[1]);
  return { tag, values };
}

test('欄は ngram と gru の二つで、並びは ngram が先（既定は ngram）', () => {
  const { tag, values } = readArchSelect();
  assert.deepStrictEqual(values, ['ngram', 'gru']);
  assert.doesNotMatch(tag, /\bselected\b/, '既定の選択を明示しない（先頭の ngram が既定になる）');
});

test('欄の既定値（先頭の選択肢）を読んで要求に入れると、arch は ngram になる', () => {
  const { values } = readArchSelect();
  const base = { dataset: './data/c.txt', outDir: './models/a', packageDir: './pkg/a' };
  const r = t.buildTrainAllRequest({ ...base, arch: values[0] });
  assert.strictEqual(r.ok, true);
  assert.strictEqual(r.req.arch, 'ngram');
});

test('gru を選んだ時は、要求の arch が gru になる', () => {
  const base = { dataset: './data/c.txt', outDir: './models/a', packageDir: './pkg/a' };
  const r = t.buildTrainAllRequest({ ...base, arch: 'gru' });
  assert.strictEqual(r.ok, true);
  assert.strictEqual(r.req.arch, 'gru');
  assert.strictEqual(r.op, 'train_all');
});

test('画面の配線は欄の値（trainall-arch）を読み、要求の arch に渡している', () => {
  const app = fs.readFileSync(path.join(LEARN_DIR, 'app.js'), 'utf8');
  assert.match(app, /arch:\s*document\.getElementById\("trainall-arch"\)\.value/);
});

test('欄の選択肢と要求の検査の一覧（ARCHES）が一致している', () => {
  const { values } = readArchSelect();
  assert.deepStrictEqual([...t.ARCHES], values);
});
