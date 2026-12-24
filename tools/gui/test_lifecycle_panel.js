// 成果物の段階の操作の入力の組み立て（gui/learn/lifecycle_panel.js）の試験。
// 確かめること: promote・rollback・gc（gc_plan に直る）の要求の形、必須の欄の欠けと空白、件数の型、不明な操作、欄の割り振りの表。
// 実行: node tools/gui/test_lifecycle_panel.js  成功時は「OK <件数>件」を出す。失敗時は内容を出して終了コード 1。
'use strict';
const path = require('path');
const assert = require('assert');

const P = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'lifecycle_panel.js'));
const build = P.buildLifecycleForm;

// {"責務":{"cases":"試験の名前と検査の関数の組を並べる"},"処理":["各ケースを順に実行し、失敗したら例外を投げる"],"引数":{},"戻り値":"なし","エラー":"失敗したケースの例外をそのまま上げる"}
const cases = [
  ['promote: 候補と正本のパスから要求を作る（空白は除く）', function () {
    assert.deepStrictEqual(build('promote', { candidate_dir: ' /a/cand ', canonical_dir: '/a/canon' }),
      { ok: true, req: { action: 'promote', candidate_dir: '/a/cand', canonical_dir: '/a/canon' } });
  }],
  ['rollback: 正本と退避先から要求を作る', function () {
    assert.deepStrictEqual(build('rollback', { canonical_dir: '/a/canon', backup_dir: '/a/bak' }),
      { ok: true, req: { action: 'rollback', canonical_dir: '/a/canon', backup_dir: '/a/bak' } });
  }],
  ['gc: 操作の名前は gc_plan に直り、一覧と件数を持つ', function () {
    assert.deepStrictEqual(build('gc', { artifact_dirs: ['/a/x'], keep_count: 3 }),
      { ok: true, req: { action: 'gc_plan', artifact_dirs: ['/a/x'], keep_count: 3 } });
  }],
  ['promote: 候補のパスが欠けると、欄の名前を入れた日本語の誤りを返す', function () {
    assert.deepStrictEqual(build('promote', { canonical_dir: '/a/canon' }),
      { ok: false, error: '候補のフォルダを入力してください' });
  }],
  ['rollback: 退避先が空白だけなら誤りを返す', function () {
    assert.deepStrictEqual(build('rollback', { canonical_dir: '/a/canon', backup_dir: '   ' }),
      { ok: false, error: '退避先のフォルダを入力してください' });
  }],
  ['gc: 件数が空・小数・負の数なら誤りを返す', function () {
    const msg = '保持する件数は 0 以上の整数で入力してください';
    assert.deepStrictEqual(build('gc', { artifact_dirs: '/a', keep_count: '' }), { ok: false, error: msg });
    assert.deepStrictEqual(build('gc', { artifact_dirs: '/a', keep_count: 1.5 }), { ok: false, error: msg });
    assert.deepStrictEqual(build('gc', { artifact_dirs: '/a', keep_count: -1 }), { ok: false, error: msg });
  }],
  ['gc: 件数は文字列の数字でも受け付け、数値にする', function () {
    assert.deepStrictEqual(build('gc', { artifact_dirs: '/a', keep_count: ' 2 ' }),
      { ok: true, req: { action: 'gc_plan', artifact_dirs: ['/a'], keep_count: 2 } });
  }],
  ['不明な操作（gc_apply など画面に無いもの）は誤りを返す', function () {
    assert.deepStrictEqual(build('gc_apply', { plan: {}, root: '/a' }),
      { ok: false, error: '操作は promote・rollback・gc のどれかを選んでください' });
  }],
  ['操作が空や未指定でも例外を投げず、誤りを返す', function () {
    assert.strictEqual(build(undefined, null).ok, false);
    assert.strictEqual(build('', {}).ok, false);
  }],
  ['values が辞書でなくても例外を投げず、必須の欄の誤りを返す', function () {
    assert.deepStrictEqual(build('promote', null),
      { ok: false, error: '候補のフォルダを入力してください' });
  }],
  ['formValues: 画面の三つの欄を操作ごとの要求の欄に割り振る', function () {
    assert.deepStrictEqual(P.formValues('promote', '/p', '/c', ''), { candidate_dir: '/p', canonical_dir: '/c' });
    assert.deepStrictEqual(P.formValues('rollback', '/c', '/b', ''), { canonical_dir: '/c', backup_dir: '/b' });
    assert.deepStrictEqual(P.formValues('gc', '/a', '', '4'), { artifact_dirs: '/a', keep_count: '4' });
    assert.deepStrictEqual(P.formValues('nope', 'x', 'y', 'z'), {});
  }],
];

let failed = 0;
for (const [name, fn] of cases) {
  try {
    fn();
  } catch (e) {
    failed += 1;
    console.error('FAIL: ' + name + '\n  ' + (e && e.message));
  }
}

if (failed > 0) {
  console.error('FAIL ' + failed + '件 / ' + cases.length + '件');
  process.exit(1);
}
console.log('OK ' + cases.length + '件');
