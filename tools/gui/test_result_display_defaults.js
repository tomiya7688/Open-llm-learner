// 学習画面の表示の既定値（V4126）の試験。progress_format の formatProgress と、結果表の関数（utility_panel.js の lrResultRows・translationCheckSummary・speakerTurnRow・tableFromPayload）に、欠損・空・極端に大きい値を入れても表示文字列が空にならないことを確かめる。
// 確かめること: (a) 進捗の表示は欠損・空の入力で空文字を返さず、不正な数は例外で止まる、(b) 極端に大きい値・小さい値でも表示文字列は空でない、(c) 結果表の関数は欠損の欄を「空の欄」として返し、形が違う時は表を出さない（null や空の一覧）、(d) 表の見出しは空でない。
// 通信と DOM は使わない。実行: cd tools/gui && node --test test_result_display_defaults.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const { formatProgress } = require('../../gui/learn/progress_format.js');
const panel = require('../../gui/learn/utility_panel.js');

const MB = 1024 * 1024;
// 極端に大きい値の例（有限の範囲の最大・安全な整数の最大・十の二百乗）
const HUGE = [Number.MAX_VALUE, Number.MAX_SAFE_INTEGER, 1e200];

// {"責務":{"assertNonEmptyText":"表示の文字列が文字列で、空（空白だけを含む）でないことを確かめる"},
//  "処理":["文字列であることを確かめる","前後の空白を除いた長さが 0 より大きいことを確かめる"],
//  "引数":{"text":"表示の文字列","label":"失敗時に出す説明"},
//  "戻り値":"なし（違えば assert で失敗する）",
//  "副作用":"なし",
//  "エラー":"なし（違えば assert で失敗する）"}
function assertNonEmptyText(text, label) {
  assert.strictEqual(typeof text, 'string', `${label} は文字列`);
  assert.ok(text.trim().length > 0, `${label} は空でない: ${JSON.stringify(text)}`);
}

test('formatProgress: 全体が不明（0・空・無限・欠損）の時も、大きさだけの表示が空にならない', () => {
  // 全体が不明な時は、取得済みの大きさだけを表示する（空の全体は「不明」と出す）
  assertNonEmptyText(formatProgress(0, 0), '全体 0');
  assertNonEmptyText(formatProgress(0, null), '全体 null');
  assertNonEmptyText(formatProgress(0, Infinity), '全体 無限');
  assertNonEmptyText(formatProgress(12.3 * MB, undefined), '全体 欠損');
  assert.match(formatProgress(0, 0), /全体の大きさは不明/);
});

test('formatProgress: 取得済みが 0 の時も「0.0 MB」の表示になり、空にならない', () => {
  // 取得前（0 バイト）の表示が空文字にならないこと
  const text = formatProgress(0, 45 * MB);
  assertNonEmptyText(text, '取得前');
  assert.strictEqual(text, '0.0 MB / 45.0 MB (0%)');
});

test('formatProgress: 極端に大きい値でも表示が空にならず、完了は 100% に止まる', () => {
  // 大きすぎる値を入れても文字列が返り、割合は 100% を超えないこと
  for (const h of HUGE) {
    assertNonEmptyText(formatProgress(h, h), `done=total=${h}`);
    assertNonEmptyText(formatProgress(h, 1), `total が小さい ${h}`);
    assertNonEmptyText(formatProgress(1, h), `done が小さい ${h}`);
    assert.doesNotMatch(formatProgress(h, h), /\(10[1-9]%\)|\(1[1-9][0-9]%\)/, '割合は 100% を超えない');
  }
});

test('formatProgress: 欠損・空・数でない値は空文字ではなく例外で止まる（画面の表示を空にしない）', () => {
  // 取得済みの大きさが欠けた・数でない・無限の時は、空の表示を返さず Error にする
  assert.throws(() => formatProgress(undefined, 45 * MB), Error);
  assert.throws(() => formatProgress(null, 45 * MB), Error);
  assert.throws(() => formatProgress('', 45 * MB), Error);
  assert.throws(() => formatProgress(NaN, 45 * MB), Error);
  assert.throws(() => formatProgress(Infinity, 45 * MB), Error);
  assert.throws(() => formatProgress(-1, 45 * MB), Error);
});

