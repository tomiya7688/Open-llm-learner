// チャット画面の段階表示（readPieces・showLive）を、実サーバー（serve_package.py の段階応答）と通して試験する（Z124）。
// 偽の応答器ではなく、core/cmd/mods/train/test_package_stream_server.py と同じく、Python の serve_package を 127.0.0.1 の空きポートで実際に起動し、その HTTP の出力を使う。
// 確かめること:
//  (a) 実サーバーの段階応答を readPieces で読むと、断片ごとに全文が伸びて届き、done の pieces と onPiece の回数が一致する。
//  (b) 段階応答の全文の連結は、同じ要求（temperature 0・seed 0）の通常の応答の text と一致する。
//  (c) 実サーバーの断片を showLive に通すと、一件の返答の要素を一つだけ作り、最後の本文で書き換える。
//  (d) 実サーバーが 400 を返す時（stream が真偽値でない）は post が例外にし、onPiece は一度も呼ばれない。
// 外部のネットワークは使わない（127.0.0.1 のループバックだけ）。一時フォルダは試験の後に消す。
'use strict';
const { describe, it, before, after } = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const vm = require('vm');
const { spawn } = require('child_process');

const GUI_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');
const TRAIN_DIR = path.join(__dirname, '..', '..', 'core', 'cmd', 'mods', 'train');
const APP_SRC = fs.readFileSync(path.join(GUI_DIR, 'app.js'), 'utf8');
const save = require(path.join(GUI_DIR, 'chat_save.js'));

// {"責務":"実サーバーを起動する Python の処理。会話の N-gram モデルを作って配信し、待受けの番号を PORT= の行で知らせる","処理":["引数の一つ目を import 先にし、二つ目の一時フォルダに成果物を作る","serve_package.start_package を 127.0.0.1 の空きポートで起動する","PORT= の行を出してから serve_forever で待つ"],"引数":{"argv1":"core/cmd/mods/train のフォルダ","argv2":"一時フォルダ（試験が後で消す）"},"副作用":{"通信":"127.0.0.1 のループバックだけ","ファイル":"一時フォルダに成果物を書く"}}
const HELPER = [
  'import sys, threading',
  'from pathlib import Path',
  'sys.path.insert(0, sys.argv[1])',
  'import ngram, package, serve_package',
  'root = Path(sys.argv[2])',
  'corpus = root / "corpus.txt"',
  'corpus.write_text("the team scored a goal\\nthe player won the match\\nadd salt to the hot pan\\n" * 30, encoding="utf-8")',
  'ngram_dir = root / "conv_ngram"',
  'ngram.ngram_train({"dataset": str(corpus), "out_dir": str(ngram_dir), "order": 3, "k": 0.1})',
  'pkg = root / "pkg"',
  'package.package_build({"out_dir": str(pkg), "roles": {"conversation": str(ngram_dir)}})',
  'server = serve_package.start_package(str(pkg), host="127.0.0.1", port=0)',
  'print("PORT=%d" % server.server_address[1], flush=True)',
  'server.serve_forever()',
].join('\n');

// {"責務":"何をしても例外にならない偽の値を返す（app.js の初期化の処理を流すため）","戻り値":"Proxy（関数としても呼べる）"}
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

// {"責務":"DOM の要素の代わり。描画の結果（innerHTML・子の要素）を試験で読めるようにする","フィールド":{"innerHTML":"描画された HTML の文字列","children":"appendChild で足された子"}}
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

// {"責務":"app.js を vm で読み、試験に必要な関数を取り出す。fetch は渡された実サーバー向けのものを使う","引数":{"fetchImpl":"fetch の代わり（実サーバーへ送る）"},"戻り値":"module.exports の中身","副作用":"vm のサンドボックスを作る"}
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
    fetch: fetchImpl, TextDecoder: TextDecoder,
  };
  vm.createContext(sandbox);
  vm.runInContext(APP_SRC, sandbox, { filename: 'app.js' });
  return sandbox.module.exports;
}

// {"責務":"Python の実サーバーを子プロセスとして起動し、PORT= の行を受け取るまで待つ","引数":{"work":"一時フォルダ"},"戻り値":"Promise<{port, child}>","エラー":"起動が失敗・終了・時間切れの時は例外（python の stderr を含む）"}
function startRealServer(work) {
  return new Promise((resolve, reject) => {
    const child = spawn('python3', ['-c', HELPER, TRAIN_DIR, work], { cwd: TRAIN_DIR, stdio: ['ignore', 'pipe', 'pipe'] });
    let out = '';
    let err = '';
    const timer = setTimeout(() => { child.kill(); reject(new Error('サーバーの起動が時間切れ: ' + err)); }, 60000);
    child.stdout.on('data', (d) => {
      out += d;
      const m = out.match(/PORT=(\d+)/);
      if (m) { clearTimeout(timer); resolve({ port: Number(m[1]), child: child }); }
    });
    child.stderr.on('data', (d) => { err += d; });
    child.on('exit', (code) => { clearTimeout(timer); reject(new Error('サーバーが終了しました: ' + code + ' ' + err)); });
  });
}

