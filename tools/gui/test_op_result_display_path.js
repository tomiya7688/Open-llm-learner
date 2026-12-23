// 学習画面の操作結果の表示経路（gui/learn/op_result_view.js の formatOpResult）の試験。
// 確かめること: (a) オブジェクトの結果にキー名が出る、(b) 文字列・配列・null・undefined で例外を投げない、
// (c) null や空のオブジェクトでも空でない文字列を返す、(d) null の欄で undefined と出ない、
// (e) 同じ入力で同じ出力になる、(f) 日本語の値をそのまま保つ、(g) app.js の呼び出し箇所が残っている。
// 通信・画面・外部の状態は使わない。
// 実行: node tools/gui/test_op_result_display_path.js（全件成功で終了コード 0、失敗があれば 1）
'use strict';
const fs = require('node:fs');
const path = require('node:path');

const VIEW = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'op_result_view.js'));
const APP_JS = path.join(__dirname, '..', '..', 'gui', 'learn', 'app.js');

// {"責務":{"check":"一件の試験を実行し、ok または not ok の行を出す"},
//  "処理":["試験関数を実行する","成功なら ok 行、例外なら not ok 行を出して失敗数を増やす"],
//  "引数":{"name":"試験名","fn":"試験の関数"},"戻り値":"なし",
//  "エラー":"試験関数の例外は捕まえて not ok として数える",
//  "副作用":"標準出力へ行を書き、失敗数を更新する","補足":"失敗があれば終了コードを 1 にする"}
let total = 0;
let failed = 0;
function check(name, fn) {
  total += 1;
  try {
    fn();
    console.log('ok ' + total + ' - ' + name);
  } catch (e) {
    failed += 1;
    console.log('not ok ' + total + ' - ' + name + ': ' + String(e && e.message ? e.message : e));
  }
}

check('オブジェクトの結果に操作のキー名が含まれる', () => {
  const out = VIEW.formatOpResult('utility_evacuation_plan', { total_bytes: 123, budget_gb: 4.5 });
  if (!out.includes('total_bytes')) { throw new Error('total_bytes が無い: ' + out); }
  if (!out.includes('budget_gb')) { throw new Error('budget_gb が無い: ' + out); }
  if (!out.includes('utility_evacuation_plan')) { throw new Error('操作名の見出しが無い'); }
});

check('文字列の結果で例外を投げず、文字列を返す', () => {
  const out = VIEW.formatOpResult('op_a', 'some text');
  if (typeof out !== 'string') { throw new Error('文字列ではない'); }
});

check('配列の結果で例外を投げず、文字列を返す', () => {
  const out = VIEW.formatOpResult('op_a', [1, 2, 3]);
  if (typeof out !== 'string' || out.length === 0) { throw new Error('空または文字列ではない'); }
});

check('null と undefined で空でない文字列を返す', () => {
  const a = VIEW.formatOpResult('op_a', null);
  const b = VIEW.formatOpResult('op_a', undefined);
  if (typeof a !== 'string' || a.length === 0) { throw new Error('null の結果が空'); }
  if (typeof b !== 'string' || b.length === 0) { throw new Error('undefined の結果が空'); }
});

check('空のオブジェクトで空でない文字列を返す', () => {
  const out = VIEW.formatOpResult('op_a', {});
  if (typeof out !== 'string' || out.length === 0) { throw new Error('空の結果'); }
});

check('null の欄があっても出力に undefined と出ない', () => {
  const out = VIEW.formatOpResult('op_a', { note: null, count: 2 });
  if (out.includes('undefined')) { throw new Error('undefined が含まれる: ' + out); }
  if (!out.includes('note')) { throw new Error('note のキーが無い'); }
});

check('同じ入力に対して同じ出力を返す（決定的）', () => {
  const input = { x: 1, items: [1, 2, 3, 4, 5, 6, 7], nested: { a: 1 } };
  const first = VIEW.formatOpResult('op_b', input);
  const second = VIEW.formatOpResult('op_b', input);
  if (first !== second) { throw new Error('出力が一致しない'); }
});

check('日本語の値をそのまま保つ', () => {
  const out = VIEW.formatOpResult('op_c', { 状態: '学習中です' });
  if (!out.includes('学習中です')) { throw new Error('日本語の値が失われた: ' + out); }
  if (!out.includes('状態')) { throw new Error('日本語のキーが失われた: ' + out); }
});

check('app.js の表示経路の呼び出し箇所が残っている', () => {
  const src = fs.readFileSync(APP_JS, 'utf8');
  if (!src.includes('opResultView.formatOpResult("utility_evacuation_plan", payload)')) {
    throw new Error('呼び出し箇所が見つからない');
  }
});

console.log(failed === 0 ? 'OK ' + total + '件' : 'NG ' + failed + '件失敗 / ' + total + '件');
process.exit(failed === 0 ? 0 : 1);
