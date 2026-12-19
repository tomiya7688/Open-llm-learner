// チャット画面の段階応答（stream）の断片の描画（Z101）の試験。
// 確かめること:
//  (a) readPieces: 断片（text の行）が届くたびに、その時点までの全文を onPiece へ渡す。順序どおり。
//  (b) readPieces: 断片は次の塊が届く前に描画される（流れている途中で渡る）。
//  (c) readPieces: 行の途中・UTF-8 の文字の途中で塊が切れても、行と文字は正しく復元される。
//  (d) readPieces: done の行が無いまま切れた時は例外にし、それまでの断片は渡し済みのまま残る。error の行は例外。
//  (e) post: 段階応答の NDJSON を onPiece へ渡し、done の辞書を返す。HTTP の失敗（400）は例外で、onPiece は呼ばない。
//  (f) showLive: 一件の返答の要素を作り、断片を受けるたびに同じ要素の本文を書き換える（新しい発言を増やさない）。
//  (g) altBody: 段階応答の選択が OFF（既定）の時は stream を入れず、ON で一件の時だけ入れる。
// 通信はしない。app.js は vm で読み、fetch と DOM は偽物にする。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');
const APP_SRC = fs.readFileSync(path.join(CHAT_DIR, 'app.js'), 'utf8');
const save = require(path.join(CHAT_DIR, 'chat_save.js'));

const enc = new TextEncoder();

// {"責務":"何をしても例外にならない偽の値を返す（初期化の処理を流すため）","戻り値":"Proxy（関数としても呼べる）"}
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

// {"責務":"DOM の要素の代わり。描画の結果（innerHTML・子の要素）を試験で読めるようにする","フィールド":{"children":"appendChild で足された子","innerHTML":"描画された HTML の文字列"}}
class FakeEl {
  // {"責務":"偽の要素を作る","引数":{"tag":"タグ名"},"副作用":"なし"}
  constructor(tag) {
    this.tagName = tag;
    this.children = [];
    this.style = {};
    this.attributes = {};
    this.innerHTML = '';
    this.textContent = '';
    this.className = '';
    this.disabled = false;
  }
  // {"責務":"子の要素を足す","引数":{"c":"子の要素"},"戻り値":"子の要素","副作用":"children を変える"}
  appendChild(c) { this.children.push(c); return c; }
  // {"責務":"属性を入れる（試験では読まない）","引数":{"k":"名前","v":"値"},"副作用":"attributes を変える"}
  setAttribute(k, v) { this.attributes[k] = v; }
  // {"責務":"イベントの登録を受ける（試験では発火させない）","副作用":"なし"}
  addEventListener() {}
}

// {"責務":"app.js を vm で読み、試験に必要な関数を取り出す（fetch は渡されたものを使う）","引数":{"fetchImpl":"偽の fetch（省略時は何もしない）"},"戻り値":"module.exports の中身","副作用":"なし"}
function loadApp(fetchImpl) {
  const fakeStorage = { getItem: () => null, setItem() {}, removeItem() {} };
  const ole = { render: (s) => '<p>' + s + '</p>' };
  const win = new Proxy(stub(), {
    get(t, k) {
      if (k === 'OLLChatSave') { return save; }
      if (k === 'localStorage') { return fakeStorage; }
      if (k === 'OllMarkdown') { return ole; }
      return t[k];
    },
  });
  const doc = new Proxy(stub(), {
    get(t, k) {
      if (k === 'createElement') { return (tag) => new FakeEl(tag); }
      return t[k];
    },
  });
  const sandbox = {
    module: { exports: {} }, window: win, document: doc,
    fetch: fetchImpl || stub(), TextDecoder: TextDecoder,
  };
  vm.createContext(sandbox);
  vm.runInContext(APP_SRC, sandbox, { filename: 'app.js' });
  return sandbox.module.exports;
}

const exp = loadApp();

// {"責務":"文字列を UTF-8 の一塊（読み取りの結果の形）にする","引数":{"s":"文字列"},"戻り値":"{done:false, value}"}
function chunk(s) { return { done: false, value: enc.encode(s) }; }

// {"責務":"渡された手順を一つずつ返す偽の ReadableStream のリーダー","引数":{"steps":"塊・done の辞書、または塊の Promise の配列"},"戻り値":"{ read() } の辞書"}
function readerFrom(steps) {
  let i = 0;
  return { read() { return Promise.resolve(steps[i++]); } };
}

// {"責務":"Promise を外から解決できる形で作る（届く時刻を試験で決めるため）","戻り値":"{ p, resolve }"}
function gate() {
  let resolve;
  const p = new Promise((r) => { resolve = r; });
  return { p, resolve };
}

// {"責務":"一回の非同期の区切りを待つ（Promise の連鎖を進めるため）","戻り値":"Promise"}
function tick() { return new Promise((r) => setImmediate(r)); }

test('(a) 断片ごとに、その時点までの全文が順に届く', async () => {
  const seen = [];
  const reader = readerFrom([
    chunk('{"text":"こん"}\n'),
    chunk('{"text":"にち"}\n'),
    chunk('{"text":"は"}\n{"done":true,"pieces":3}\n'),
    { done: true, value: undefined },
  ]);
  const doc = await exp.readPieces(reader, (full) => seen.push(full));
  assert.deepStrictEqual(seen, ['こん', 'こんにち', 'こんにちは']);
  assert.strictEqual(doc.text, 'こんにちは');
  assert.strictEqual(doc.done, true);
  assert.strictEqual(doc.pieces, 3);
});

