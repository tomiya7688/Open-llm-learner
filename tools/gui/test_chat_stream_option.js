// チャットの会話設定「途中まで表示（段階応答）」（Z91）の試験。
// 確かめること:
//  (a) chat_save.js: 段階応答の選択は真偽値だけ ON（既定 OFF）。保存の形（settingsToJson）に入り、読み戻せる。壊れた保存値は OFF。
//  (b) app.js: 選択が ON の時だけ、一件の要求に stream: true が入る。OFF（既定）と無い時は、従来の要求の形と同じ。
//  (c) app.js: 案が二つ以上の要求には stream を入れない（段階応答は使わない・従来どおり）。
// 通信はしない。app.js は vm で読み、DOM と localStorage は偽物にする。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');
const APP_SRC = fs.readFileSync(path.join(CHAT_DIR, 'app.js'), 'utf8');
const HTML_SRC = fs.readFileSync(path.join(CHAT_DIR, 'index.html'), 'utf8');
const save = require(path.join(CHAT_DIR, 'chat_save.js'));

const USER_TEXT = 'こんにちは';

// {"責務":"何をしても例外にならない偽の DOM の要素を返す（初期化の処理を流すため）","戻り値":"Proxy（関数としても呼べる）"}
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

// {"責務":"app.js を vm で読み、試験に必要な関数を取り出す（通信はしない）","戻り値":"module.exports の中身","副作用":"なし"}
function loadAppExports() {
  const fakeStorage = { getItem: () => null, setItem() {}, removeItem() {} };
  const win = new Proxy(stub(), {
    get(t, k) {
      if (k === 'OLLChatSave') { return save; }
      if (k === 'localStorage') { return fakeStorage; }
      return t[k];
    },
  });
  const sandbox = { module: { exports: {} }, window: win, document: stub(), fetch: stub() };
  vm.createContext(sandbox);
  vm.runInContext(APP_SRC, sandbox, { filename: 'app.js' });
  return sandbox.module.exports;
}

const exp = loadAppExports();

// {"責務":"convRequest を設定して altBody の本文を作り、設定を空に戻す（他の試験へ影響させない）","引数":{"raw":"会話の設定の辞書","count":"案の数"},"戻り値":"要求の辞書（vm の realm から移した通常の辞書）"}
function bodyWith(raw, count) {
  exp.applyConvRequest(raw);
  try {
    return JSON.parse(JSON.stringify(exp.altBody(USER_TEXT, count === undefined ? 1 : count)));
  } finally {
    exp.applyConvRequest({});
  }
}

test('chat_save: 段階応答の選択は true の時だけ ON（既定と文字列は OFF）', () => {
  assert.strictEqual(save.normalizeStream(true), true);
  assert.strictEqual(save.normalizeStream(false), false);
  assert.strictEqual(save.normalizeStream(undefined), false, '既定は OFF');
  assert.strictEqual(save.normalizeStream('true'), false, '文字列は ON とみなさない');
  assert.strictEqual(save.normalizeStream(1), false);
});

test('chat_save: 保存の形に stream を足し、読み戻せる（指示・温度・最大トークンは従来どおり）', () => {
  const text = save.settingsToJson({ system_prompt: '短く', temperature: 0.5, max_new_tokens: 64 }, true);
  assert.deepStrictEqual(JSON.parse(text), { system_prompt: '短く', temperature: 0.5, max_new_tokens: 64, stream: true });
  assert.strictEqual(save.streamFromJson(text), true);
  // 従来の読み方（三つの項目だけ）は変わらない
  assert.deepStrictEqual(save.settingsFromJson(text), { system_prompt: '短く', temperature: 0.5, max_new_tokens: 64 });
});

test('chat_save: OFF の時は保存の形に stream を足さない（既定の利用者の保存値は従来どおり）', () => {
  const text = save.settingsToJson({ system_prompt: '短く', temperature: 0.5, max_new_tokens: 64 }, false);
  assert.deepStrictEqual(JSON.parse(text), { system_prompt: '短く', temperature: 0.5, max_new_tokens: 64 });
  assert.strictEqual(save.streamFromJson(text), false);
});

test('chat_save: stream が無い・壊れた保存値は OFF（既定どおり）', () => {
  assert.strictEqual(save.streamFromJson(null), false);
  assert.strictEqual(save.streamFromJson(''), false);
  assert.strictEqual(save.streamFromJson('{壊れた'), false);
  assert.strictEqual(save.streamFromJson(JSON.stringify({ system_prompt: 'x' })), false);
  assert.strictEqual(save.streamFromJson('"文字列"'), false);
  assert.strictEqual(save.streamFromJson(JSON.stringify({ stream: 'true' })), false);
});

test('app.js: 選択が ON の時だけ一件の要求に stream: true が入る', () => {
  const body = bodyWith({ system_prompt: '箇条書き', temperature: 0.4, max_new_tokens: 96, stream: true });
  assert.strictEqual(body.stream, true);
  assert.strictEqual(body.system_prompt, '箇条書き', '指示は従来どおり残る');
  assert.strictEqual(body.temperature, 0.4);
  assert.strictEqual(body.max_new_tokens, 96);
});

test('app.js: 既定（OFF・無い時）は従来の要求の形で、stream を入れない', () => {
  assert.deepStrictEqual(bodyWith({}), { kind: 'text', text: USER_TEXT });
  assert.deepStrictEqual(bodyWith({ stream: false }), { kind: 'text', text: USER_TEXT });
  assert.strictEqual('stream' in bodyWith({ system_prompt: 'x', stream: false }), false);
});

test('app.js: 案が二つ以上の要求には stream を入れない（従来どおり段階応答は使わない）', () => {
  const body = bodyWith({ stream: true }, 2);
  assert.strictEqual(body.alternatives, 2);
  assert.strictEqual('stream' in body, false);
});

test('app.js: 指示の要求の形は、stream を ON にしても従来の項目だけが変わる', () => {
  const off = bodyWith({ system_prompt: '丁寧に', max_new_tokens: 32 });
  const on = bodyWith({ system_prompt: '丁寧に', max_new_tokens: 32, stream: true });
  assert.deepStrictEqual(on, Object.assign({}, off, { stream: true }));
});

test('index.html: 段階応答の選択の欄があり、既定は未チェック', () => {
  const m = HTML_SRC.match(/<input id="conv-stream"[^>]*>/);
  assert.ok(m, 'conv-stream の欄が無い');
  assert.strictEqual(/\bchecked\b/.test(m[0]), false, '既定は OFF（未チェック）');
  assert.ok(/type="checkbox"/.test(m[0]), 'チェックボックスである');
});