test('lrResultRows: 欠損の点数は行に入らず、極端に大きい点数も文字列の欄になる', () => {
  // 欠損の点数（数でない）は行から外し、残った行の欄は空でない文字列になること
  assert.deepStrictEqual(panel.lrResultRows(undefined), []);
  assert.deepStrictEqual(panel.lrResultRows({}), []);
  const rows = panel.lrResultRows({ best_lr: 1e200, scores: { '0.001': 0.42, '1e200': Number.MAX_VALUE, bad: null } });
  assert.strictEqual(rows.length, 2, '数でない点数の行は外す');
  for (const r of rows) {
    assertNonEmptyText(r['学習率'], '学習率の欄');
    assertNonEmptyText(r['点数'], '点数の欄');
  }
  assert.strictEqual(rows[1]['最良'], '最良');
});

test('translationCheckSummary: 欠損の結果でも要約の文言が空にならない', () => {
  // 結果が無い・欠けた時も「正しい行 0 件、誤り 0 件」の形で文言が出ること
  assertNonEmptyText(panel.translationCheckSummary(undefined), '結果が無い');
  assertNonEmptyText(panel.translationCheckSummary({}), '結果が空');
  assert.strictEqual(panel.translationCheckSummary({ ok: 3, errors: [] }), '正しい行 3 件、誤り 0 件');
  assertNonEmptyText(panel.translationCheckSummary({ ok: Number.MAX_VALUE, errors: [{ line: 1, reason: 'x' }] }), '極端に大きい正しい行数');
});

test('translationCheckRows: 誤りの一覧が無い・形が違う時は空の一覧になり、ある時は各欄が空でない', () => {
  // 形が違う時は空の一覧（表を出さない）
  assert.deepStrictEqual(panel.translationCheckRows({ errors: 'x' }), []);
  assert.deepStrictEqual(panel.translationCheckRows(undefined), []);
  const rows = panel.translationCheckRows({ ok: 1, errors: [{ line: 2, reason: '語の対応が違う' }] });
  assert.strictEqual(rows.length, 1);
  assertNonEmptyText(rows[0]['行番号'], '行番号');
  assertNonEmptyText(rows[0]['理由'], '理由');
});

test('speakerTurnRow: 欠損の欄は空文字の欄になり、極端に大きい開始時刻は文字列になる', () => {
  // 辞書でない・欠けた項目は空の欄（4 個の欄はそろう）
  assert.deepStrictEqual(panel.speakerTurnRow(undefined), ['', '', '', '']);
  assert.deepStrictEqual(panel.speakerTurnRow({}), ['', '', '', '']);
  const row = panel.speakerTurnRow({ speaker: 'A', start: Number.MAX_VALUE, end: 0, text: '本文' });
  assert.strictEqual(row.length, 4);
  assertNonEmptyText(row[0], '話者');
  assertNonEmptyText(row[1], '開始（極端に大きい値）');
  assertNonEmptyText(row[3], '本文');
});

test('speakerTurnRows: 区間の形でなければ null、区間があれば行の数が一致する', () => {
  // 区間の列が無い時は null（JSON の表示のまま）、ある時は件数どおりの行になる
  assert.strictEqual(panel.speakerTurnRows({}), null);
  assert.strictEqual(panel.speakerTurnRows(undefined), null);
  const rows = panel.speakerTurnRows({ turns: [{ speaker: 'A', start: 0, end: 1, text: 'a' }, {}] });
  assert.strictEqual(rows.length, 2);
});

test('tableFromPayload: 欠損の値（null）は空の欄、極端に大きい数は文字列の欄になり、見出しは空でない', () => {
  // 表の形の結果は見出しが空でなく、null は空の欄、極端に大きい数は文字列になること
  const t = panel.tableFromPayload([{ name: 'x', size: Number.MAX_VALUE, note: null }]);
  assert.ok(t, '表の形として認める');
  assert.deepStrictEqual(t.columns, ['name', 'size', 'note']);
  for (const c of t.columns) { assertNonEmptyText(c, `見出し ${c}`); }
  assertNonEmptyText(t.rows[0][0], '名前');
  assertNonEmptyText(t.rows[0][1], '極端に大きい数');
  assert.strictEqual(t.rows[0][2], '', 'null は空の欄');
  // 表の形でない（空の一覧・項目の無い値）時は null
  assert.strictEqual(panel.tableFromPayload([]), null);
  assert.strictEqual(panel.tableFromPayload([1, 2]), null);
});
