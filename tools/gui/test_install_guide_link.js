// 学習画面の導入手順の案内（U940）の試験。Playwright を使わず、HTML の文字列と文書の存在だけを確かめる。
// 確かめること: 学習画面の「1. 環境の確認」の節に、導入手順の文書へ辿る文言があること、その文書が存在すること。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..', '..');
const HTML = path.join(ROOT, 'gui', 'learn', 'index.html');
const GUIDE_REL = 'docs/guides/install-general-users.md';

/**
 * {"責務":"学習画面の HTML の「1. 環境の確認」の節（env-h から preset-h まで）を取り出す","戻り値":"節の文字列（見つからない時は空文字）"}
 */
function envSection() {
  const html = fs.readFileSync(HTML, 'utf8');
  const start = html.indexOf('id="env-h"');
  const end = html.indexOf('id="preset-h"');
  if (start < 0 || end < 0 || end <= start) return '';
  return html.slice(start, end);
}

test('学習画面の環境の確認の節に、導入手順の文書へ辿る文言がある', () => {
  assert.ok(envSection().includes(GUIDE_REL), '環境の確認の節に ' + GUIDE_REL + ' の文言が無い');
});

test('導入手順の文書が存在し、冒頭に要約がある', () => {
  const guide = path.join(ROOT, GUIDE_REL);
  assert.ok(fs.existsSync(guide), GUIDE_REL + ' が無い');
  const head = fs.readFileSync(guide, 'utf8').split('\n').slice(0, 40).join('\n');
  assert.ok(head.includes('## 要約'), '冒頭40行に要約が無い');
});
