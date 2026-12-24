// 学習画面の検証の報告（Z207）と頻出の誤り組の一覧（Z212）の試験。
// 確かめること: (a) 頻出の誤り組から、その組に合う入力の記録だけが元の順序で取れる、(b) 一致が無い組は空、
// (c) 件数の上限は既定の 5 件、(d) app.js の実行の経路が検証の報告を renderValidationReport と renderErrorPairs に渡す。
// 読み込むのは gui/learn の画面の部品（index.html の script の順）と app.js。DOM は最小の偽物で置き換える（ブラウザは使わない）。
// 失敗があれば終了コード 1。実行: node tools/gui/test_learn_z207_z212.js
'use strict';
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const LEARN_DIR = path.join(__dirname, '..', '..', 'gui', 'learn');

// {"責務":"偽物の要素（どの呼び出しも何もせず、自分自身を返す）を作る","処理":["関数を包んだ Proxy を作り、プロパティの読み書きと呼び出しを受け流す","Symbol.toPrimitive は空文字、then は undefined（Promise と誤認させない）を返す"],"引数":{},"戻り値":"偽物の要素（Proxy）","副作用":"なし","エラー":"なし"}
function makeStub() {
  const fn = function () {};
  const stub = new Proxy(fn, {
    get: (t, k) => (k === Symbol.toPrimitive ? () => '' : k === 'then' ? undefined : k === Symbol.iterator ? function* () {} : stub),
    apply: () => stub,
    construct: () => stub,
    set: () => true,
    has: () => true,
  });
  return stub;
}

// {"責務":"index.html の script の順に、画面の部品と app.js を一つの文脈で読み込む","処理":["index.html から /learn/static/ の script の並びを読む","偽物の window・document を用意して文脈を作る","順に読み込み、読み込みの失敗は標準エラーに出す"],"引数":{},"戻り値":"window 相当の文脈（LearnApp などを持つ）","副作用":"ファイルの読み込み","エラー":"読み込みの例外は標準エラーに出して続ける"}
function loadPage() {
  const html = fs.readFileSync(path.join(LEARN_DIR, 'index.html'), 'utf8');
  const files = [...html.matchAll(/<script src="\/learn\/static\/([^"]+)"><\/script>/g)].map((m) => m[1]);
  const sandbox = {
    document: makeStub(),
    localStorage: makeStub(),
    navigator: makeStub(),
    location: { search: '', href: '' },
    console,
    setTimeout: () => 0,
    setInterval: () => 0,
    clearTimeout: () => {},
    clearInterval: () => {},
    addEventListener: () => {},
    fetch: () => Promise.resolve(makeStub()),
    URL: makeStub(),
    Blob: makeStub(),
    MutationObserver: function () { return makeStub(); },
    Promise, JSON, Object, Array, Math, Number, String, Error, Date, RegExp, Symbol,
    isFinite, parseInt, parseFloat, encodeURIComponent, decodeURIComponent,
  };
  sandbox.window = sandbox;
  sandbox.self = sandbox;
  vm.createContext(sandbox);
  for (const f of files) {
    try {
      vm.runInContext(fs.readFileSync(path.join(LEARN_DIR, f), 'utf8'), sandbox, { filename: f });
    } catch (e) {
      console.error('読み込みに失敗: ' + f + ': ' + e.message);
    }
  }
  return sandbox;
}

// {"責務":"結果を JSON に通して別の実行環境（vm の文脈）の辞書と比べ、値の一致を確かめる","処理":["got を JSON の往復で通常の値にする","want と深く等しいかを assert で確かめる"],"引数":{"got":"検査する値","want":"期待する値"},"戻り値":"なし","副作用":"なし","エラー":"一致しなければ assert の例外を投げる"}
function same(got, want) {
  assert.deepStrictEqual(JSON.parse(JSON.stringify(got)), want);
}

// 固定の試験データ。猫→犬の誤りが一件、鳥→猫が一件、猫→猫（正解）が一件、魚→魚が一件
const RECORDS = [
  { input: '猫', pred: 'cat', gold: 'cat' },
  { input: '犬', pred: 'dog', gold: 'cat' },
  { input: '鳥', pred: 'cat', gold: 'bird' },
  { input: '魚', pred: 'fish', gold: 'fish' },
];

