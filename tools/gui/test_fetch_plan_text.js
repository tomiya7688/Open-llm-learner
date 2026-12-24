// モデル取得計画の日本語の表示文（gui/learn/fetch_plan_text.js）の試験。
// 取得元・容量（GB・小数第1位）・空き容量との比較、欠けた値と非オブジェクトの例外を確かめる。
// 実行: node tools/gui/test_fetch_plan_text.js  成功時は「OK <件数>件」を出す。失敗時は内容を出して終了コード 1。
'use strict';
const path = require('path');
const assert = require('assert');

const T = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'fetch_plan_text.js'));
const fetchPlanText = T.fetchPlanText;

// {"責務":{"cases":"試験の名前と検査の関数の組を並べる"},"処理":["各ケースを順に実行し、失敗したら例外を投げる"],"引数":{},"戻り値":"なし","エラー":"失敗したケースの例外をそのまま上げる"}
const cases = [
  ['取得元だけの計画は容量と比較を不明にする', function () {
    assert.strictEqual(fetchPlanText({ repo: 'owner/model', filename: 'a.safetensors', dest_dir: '/m', revision: 'main' }),
      '取得元: owner/model\n容量: 不明\n空き容量との比較: 不明');
  }],
  ['容量が GB の小数第1位で出る', function () {
    assert.strictEqual(fetchPlanText({ repo: 'o/m', size_bytes: 1500000000 }),
      '取得元: o/m\n容量: 1.5 GB\n空き容量との比較: 不明');
  }],
  ['空き容量が足りれば「足りる」', function () {
    assert.strictEqual(fetchPlanText({ repo: 'o/m', size_bytes: 2000000000, free_bytes: 5000000000 }),
      '取得元: o/m\n容量: 2.0 GB\n空き容量との比較: 足りる');
  }],
  ['空き容量が足りなければ「足りない」', function () {
    assert.strictEqual(fetchPlanText({ repo: 'o/m', size_bytes: 5000000000, free_bytes: 2000000000 }),
      '取得元: o/m\n容量: 5.0 GB\n空き容量との比較: 足りない');
  }],
  ['容量と空きが同じなら足りる扱いにする', function () {
    assert.strictEqual(fetchPlanText({ repo: 'o/m', size_bytes: 1000000000, free_bytes: 1000000000 }),
      '取得元: o/m\n容量: 1.0 GB\n空き容量との比較: 足りる');
  }],
  ['容量が 0 なら 0.0 GB と出す', function () {
    assert.strictEqual(fetchPlanText({ repo: 'o/m', size_bytes: 0, free_bytes: 0 }),
      '取得元: o/m\n容量: 0.0 GB\n空き容量との比較: 足りる');
  }],
  ['負や文字列の容量は不明として扱う', function () {
    assert.strictEqual(fetchPlanText({ repo: 'o/m', size_bytes: -1, free_bytes: 10 }),
      '取得元: o/m\n容量: 不明\n空き容量との比較: 不明');
    assert.strictEqual(fetchPlanText({ repo: 'o/m', size_bytes: '5', free_bytes: 10 }),
      '取得元: o/m\n容量: 不明\n空き容量との比較: 不明');
  }],
  ['取得元が無ければ不明と出す', function () {
    assert.strictEqual(fetchPlanText({}),
      '取得元: 不明\n容量: 不明\n空き容量との比較: 不明');
  }],
  ['null は例外になる', function () {
    assert.throws(function () { fetchPlanText(null); }, /取得計画はオブジェクトで指定してください/);
  }],
  ['配列や文字列は例外になる', function () {
    assert.throws(function () { fetchPlanText([]); }, /取得計画はオブジェクトで指定してください/);
    assert.throws(function () { fetchPlanText('owner/model'); }, /取得計画はオブジェクトで指定してください/);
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