test('(b) 次の塊が届く前に、受けた断片が描画される（流れている途中で渡る）', async () => {
  const seen = [];
  const second = gate();
  const reader = readerFrom([
    chunk('{"text":"はじめ"}\n'),
    second.p,
    { done: true, value: undefined },
  ]);
  const run = exp.readPieces(reader, (full) => seen.push(full));
  await tick();
  assert.deepStrictEqual(seen, ['はじめ'], '二つ目の塊の前に一つ目が渡っていること');
  second.resolve(chunk('{"text":"つぎ"}\n{"done":true,"pieces":2}\n'));
  const doc = await run;
  assert.deepStrictEqual(seen, ['はじめ', 'はじめつぎ']);
  assert.strictEqual(doc.text, 'はじめつぎ');
});

test('(c) 行の途中・UTF-8 の文字の途中で塊が切れても、行と文字は正しく戻る', async () => {
  const seen = [];
  const bytes = enc.encode('{"text":"こ"}\n{"text":"ん"}\n{"done":true,"pieces":2}\n');
  // 9 バイト目から「こ」（3 バイト）。10 バイト目で切ると文字の途中になる
  const parts = [bytes.slice(0, 10), bytes.slice(10, 40), bytes.slice(40)];
  const reader = readerFrom([
    { done: false, value: parts[0] }, { done: false, value: parts[1] },
    { done: false, value: parts[2] }, { done: true, value: undefined },
  ]);
  const doc = await exp.readPieces(reader, (full) => seen.push(full));
  assert.deepStrictEqual(seen, ['こ', 'こん']);
  assert.strictEqual(doc.text, 'こん');
});

test('(d) done の無いまま切れたら例外。それまでの断片は渡し済みのまま残る', async () => {
  const seen = [];
  const reader = readerFrom([chunk('{"text":"途中"}\n'), { done: true, value: undefined }]);
  await assert.rejects(exp.readPieces(reader, (full) => seen.push(full)), /途中で切れました/);
  assert.deepStrictEqual(seen, ['途中'], '切れる前に届いた断片は画面に残せるよう渡し済み');
});

test('(d) error の行は、その文を例外にする', async () => {
  const reader = readerFrom([chunk('{"error":"生成に失敗しました"}\n'), { done: true, value: undefined }]);
  await assert.rejects(exp.readPieces(reader, () => {}), /生成に失敗しました/);
});

test('(d) JSON として読めない行は例外にする', async () => {
  const reader = readerFrom([chunk('これは JSON ではない\n'), { done: true, value: undefined }]);
  await assert.rejects(exp.readPieces(reader, () => {}), /形が正しくありません/);
});

// {"責務":"偽の fetch を作る。応答は指定の本文（NDJSON または JSON）を返す","引数":{"status":"HTTP の状態","ctype":"Content-Type","steps":"readerFrom の手順","json":"JSON の応答（省略可）"},"戻り値":"fetch の偽物（Promise を返す関数）"}
function fakeFetch({ status, ctype, steps, json }) {
  return function () {
    const res = {
      ok: status >= 200 && status < 300,
      status: status,
      headers: { get: (k) => (k.toLowerCase() === 'content-type' ? ctype : null) },
      body: steps ? { getReader: () => readerFrom(steps) } : undefined,
      json: () => Promise.resolve(json),
    };
    return Promise.resolve(res);
  };
}

test('(e) post: 段階応答の NDJSON を断片ごとに渡し、done の辞書を返す', async () => {
  const seen = [];
  const app = loadApp(fakeFetch({
    status: 200, ctype: 'application/x-ndjson; charset=utf-8',
    steps: [chunk('{"text":"あ"}\n{"text":"い"}\n'), chunk('{"done":true,"pieces":2}\n'), { done: true, value: undefined }],
  }));
  const doc = await app.post({ kind: 'text', text: 'x', stream: true }, undefined, (full) => seen.push(full));
  assert.deepStrictEqual(seen, ['あ', 'あい']);
  assert.strictEqual(doc.text, 'あい');
  assert.strictEqual(doc.done, true);
});

test('(e) post: 400 の JSON 応答は例外になり、断片は渡さない', async () => {
  const seen = [];
  const app = loadApp(fakeFetch({ status: 400, ctype: 'application/json', json: { error: '入力が正しくありません' } }));
  await assert.rejects(
    app.post({ kind: 'text', text: '', stream: true }, undefined, (full) => seen.push(full)),
    /入力が正しくありません/
  );
  assert.deepStrictEqual(seen, []);
});

test('(f) showLive: 一件の返答の要素を作り、断片ごとに同じ要素の本文を書き換える', () => {
  const live = { el: null, idx: -1 };
  exp.showLive(live, 'こ');
  const first = live.el;
  assert.ok(first, '最初の断片で要素ができる');
  assert.strictEqual(first.innerHTML, '<p>こ</p>');
  exp.showLive(live, 'こんにちは');
  assert.strictEqual(live.el, first, '同じ要素を書き換える（新しい発言を増やさない）');
  assert.strictEqual(first.innerHTML, '<p>こんにちは</p>');
});

test('(g) altBody: 段階応答が OFF（既定）の時は stream を入れず、ON の一件の時だけ入れる', () => {
  exp.applyConvRequest({});
  assert.strictEqual(exp.altBody('こんにちは', 1).stream, undefined, '既定は OFF');
  exp.applyConvRequest({ stream: false });
  assert.strictEqual(exp.altBody('こんにちは', 1).stream, undefined, 'OFF のまま');
  exp.applyConvRequest({ stream: true });
  assert.strictEqual(exp.altBody('こんにちは', 1).stream, true, 'ON の一件');
  assert.strictEqual(exp.altBody('こんにちは', 2).stream, undefined, '案が二つ以上なら使わない');
  exp.applyConvRequest({});
});