// {"責務":"app.js の fetch の代わりを作る。相対の URL をループバックの実サーバーの URL に直して、本物の fetch に渡す","引数":{"base":"http://127.0.0.1:<port> の形の起点"},"戻り値":"(path, opts) => Promise<Response>","副作用":"実サーバーへ HTTP の要求を送る（ループバックのみ）"}
function realFetch(base) {
  return (p, opts) => fetch(base + p, opts);
}

// {"責務":"POST /package の要求を、実サーバーへ直接送って本文を読み切る（通常の応答との比べ用）","引数":{"base":"起点","body":"要求の辞書"},"戻り値":"Promise<辞書>（JSON として読んだ応答）","エラー":"通信の失敗は fetch の例外"}
async function plainPost(base, body) {
  const res = await fetch(base + '/package', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
  });
  return res.json();
}

describe('段階表示を実サーバーで試験する（Z124）', () => {
  let work;
  let child;
  let base;
  let exp;

  // {"責務":"一時フォルダを作り、実サーバーを起動して、app.js を実サーバー向けの fetch で読み込む","引数":{},"戻り値":"なし","副作用":"子プロセスと一時フォルダを作る"}
  before(async () => {
    work = fs.mkdtempSync(path.join(os.tmpdir(), 'chat-stream-real-'));
    const started = await startRealServer(work);
    child = started.child;
    base = 'http://127.0.0.1:' + started.port;
    exp = loadApp(realFetch(base));
  });

  // {"責務":"実サーバーを止め、一時フォルダを消す（失敗しても試験の後始末は必ず行う）","引数":{},"戻り値":"なし","副作用":"子プロセスを止め、一時フォルダを消す"}
  after(() => {
    if (child) { child.kill(); }
    if (work) { fs.rmSync(work, { recursive: true, force: true }); }
  });

  it('(a) 実サーバーの断片は全文が伸びて届き、done の pieces と onPiece の回数が一致する', async () => {
    const seen = [];
    const doc = await exp.post({ kind: 'text', text: 'the team', max_new_tokens: 12, temperature: 0, seed: 0, stream: true },
      undefined, (full) => seen.push(full));
    assert.strictEqual(doc.done, true);
    assert.ok(seen.length >= 1, '断片が一つ以上届く');
    assert.strictEqual(doc.pieces, seen.length, 'done の pieces と断片の数が一致');
    for (let i = 1; i < seen.length; i++) {
      assert.ok(seen[i].startsWith(seen[i - 1]), '前の全文の続きになる');
    }
    assert.strictEqual(doc.text, seen[seen.length - 1], '最後の全文が応答の本文');
  });

  it('(b) 断片の連結は、同じ要求の通常の応答の text と一致する', async () => {
    const req = { kind: 'text', text: 'the team', max_new_tokens: 12, temperature: 0, seed: 0 };
    const seen = [];
    const doc = await exp.post(dictWith(req, { stream: true }), undefined, (full) => seen.push(full));
    const whole = await plainPost(base, req);
    assert.strictEqual(doc.text, whole.text, '段階応答と通常の応答の本文が一致');
    assert.strictEqual(seen[seen.length - 1], whole.text);
  });

  it('(c) 実サーバーの断片を showLive に通すと、一件の要素を作って同じ要素を書き換える', async () => {
    const live = { el: null, idx: -1 };
    const seen = [];
    await exp.post({ kind: 'text', text: 'the team', max_new_tokens: 12, temperature: 0, seed: 0, stream: true },
      undefined, (full) => { seen.push(full); exp.showLive(live, full); });
    assert.ok(live.el, '返答の要素ができる');
    const first = live.el;
    assert.strictEqual(first.innerHTML, '<p>' + seen[seen.length - 1] + '</p>', '最後の本文で書き換わる');
    assert.ok(seen.length >= 1);
    assert.strictEqual(live.el, first, '要素は作り直さない');
  });

  it('(d) 実サーバーが 400 を返す時は例外にし、onPiece は一度も呼ばれない', async () => {
    const seen = [];
    await assert.rejects(
      exp.post({ kind: 'text', text: 'the team', stream: 'yes' }, undefined, (full) => seen.push(full)),
      (e) => {
        assert.match(e.message, /stream は true か false/); // 実サーバーの 400 の文言
        return true;
      }
    );
    assert.deepStrictEqual(seen, []);
  });
});

// {"責務":"辞書の複製に、指定の鍵を足す（要求を変えずに段階応答の要求を作るため）","引数":{"base":"元の辞書","extra":"足す鍵と値"},"戻り値":"新しい辞書","副作用":"なし"}
function dictWith(base, extra) {
  return Object.assign({}, base, extra);
}
