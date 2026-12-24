// GPU の退避記録の表示（gui/learn/vram_text.js）の試験。
// summarize の件数と末尾の記録、plan の記録と注記、結果が無い・未知の操作の案内、退避候補が空の時の「なし」を確かめる。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const path = require('path');

const VT = require(path.join(__dirname, '..', '..', 'gui', 'learn', 'vram_text.js'));

// {"責務":{"rec":"退避の記録の一件を作る（試験用）"},"引数":{"over":"上書きする値"},"戻り値":"記録の dict"}
function rec(over) {
  return Object.assign({
    at: '2026-01-01T00:00:00Z', requester: 'tomiya', need_mb: 150,
    evict: ['b'], freed_mb: 200, enough: true, note: '退避計画を記録した（実際の退避は未実行）',
  }, over);
}

test('summarize: 件数と足りなかった件数を先頭の行に出す', () => {
  const lines = VT.vramRecordText({ action: 'summarize', count: 3, shortage_count: 1, last: rec({}) });
  assert.strictEqual(lines[0], '退避の記録: 3 件（足りなかった 1 件）');
});

test('summarize: 末尾の記録を要求者・退避候補・解放量の一行にする', () => {
  const lines = VT.vramRecordText({ action: 'summarize', count: 1, shortage_count: 0, last: rec({}) });
  assert.strictEqual(lines[1], '直近の記録: tomiya・必要 150 MB・退避 b・解放 200 MB（足りた）');
});

test('summarize: 記録が無い時は直近の記録を「なし」にする', () => {
  const lines = VT.vramRecordText({ action: 'summarize', count: 0, shortage_count: 0, last: null });
  assert.deepStrictEqual(lines, ['退避の記録: 0 件（足りなかった 0 件）', '直近の記録: なし']);
});

test('plan: 足りない記録は「足りない」と注記を出す', () => {
  const lines = VT.vramRecordText({
    action: 'plan',
    record: rec({ need_mb: 1000, evict: ['b', 'a'], freed_mb: 300, enough: false, note: '退避しきれない（必要量に届かない）。実行は止めず、記録のみ残した' }),
  });
  assert.strictEqual(lines[0], '退避の計画: tomiya・必要 1000 MB・退避 b、a・解放 300 MB（足りない）');
  assert.strictEqual(lines[1], '注記: 退避しきれない（必要量に届かない）。実行は止めず、記録のみ残した');
});

test('結果が無い・不正な形の時は一行の案内を返し、例外にしない', () => {
  assert.deepStrictEqual(VT.vramRecordText(null), ['GPU の退避の記録: 結果がありません']);
  assert.deepStrictEqual(VT.vramRecordText([1, 2]), ['GPU の退避の記録: 結果がありません']);
  assert.deepStrictEqual(VT.vramRecordText({ action: 'plan' }), ['退避の計画: 記録がありません']);
});

test('未知の action は未対応の案内にする', () => {
  assert.deepStrictEqual(VT.vramRecordText({ action: 'delete' }), ['GPU の退避の記録: 未対応の操作です']);
});

test('evictText: 退避候補が空や配列でない時は「なし」', () => {
  assert.strictEqual(VT.evictText([]), 'なし');
  assert.strictEqual(VT.evictText(null), 'なし');
  assert.strictEqual(VT.evictText(['a', 'b']), 'a、b');
});