// {"責務":"試験の名前と検査の関数の組を並べ、順に実行する（ケースは app.js の組の照合を読み込んだ文脈で行う）","処理":["各ケースを実行し、失敗があれば記録する","失敗数で終了コードを決める"],"引数":{},"戻り値":"なし","副作用":"結果を標準出力に出し、失敗時は終了コード 1"}
const page = loadPage();
const LA = page.LearnApp;
const cases = [
  ['Z212: 組 (cat, dog) には、その組の入力の記録だけが返る', () => {
    same(
      LA.errorExamplesForPair(RECORDS, { gold: 'cat', pred: 'dog', count: 1 }),
      [{ input: '犬', pred: 'dog', gold: 'cat' }]
    );
  }],
  ['Z212: 組 (bird, cat) には、正解が鳥の記録だけが返る（予測が同じ猫でも正解が違えば別）', () => {
    same(
      LA.errorExamplesForPair(RECORDS, { gold: 'bird', pred: 'cat', count: 1 }),
      [{ input: '鳥', pred: 'cat', gold: 'bird' }]
    );
  }],
  ['Z212: 正解と予測が同じ組（猫→猫）は、正解の記録だけを返す', () => {
    same(
      LA.errorExamplesForPair(RECORDS, { gold: 'cat', pred: 'cat', count: 1 }),
      [{ input: '猫', pred: 'cat', gold: 'cat' }]
    );
  }],
  ['Z212: 一致する記録が無い組は空の配列になる', () => {
    same(LA.errorExamplesForPair(RECORDS, { gold: 'fish', pred: 'cat', count: 1 }), []);
  }],
  ['Z212: 件数の上限は既定の 5 件で、元の順序のまま打ち切る', () => {
    const many = [];
    for (let i = 0; i < 7; i++) { many.push({ input: 'x' + i, pred: 'dog', gold: 'cat' }); }
    const got = LA.errorExamplesForPair(many, { gold: 'cat', pred: 'dog', count: 7 });
    assert.strictEqual(got.length, 5);
    same(got.map((r) => r.input), ['x0', 'x1', 'x2', 'x3', 'x4']);
  }],
  ['Z212: 入力の記録を書き換えない（同じ配列を二度使っても同じ結果）', () => {
    const copy = JSON.parse(JSON.stringify(RECORDS));
    LA.errorExamplesForPair(copy, { gold: 'cat', pred: 'dog', count: 1 });
    same(copy, RECORDS);
  }],
  ['Z207/Z212: 検証の報告の実行の経路は、報告を renderValidationReport に、要求の records を renderErrorPairs に渡す', () => {
    const src = fs.readFileSync(path.join(LEARN_DIR, 'app.js'), 'utf8');
    assert.ok(src.includes('if (op === "utility_validation_report_op")'), '分岐が無い');
    assert.ok(src.includes('renderValidationReport(payload);'), 'Z207 の呼び出しが無い');
    assert.ok(src.includes('renderErrorPairs(payload, chk.req.records);'), 'Z212 の呼び出しが無い');
  }],
  ['Z212: 誤りの例の部品（error_examples.js）が読み込まれている', () => {
    assert.ok(page.OllErrorExamples && typeof page.OllErrorExamples.topErrorExamples === 'function');
  }],
];

// {"責務":"各ケースを実行し、失敗を数えて結果を標準出力に出す","処理":["cases を順に実行し、例外を捕まえて失敗として数える","成功と失敗の行を出す"],"引数":{},"戻り値":"失敗の件数","副作用":"標準出力への書き出し"}
function runAll() {
  let failed = 0;
  for (const [name, fn] of cases) {
    try {
      fn();
      console.log('ok   - ' + name);
    } catch (e) {
      failed += 1;
      console.log('FAIL - ' + name + '\n       ' + (e && e.message ? e.message : String(e)));
    }
  }
  console.log(`# ${cases.length - failed} passed, ${failed} failed`);
  return failed;
}

process.exitCode = runAll() === 0 ? 0 : 1;
