// チャット画面の画像生成の寸法の検査（W19・gui/chat/image_size_check.js と app.js の配線）の試験。
// 確かめること: (a) 規則に合う寸法は問題なし、(b) 上限超え・倍数違い・1 未満の問題を、Python の check_image_size と同じ文言で出す、
// (c) 整数でない・真偽値の引数と、倍数・最大辺が 1 未満の時は例外になる、(d) index.html と app.js に配線がある。
// 実行: cd tools/gui && node --test test_chat_image_size.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const check = require('../../gui/chat/image_size_check.js');

const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');

test('(a) 規則に合う寸法は問題なし（既定の上限 2048・倍数 8）', () => {
  assert.deepStrictEqual(check.checkImageSize(64, 64), []);
  assert.deepStrictEqual(check.checkImageSize(2048, 8, 2048, 8), []);
  assert.deepStrictEqual(check.checkImageSize(32, 32, 2048, 4), []);
});

test('(b) 上限超え・倍数違いを、幅・高さの順に Python と同じ文言で出す', () => {
  assert.deepStrictEqual(check.checkImageSize(100, 2050), [
    '幅は 8 の倍数にしてください',
    '高さは 2048 以下にしてください',
    '高さは 8 の倍数にしてください',
  ]);
  // 1 未満の辺は、1 以上の説明だけを返す（倍数の検査は省く）
  assert.deepStrictEqual(check.checkImageSize(0, 64), ['幅は 1 以上にしてください']);
});

test('(c) 整数でない引数と、基準が 1 未満の時は例外になる', () => {
  assert.throws(() => check.checkImageSize('64', 64));
  assert.throws(() => check.checkImageSize(true, 64));
  assert.throws(() => check.checkImageSize(64.5, 64));
  assert.throws(() => check.checkImageSize(64, 64, 2048, 0), /multiple_of/);
  assert.throws(() => check.checkImageSize(64, 64, 0, 8), /max_side/);
});

test('(d) index.html は部品と寸法の欄を読み、app.js は寸法の欄を更新する', () => {
  const html = fs.readFileSync(path.join(CHAT_DIR, 'index.html'), 'utf8');
  const app = fs.readFileSync(path.join(CHAT_DIR, 'app.js'), 'utf8');
  assert.ok(html.includes('/static/image_size_check.js'));
  assert.ok(html.includes('id="image-size-note"'));
  assert.ok(app.includes('updateImageSizeNote(caps)'));
  assert.ok(app.includes('window.OLLImageSizeCheck'));
});
