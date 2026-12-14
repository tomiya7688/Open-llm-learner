// gui/chat の補助機能の試験: 下書きの自動保存（U2006）、音声入力（U2007）、キーボードの操作と色の補い（U2011）、画面の言語（U2012）。
// 純粋な関数は vm で app.js から取り出して試す。HTML と CSS は文字列として読んで確かめる。ブラウザは使わない。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');
const APP_SRC = fs.readFileSync(path.join(CHAT_DIR, 'app.js'), 'utf8');
const HTML = fs.readFileSync(path.join(CHAT_DIR, 'index.html'), 'utf8');
const CSS = fs.readFileSync(path.join(CHAT_DIR, 'style.css'), 'utf8');

/**
 * {"責務":"何をしても例外にならない偽の DOM の要素を返す（初期化の処理を流すため）","戻り値":"Proxy（関数としても呼べる）"}
 */
function stub() {
  const fn = () => {};
  const p = new Proxy(fn, {
    get(t, k) {
      if (k === Symbol.toPrimitive) { return () => ''; }
      return p;
    },
    set() { return true; },
    apply() { return p; },
  });
  return p;
}

/**
 * {"責務":"app.js を vm で読み、module.exports を返す","戻り値":"純粋な関数と文言表の入った辞書","副作用":"なし（ブラウザや通信は使わない）"}
 */
function loadExports() {
  const sandbox = { module: { exports: {} }, window: stub(), document: stub(), fetch: stub() };
  vm.createContext(sandbox);
  vm.runInContext(APP_SRC, sandbox, { filename: 'app.js' });
  return sandbox.module.exports;
}

const EXP = loadExports();
const { normalizeDraft, appendRecognized, voiceSupported, parseLang, tr, LANG_TEXT } = EXP;
const INPUT_MAX = 8000; // app.js の INPUT_MAX_TEXT と同じ上限

// ---- U2006 下書きの自動保存 ----

test('U2006: 文字列の下書きはそのまま返す', () => {
  assert.strictEqual(normalizeDraft('こんにちは'), 'こんにちは');
  assert.strictEqual(normalizeDraft(''), '');
});

test('U2006: 文字列でない値（null・数・オブジェクト）は空の下書きにする', () => {
  for (const v of [null, undefined, 42, { text: 'a' }, ['a'], true]) {
    assert.strictEqual(normalizeDraft(v), '', `値 ${String(v)}`);
  }
});

test('U2006: 上限を超えた下書きは上限の文字数に切る', () => {
  const long = 'あ'.repeat(INPUT_MAX + 50);
  assert.strictEqual(normalizeDraft(long).length, INPUT_MAX);
});

test('U2006: 保存キーは oll.draft.v1 で、既存の会話履歴・定型文のキーは変わらない', () => {
  assert.ok(APP_SRC.includes('var DRAFT_KEY = "oll.draft.v1"'), '下書きのキーが無い');
  assert.ok(APP_SRC.includes('"oll.chat.history.v1"'), '会話履歴のキーが変わった');
  assert.ok(APP_SRC.includes('"oll.snippets.v1"'), '定型文のキーが変わった');
});

test('U2006: 送信と定型文の利用で下書きを更新する配線がある', () => {
  assert.ok(APP_SRC.includes('saveDraft("")'), '送信で下書きを消す配線が無い');
  assert.ok(APP_SRC.includes('saveDraft(s.text)'), '定型文の利用で下書きを残す配線が無い');
  assert.ok(APP_SRC.includes('input.addEventListener("input", function () { saveDraft(input.value); })'), '入力のたびの保存が無い');
});

// ---- U2007 音声入力 ----

test('U2007: 音声認識の関数が無い環境は対応しないと判定する', () => {
  assert.strictEqual(voiceSupported({}), false);
  assert.strictEqual(voiceSupported({ SpeechRecognition: 'x' }), false, '関数でない値は対応とみなさない');
  assert.strictEqual(voiceSupported(null), false);
});

test('U2007: SpeechRecognition か webkitSpeechRecognition があれば対応すると判定する', () => {
  assert.strictEqual(voiceSupported({ SpeechRecognition: function () {} }), true);
  assert.strictEqual(voiceSupported({ webkitSpeechRecognition: function () {} }), true);
});

test('U2007: 認識結果を空の入力欄へ入れると、結果の文だけになる', () => {
  assert.strictEqual(appendRecognized('', 'こんにちは'), 'こんにちは');
  assert.strictEqual(appendRecognized('   ', 'こんにちは'), 'こんにちは', '空白だけの入力欄は空として扱う');
});

test('U2007: 入力欄に文があれば、空白を一つ挟んで続ける（末尾の空白は詰める）', () => {
  assert.strictEqual(appendRecognized('a  ', 'b'), 'a b');
  assert.strictEqual(appendRecognized('a', 'b\n c'), 'a b c', '認識結果の改行と連続空白は一つの空白にする');
});

test('U2007: 認識結果が文字列でない・空の時は、入力欄の文をそのまま返す', () => {
  assert.strictEqual(appendRecognized('元の文', undefined), '元の文');
  assert.strictEqual(appendRecognized('元の文', null), '元の文');
  assert.strictEqual(appendRecognized('元の文', '   '), '元の文');
});

