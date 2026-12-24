// 資源の時間帯の表示（Z205）の試験。gui/learn/resource_window_view.js の windowStatusText を確かめる（通信と画面は使わない）。
// 確かめること: (a) 時間帯の内、(b) 時間帯の外、(c) 夜間の内（日をまたいだ後）、(d) 夜間の外、(e) 開始は含む、(f) 終了は含まない、(g) 形が不正なら例外、(h) 時と分の範囲外なら例外。
// 失敗があれば終了コード 1。実行: node tools/gui/test_resource_window_view.js
'use strict';
const assert = require('node:assert');
const V = require('../../gui/learn/resource_window_view.js');

const day = { start: '09:00', end: '17:00' };
const night = { start: '22:00', end: '06:00' };

const cases = [
  ['(a) 時間帯の中の時刻は「内です」になる', () => {
    assert.strictEqual(
      V.windowStatusText(day, { hour: 12, minute: 30 }),
      '時間帯の内です（09:00〜17:00）'
    );
  }],
  ['(b) 時間帯の前後の時刻は「外です」になり、次の開始を添える', () => {
    assert.strictEqual(
      V.windowStatusText(day, { hour: 8, minute: 59 }),
      '時間帯の外です。次は 09:00 に始まります'
    );
    assert.strictEqual(
      V.windowStatusText(day, { hour: 20, minute: 0 }),
      '時間帯の外です。次は 09:00 に始まります'
    );
  }],
  ['(c) 夜間の時間帯は、日をまたいだ後（早朝）も内になる', () => {
    assert.strictEqual(
      V.windowStatusText(night, { hour: 2, minute: 15 }),
      '時間帯の内です（22:00〜06:00）'
    );
    assert.strictEqual(
      V.windowStatusText(night, { hour: 23, minute: 45 }),
      '時間帯の内です（22:00〜06:00）'
    );
  }],
  ['(d) 夜間の時間帯の外（昼）は「外です」になる', () => {
    assert.strictEqual(
      V.windowStatusText(night, { hour: 12, minute: 0 }),
      '時間帯の外です。次は 22:00 に始まります'
    );
  }],
  ['(e) 開始の時刻は含まれる（境界・開始）', () => {
    assert.strictEqual(
      V.windowStatusText(day, { hour: 9, minute: 0 }),
      '時間帯の内です（09:00〜17:00）'
    );
    assert.strictEqual(
      V.windowStatusText(night, { hour: 22, minute: 0 }),
      '時間帯の内です（22:00〜06:00）'
    );
  }],
  ['(f) 終了の時刻は含まれない（境界・終了）', () => {
    assert.strictEqual(
      V.windowStatusText(day, { hour: 17, minute: 0 }),
      '時間帯の外です。次は 09:00 に始まります'
    );
    assert.strictEqual(
      V.windowStatusText(night, { hour: 6, minute: 0 }),
      '時間帯の外です。次は 22:00 に始まります'
    );
  }],
  ['(g) 形が不正な HH:MM と時間帯は例外になる', () => {
    assert.throws(() => V.windowStatusText({ start: '9:00', end: '17:00' }, { hour: 1, minute: 0 }), /HH:MM/);
    assert.throws(() => V.windowStatusText({ start: '09:00', end: '1700' }, { hour: 1, minute: 0 }), /HH:MM/);
    assert.throws(() => V.windowStatusText({ start: '24:00', end: '17:00' }, { hour: 1, minute: 0 }), /HH:MM/);
    assert.throws(() => V.windowStatusText(null, { hour: 1, minute: 0 }), /時間帯/);
    assert.throws(() => V.windowStatusText(day, null), /現在時刻/);
  }],
  ['(h) 現在時刻の範囲外や整数でない値は例外になる', () => {
    assert.throws(() => V.windowStatusText(day, { hour: 24, minute: 0 }), /時は 0 から 23/);
    assert.throws(() => V.windowStatusText(day, { hour: 1, minute: 60 }), /分は 0 から 59/);
    assert.throws(() => V.windowStatusText(day, { hour: 1.5, minute: 0 }), /時は 0 から 23/);
    assert.throws(() => V.windowStatusText(day, { hour: 1, minute: -1 }), /分は 0 から 59/);
  }]
];

let failed = 0;
for (const [name, fn] of cases) {
  try {
    fn();
    console.log('ok - ' + name);
  } catch (e) {
    failed += 1;
    console.log('NG - ' + name + ': ' + e.message);
  }
}
console.log(`${cases.length - failed}/${cases.length} 件が通りました`);
process.exit(failed === 0 ? 0 : 1);
