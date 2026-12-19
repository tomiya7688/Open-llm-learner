// チャット画面の段階応答（stream）の失敗（Z131）の試験。400 の応答と途中の切断を、画面に分かる文言で出せることを確かめる。
// 確かめること:
//  (a) post: 段階応答の要求が 400 で返ると、応答の error の文言を持つ例外になり、断片（onPiece）は一度も渡らない。
//  (b) post: 400 の応答に hint があれば、例外に hint を持たせる（画面の対処文に使う）。
//  (c) post: 400 の応答の文言は空でなく日本語で、画面の失敗の文に入れられる。
//  (d) readPieces: 本文が届いた後に切れたら「応答が途中で切れました」の例外になり、切れる前の本文は onPiece で渡し済み。
//  (e) showLive: 途中の切断の後も、届いていた本文の要素は消えず、その文言のまま残る（本文は消さない）。
//  (f) readPieces: 断片が一つも届かずに切れた時は、本文の無い例外になり、onPiece は呼ばれない。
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

// {"責務":"DOM の要素の代わり。描画の結果（innerHTML）を試験で読めるようにする","フィールド":{"innerHTML":"描画された HTML の文字列"}}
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

// {"責務":"渡された手順を一つずつ返す偽の ReadableStream のリーダー","引数":{"steps":"塊・done の辞書の配列"},"戻り値":"{ read() } の辞書"}
function readerFrom(steps) {
  let i = 0;
  return { read() { return Promise.resolve(steps[i++]); } };
}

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

// {"責務":"画面の失敗欄に出す文を作る（チャット画面の exchange と同じ組み立て）","引数":{"err":"例外"},"戻り値":"文字列"}
function failureLine(err) {
  return '失敗しました: ' + err.message;
}

// {"責務":"文字列に日本語（ひらがな・カタカナ・漢字のいずれか）が含まれるかを調べる","引数":{"s":"文字列"},"戻り値":"真偽値"}
function hasJapanese(s) {
  return /[\u3040-\u30ff\u4e00-\u9fff]/.test(s);
}

test('(a) post: 段階応答の要求が 400 なら、error の文言の例外になり、断片は渡さない', async () => {
  const seen = [];
  const app = loadApp(fakeFetch({
    status: 400, ctype: 'application/json',
    json: { error: '入力が正しくありません' },
  }));
  await assert.rejects(
    app.post({ kind: 'text', text: '', stream: true }, undefined, (full) => seen.push(full)),
    (err) => err.message === '入力が正しくありません'
  );
  assert.deepStrictEqual(seen, [], '400 の時は断片を一度も渡さない');
});

test('(b) post: 400 の応答に hint があれば、例外に hint を持たせる（画面の対処文に使う）', async () => {
  const app = loadApp(fakeFetch({
    status: 400, ctype: 'application/json',
    json: { error: '画像の形式が正しくありません', hint: '画像を PNG か JPEG にしてください' },
  }));
  await assert.rejects(
    app.post({ kind: 'text', text: 'x', stream: true }, undefined, () => {}),
    (err) => err.hint === '画像を PNG か JPEG にしてください'
  );
});

test('(c) post: 400 の文言は空でなく日本語で、画面の失敗の文にできる', async () => {
  const app = loadApp(fakeFetch({
    status: 400, ctype: 'application/json',
    json: { error: '入力が正しくありません' },
  }));
  let caught;
  try {
    await app.post({ kind: 'text', text: '', stream: true }, undefined, () => {});
  } catch (e) { caught = e; }
  assert.ok(caught, '例外になっていること');
  assert.ok(caught.message.length > 0, '文言が空でない');
  assert.ok(hasJapanese(caught.message), '日本語の文言');
  assert.strictEqual(failureLine(caught), '失敗しました: 入力が正しくありません', '画面の失敗の文');
});

test('(d) readPieces: 本文が届いた後に切れたら「途中で切れました」の例外。切れる前の本文は渡し済み', async () => {
  const seen = [];
  const reader = readerFrom([
    chunk('{"text":"こん"}\n{"text":"にち"}\n'),
    { done: true, value: undefined },
  ]);
  await assert.rejects(
    exp.readPieces(reader, (full) => seen.push(full)),
    (err) => err.message === '応答が途中で切れました' && hasJapanese(err.message)
  );
  assert.deepStrictEqual(seen, ['こん', 'こんにち'], '切れる前の本文は画面に残せるよう渡し済み');
});

test('(e) showLive: 途中で切れた後も、届いていた本文の要素は消えず、その文言のまま残る', async () => {
  const live = { el: null, idx: -1 };
  const reader = readerFrom([
    chunk('{"text":"こん"}\n{"text":"にち"}\n'),
    { done: true, value: undefined },
  ]);
  await assert.rejects(
    exp.readPieces(reader, (full) => exp.showLive(live, full)),
    /応答が途中で切れました/
  );
  assert.ok(live.el, '届いた本文の要素が残っている');
  assert.strictEqual(live.el.innerHTML, '<p>こんにち</p>', '切れる前の本文を消さない');
});

test('(f) readPieces: 断片が一つも届かずに切れたら、onPiece は呼ばれない', async () => {
  const seen = [];
  const reader = readerFrom([{ done: true, value: undefined }]);
  await assert.rejects(
    exp.readPieces(reader, (full) => seen.push(full)),
    (err) => err.message === '応答が途中で切れました'
  );
  assert.deepStrictEqual(seen, [], '本文が無ければ画面に何も出さない');
});