test('U2007: 結果が上限を超えたら上限の文字数に切る', () => {
  assert.strictEqual(appendRecognized('', 'い'.repeat(INPUT_MAX + 10)).length, INPUT_MAX);
});

// ---- U2011 キーボードの操作と色の違いを補う表示（HTML と CSS を文字列で確かめる） ----

test('U2011: 主要なボタンは button 要素である', () => {
  for (const id of ['send', 'stop', 'regen', 'clear', 'snippet-save', 'image-pick', 'image-gen', 'token-set', 'voice-btn', 'rs-apply']) {
    const re = new RegExp('<button[^>]*\\bid="' + id + '"');
    assert.ok(re.test(HTML), `${id} が button 要素ではない`);
  }
});

test('U2011: tabindex に 1 以上の値が無い（既定の並びを壊さない）', () => {
  const values = [...HTML.matchAll(/tabindex="(-?\d+)"/g)].map((m) => Number(m[1]));
  for (const v of values) { assert.ok(v <= 0, `tabindex=${v} は既定の並びを壊す`); }
});

test('U2011: ボタン・入力欄・選択欄にキーボードの枠の規則がある', () => {
  assert.ok(/button:focus-visible[^{]*\{[^}]*outline:\s*3px solid var\(--color-focus\)/.test(CSS), 'ボタンの枠の規則が無い');
  assert.ok(/input:focus-visible/.test(CSS) && /select:focus-visible/.test(CSS), '入力欄・選択欄の枠の規則が無い');
});

test('U2011: 利用者と返答の区別に文字（「あなた」「回答」）を足している', () => {
  assert.ok(/\.msg\.user::before\s*\{[^}]*あなた/.test(CSS), '利用者の発言の文字が無い');
  assert.ok(/\.msg\.bot::before\s*\{[^}]*回答/.test(CSS), '返答の文字が無い');
});

// ---- U2012 画面の言語の切替 ----

test('U2012: 言語の名前は en だけを英語にし、それ以外は日本語にする', () => {
  assert.strictEqual(parseLang('en'), 'en');
  assert.strictEqual(parseLang('ja'), 'ja');
  assert.strictEqual(parseLang('fr'), 'ja');
  assert.strictEqual(parseLang(null), 'ja');
});

test('U2012: 言語と鍵から文言を引く', () => {
  assert.strictEqual(tr('ja', 'send'), '送信');
  assert.strictEqual(tr('en', 'send'), 'Send');
});

test('U2012: 未知の言語は日本語に戻る', () => {
  assert.strictEqual(tr('xx', 'send'), '送信');
  assert.strictEqual(tr(undefined, 'send'), '送信');
});

test('U2012: 未知の鍵は、日本語の表にも無ければ鍵の文字列をそのまま返す', () => {
  assert.strictEqual(tr('en', 'no.such.key'), 'no.such.key');
  assert.strictEqual(tr('ja', 'no.such.key'), 'no.such.key');
});

test('U2012: 英語の表に無い鍵は、日本語の表の文言に戻る', () => {
  LANG_TEXT.ja['only.ja.test'] = '日本語だけ';
  try {
    assert.strictEqual(tr('en', 'only.ja.test'), '日本語だけ');
  } finally {
    delete LANG_TEXT.ja['only.ja.test'];
  }
});

test('U2012: 英語の表と日本語の表は同じ鍵を持つ', () => {
  const ja = Object.keys(LANG_TEXT.ja).sort();
  const en = Object.keys(LANG_TEXT.en).sort();
  assert.deepStrictEqual(en, ja);
});

test('U2012: 画面の data-i18n と data-i18n-placeholder の鍵は、すべて日本語の表にある', () => {
  const keys = [...HTML.matchAll(/data-i18n(?:-placeholder)?="([^"]+)"/g)].map((m) => m[1]);
  assert.ok(keys.length > 0, '対象の印が無い');
  for (const k of keys) {
    assert.ok(Object.prototype.hasOwnProperty.call(LANG_TEXT.ja, k), `鍵 ${k} が日本語の表に無い`);
  }
});

test('U2012: 言語の選択欄と保存キー oll.lang.v1 がある', () => {
  assert.ok(HTML.includes('<select id="lang-select">'), '言語の選択欄が無い');
  assert.ok(APP_SRC.includes('var LANG_KEY = "oll.lang.v1"'), '言語の保存キーが無い');
});

// ---- 書き方の規則: 新しく足した関数の直前に、日本語の JSON 風コメントがある ----

test('U2006・U2007・U2012: 新しい関数の直前のコメントは JSON として読める', () => {
  const names = ['normalizeDraft', 'loadDraft', 'saveDraft', 'appendRecognized', 'useRecognized', 'voiceSupported',
    'setVoiceButton', 'toggleVoice', 'initVoice', 'parseLang', 'tr', 'applyLang', 'initLang'];
  const lines = APP_SRC.split('\n');
  for (const name of names) {
    const at = lines.findIndex((l) => new RegExp('^\\s*function ' + name + '\\(').test(l));
    assert.ok(at > 0, `関数 ${name} が無い`);
    const prev = lines[at - 1].trim();
    assert.ok(prev.startsWith('// {'), `${name} の直前に JSON 風コメントが無い`);
    assert.doesNotThrow(() => JSON.parse(prev.slice(3)), `${name} のコメントが JSON として読めない`);
  }
});
