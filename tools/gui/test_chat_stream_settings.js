// チャットの会話の指示・温度・最大トークンが段階応答（package_stream）の要求まで届くことを確かめる煙試験（Y87）。
// 確かめること:
//  (a) app.js: 入れた指示・温度・最大トークンが、送る要求の本文（altBody）に入る。段階応答の要求（stream: true）にしても項目は残る、
//  (b) serve_package.py: 本文の項目が、受け付ける項目（ALLOWED）の中にある。外れると HTTP の段階で 400 になる、
//  (c) package.py: package_stream が指示を利用者の文の前に置き、温度と最大トークンを生成器へ渡す。
// 通信はしない。API（trainer.generate_text_iter）は偽物の応答に差し替え、Python は一時の子プロセス（python3 -I）で動かす。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { execFileSync } = require('child_process');

const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');
const TRAIN_DIR = path.join(__dirname, '..', '..', 'core', 'cmd', 'mods', 'train');
const APP_SRC = fs.readFileSync(path.join(CHAT_DIR, 'app.js'), 'utf8');
const save = require(path.join(CHAT_DIR, 'chat_save.js'));

// 利用者が入れた値（欄の文字列のまま保存されるものも含む）
const SETTINGS = { system_prompt: '箇条書きで答える', temperature: 0.4, max_new_tokens: 96 };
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

// {"責務":"app.js を vm で読み、純粋な関数を取り出す（通信はしない）","戻り値":"module.exports の中身","副作用":"なし"}
function loadAppExports() {
  // 画面の部品（chat_save.js の関数）と空の localStorage だけは本物を渡し、残りは偽の要素にする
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

// 偽の API（trainer.generate_text_iter の代わり）と package_stream を子プロセスで動かす Python の本文
const PY_CHECK = `
import json, sys, types
train_dir, req_text = sys.argv[1], sys.argv[2]
req = json.loads(req_text)
sys.path.insert(0, train_dir)
import serve_package
import package

# 受け付ける項目の検査（serve_package の do_POST と同じ規則）
unknown = sorted(set(req) - serve_package.ALLOWED)

# 偽の API: 受け取った引数を記録し、固定の段階の文字列を返す（ネットワーク・モデルは使わない）
captured = {}
def fake_generate_text_iter(args):
    captured.update(args)
    for piece in ["段", "階", "応答"]:
        yield piece
fake_trainer = types.ModuleType("trainer")
fake_trainer.generate_text_iter = fake_generate_text_iter
sys.modules["trainer"] = fake_trainer

# パッケージの役割は偽の会話モデル（ngram 用の既定の出力先は存在しない）
package._load = lambda package_dir: {"conversation": "/nonexistent/fake-conversation"}

stream_req = {k: v for k, v in req.items() if k not in ("stream",)}
pieces = list(package.package_stream(dict(stream_req, package_dir="/nonexistent/fake-package")))
print(json.dumps({"unknown": unknown, "captured": captured, "pieces": pieces}, ensure_ascii=False))
`;

// {"責務":"app.js の要求の本文を作り、段階応答の要求（stream: true）にした辞書を返す","処理":["設定を app.js に入れる","altBody で本文を作る","stream: true を足す（段階応答の要求の形）","設定を空に戻す"],"引数":{"settings":"会話の指示と生成設定","text":"利用者の文"},"戻り値":"通常の辞書（vm の realm から移した値）","副作用":"app.js の内部の会話の要求を一時的に変える（最後に空へ戻す）"}
function buildStreamBody(settings, text) {
  const exp = loadAppExports();
  exp.applyConvRequest(settings);
  try {
    const body = JSON.parse(JSON.stringify(exp.altBody(text, 1)));
    body.stream = true;
    return body;
  } finally {
    exp.applyConvRequest({});
  }
}

// {"責務":"要求の本文を子プロセスの Python に渡し、受け付け項目の検査と package_stream の結果を受け取る","処理":["本文を JSON の文字列にする","python3 -I で PY_CHECK を動かす（ネットワークに接続しない）","結果の JSON を読んで返す"],"引数":{"body":"要求の本文の辞書"},"戻り値":{"unknown":"ALLOWED に無い項目の並び","captured":"生成器へ渡った引数","pieces":"段階応答の文字列の並び"},"エラー":"Python が失敗したら例外（stderr を含む）","副作用":"子プロセスを一つ起動する"}
function runPackageStream(body) {
  const out = execFileSync('python3', ['-I', '-c', PY_CHECK, TRAIN_DIR, JSON.stringify(body)], {
    encoding: 'utf8',
    timeout: 60000,
  });
  return JSON.parse(out);
}

// 段階応答の要求の本文（app.js が作り、stream: true を足したもの）を一度だけ作って使う
const BODY = buildStreamBody(SETTINGS, USER_TEXT);
// 試験の中で使う結果（子プロセスは一回だけ起動する）
const RESULT = runPackageStream(BODY);

test('app.js: 指示・温度・最大トークンが段階応答の要求の本文に入る', () => {
  assert.strictEqual(BODY.kind, 'text');
  assert.strictEqual(BODY.text, USER_TEXT);
  assert.strictEqual(BODY.system_prompt, SETTINGS.system_prompt);
  assert.strictEqual(BODY.temperature, SETTINGS.temperature);
  assert.strictEqual(BODY.max_new_tokens, SETTINGS.max_new_tokens);
  assert.strictEqual(BODY.stream, true);
});

test('serve_package.py: 本文の項目はすべて受け付ける項目（ALLOWED）の中にある', () => {
  // 受け付けない項目があると、HTTP の段階で 400 になり、段階応答まで届かない
  assert.deepStrictEqual(RESULT.unknown, [], '受け付けない項目: ' + RESULT.unknown.join(','));
});

test('package_stream: 指示は利用者の文の前に入り、温度と最大トークンは生成器へ渡る', () => {
  const prompt = RESULT.captured.prompt;
  assert.strictEqual(typeof prompt, 'string');
  assert.ok(prompt.startsWith(SETTINGS.system_prompt), '指示が先頭に入る');
  assert.ok(prompt.endsWith(USER_TEXT), '利用者の文が末尾に残る');
  assert.strictEqual(RESULT.captured.temperature, SETTINGS.temperature);
  assert.strictEqual(RESULT.captured.max_new_tokens, SETTINGS.max_new_tokens);
});

test('package_stream: 偽の応答の段階が順に返り、保存の形に影響しない（空の指示なら従来どおり）', () => {
  assert.deepStrictEqual(RESULT.pieces, ['段', '階', '応答']);
  // 空の指示の時は、要求の文字列が利用者の文だけになる（従来の動作）
  const plainBody = JSON.parse(JSON.stringify(buildStreamBody({}, USER_TEXT)));
  const plain = runPackageStream(plainBody);
  assert.strictEqual(plain.captured.prompt, USER_TEXT);
});
