// Neo の結果の日本語の表示文（gui/learn/neo_text.js）の試験。
// 成功・失敗・空の入力・非オブジェクトの例外を確かめる。
// 実行: node tools/gui/test_neo_text.js  成功時は「OK <件数>件」を出す。失敗時は内容を出して終了コード 1。
'use strict';
const path = require('path');
const assert = require('assert');

const T = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'neo_text.js'));
const neoCallText = T.neoCallText;

// {"責務":{"cases":"試験の名前と検査の関数の組を並べる"},"処理":["各ケースを順に実行し、失敗したら例外を投げる"],"引数":{},"戻り値":"なし","エラー":"失敗したケースの例外をそのまま上げる"}
const cases = [
  ['成功の結果は種類と値の要点を出す', function () {
    assert.strictEqual(neoCallText({ ok: true, value: '完了' }),
      '種類: 成功\n結果の要点: 完了');
  }],
  ['成功で値が数なら JSON で出す', function () {
    assert.strictEqual(neoCallText({ ok: true, value: 3 }),
      '種類: 成功\n結果の要点: 3');
  }],
  ['成功で値が無ければ「なし」を出す', function () {
    assert.strictEqual(neoCallText({ ok: true }),
      '種類: 成功\n結果の要点: なし');
  }],
  ['失敗の結果は失敗の種類と説明を出す', function () {
    assert.strictEqual(neoCallText({ ok: false, error: 'not_allowed', message: '許可されていない名前です: x' }),
      '種類: 失敗（not_allowed）\n結果の要点: 許可されていない名前です: x');
  }],
  ['失敗で種類が無ければ「なし」を出す', function () {
    assert.strictEqual(neoCallText({ ok: false, message: '説明' }),
      '種類: 失敗（なし）\n結果の要点: 説明');
  }],
  ['値が配列でも JSON で出す', function () {
    assert.strictEqual(neoCallText({ ok: true, value: [1, 2] }),
      '種類: 成功\n結果の要点: [1,2]');
  }],
  ['null と undefined は結果なしを返す', function () {
    assert.strictEqual(neoCallText(null), '結果はありません');
    assert.strictEqual(neoCallText(undefined), '結果はありません');
  }],
  ['表示できるキーが無い空の辞書は結果なしを返す', function () {
    assert.strictEqual(neoCallText({}), '結果はありません');
  }],
  ['配列は例外になる', function () {
    assert.throws(function () { neoCallText([1]); }, /neo_call の結果はオブジェクトで指定してください/);
  }],
  ['文字列や数は例外になる', function () {
    assert.throws(function () { neoCallText('x'); }, /neo_call の結果はオブジェクトで指定してください/);
    assert.throws(function () { neoCallText(5); }, /neo_call の結果はオブジェクトで指定してください/);
  }],
];

let passed = 0;
for (const [name, fn] of cases) {
  try {
    fn();
    passed += 1;
  } catch (err) {
    console.error('NG: ' + name);
    console.error(err && err.message ? err.message : err);
    process.exit(1);
  }
}
console.log('OK ' + passed + '件');
