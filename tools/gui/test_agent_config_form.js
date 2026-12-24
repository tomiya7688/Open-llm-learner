// gui/agent/agent_config_form.js の純粋な関数の試験（A101）。ブラウザを使わず、node だけで回す。
// 確かめること: configRequestText が設定と記録の有無を日本語の行にすること、不正な結果を案内の一行にすること、buildRequest が空の欄を拒むこと。
'use strict';
const { test } = require('node:test');
const assert = require('node:assert');
const api = require('../../gui/agent/agent_config_form.js');

// {"責務":"configRequestText の一行目と二行目を取り出す小さな補助","引数":{"lines":"行の配列"},"戻り値":"行の配列","副作用":"なし"}
function lineOf(lines, i) { return lines[i]; }

test('設定だけの結果は、設定の行と記録を書かない行の二行になる', () => {
  const lines = api.configRequestText({ config: '/cfg/runs/night.json' });
  assert.deepStrictEqual(lines, ['設定ファイル: /cfg/runs/night.json', '行動の記録: 書きません']);
});

test('log がある結果は、記録の行に log を出す', () => {
  const lines = api.configRequestText({ config: '/cfg/a.json', log: '/cfg/logs/a.log' });
  assert.strictEqual(lineOf(lines, 0), '設定ファイル: /cfg/a.json');
  assert.strictEqual(lineOf(lines, 1), '行動の記録: /cfg/logs/a.log');
});

test('空の log は記録を書かない扱いにする', () => {
  const lines = api.configRequestText({ config: '/cfg/a.json', log: '' });
  assert.strictEqual(lineOf(lines, 1), '行動の記録: 書きません');
});

test('結果が null や辞書でなければ、設定が決まっていない案内の一行を返す', () => {
  for (const bad of [null, undefined, 'x', 5, []]) {
    const lines = api.configRequestText(bad);
    assert.strictEqual(lines.length, 1);
    assert.strictEqual(lines[0], '設定ファイルが決まっていません。フォルダと相対パスを入れてください。');
  }
});

test('config が文字列でない・空の結果も、案内の一行にする', () => {
  assert.strictEqual(api.configRequestText({ config: 3 }).length, 1);
  assert.strictEqual(api.configRequestText({ config: '' }).length, 1);
});

test('buildRequest は前後の空白を除いて要求を作る', () => {
  assert.deepStrictEqual(
    api.buildRequest('  /cfg  ', ' runs/night.json '),
    { config_root: '/cfg', rel_path: 'runs/night.json' }
  );
});

test('buildRequest は空の欄があれば null を返す', () => {
  assert.strictEqual(api.buildRequest('', 'runs/a.json'), null);
  assert.strictEqual(api.buildRequest('/cfg', '   '), null);
  assert.strictEqual(api.buildRequest(undefined, 'a.json'), null);
});

test('トークンがあれば Authorization: Bearer を付ける（learn 画面と同じ形）', () => {
  const h = api.authHeaders('tok-123');
  assert.strictEqual(h.Authorization, 'Bearer tok-123');
  assert.strictEqual(h['Content-Type'], 'application/json');
});

test('トークンが無ければ Authorization を付けない', () => {
  for (const none of [null, undefined, '']) {
    const h = api.authHeaders(none);
    assert.strictEqual(Object.prototype.hasOwnProperty.call(h, 'Authorization'), false);
    assert.strictEqual(h['Content-Type'], 'application/json');
  }
});

test('OP_NAME は wire_agent_config_check の名前と同じ', () => {
  assert.strictEqual(api.OP_NAME, 'utility_agent_config_op');
});

test('currentToken は window.OllAgentToken.get の値を読み、Authorization に入れる（取れなければ付けない）', () => {
  const saved = global.window;
  try {
    global.window = { OllAgentToken: { get: () => 'tok-fake' } };
    assert.strictEqual(api.currentToken(), 'tok-fake');
    assert.strictEqual(api.authHeaders(api.currentToken()).Authorization, 'Bearer tok-fake');
    global.window = { OllAgentToken: { get: () => null } };
    assert.strictEqual(api.currentToken(), null);
    assert.strictEqual(Object.prototype.hasOwnProperty.call(api.authHeaders(api.currentToken()), 'Authorization'), false);
  } finally {
    if (saved === undefined) { delete global.window; } else { global.window = saved; }
  }
});

test('runRequestOf は config を、空でなければ log も入れた実行の要求を作る', () => {
  assert.deepStrictEqual(api.runRequestOf({ config: '/cfg/a.json' }), { config: '/cfg/a.json' });
  assert.deepStrictEqual(
    api.runRequestOf({ config: '/cfg/a.json', log: '/cfg/logs/a.log' }),
    { config: '/cfg/a.json', log: '/cfg/logs/a.log' }
  );
});

test('runRequestOf は空の log を落とし、config が無い結果は null にする。実行の op 名は agent_config_run', () => {
  assert.deepStrictEqual(api.runRequestOf({ config: '/cfg/a.json', log: '' }), { config: '/cfg/a.json' });
  for (const bad of [null, undefined, 'x', {}, { config: '' }, { config: 3 }]) {
    assert.strictEqual(api.runRequestOf(bad), null);
  }
  assert.strictEqual(api.RUN_OP_NAME, 'agent_config_run');
});
