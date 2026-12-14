// gui/chat/app.js の会話の一件削除と全件削除の確認の試験（U1406）。
// 純粋な関数 withoutAt は、画面の初期化を流さずに vm で取り出して試す。
// 画面の操作（消すボタン・確認の文）は、一時的な静的サーバーとブラウザ（Playwright の Chromium）で試す。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { chromium } = require('playwright');

const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');
const APP_SRC = fs.readFileSync(path.join(CHAT_DIR, 'app.js'), 'utf8');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };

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
 * {"責務":"app.js を vm で読み、純粋な関数を取り出す","戻り値":"module.exports の中身（withoutAt・定型文の関数）","副作用":"なし（ブラウザや通信は使わない）"}
 */
function loadExports() {
  const sandbox = { module: { exports: {} }, window: stub(), document: stub(), fetch: stub() };
  vm.createContext(sandbox);
  vm.runInContext(APP_SRC, sandbox, { filename: 'app.js' });
  return sandbox.module.exports;
}

const EXP = loadExports();
const { withoutAt } = EXP;

// vm の中で作られた配列は別の realm なので、比べる前に通常の配列へ直す（deepStrictEqual の型の比べ方のため）
const plain = (v) => JSON.parse(JSON.stringify(v));
const parseSnippets = (raw) => plain(EXP.parseSnippets(raw));
const addSnippet = (list, name, text) => plain(EXP.addSnippet(list, name, text));
const removeSnippet = (list, name) => plain(EXP.removeSnippet(list, name));

test('U1406: 中ほどの発言を一件外し、前後の順序を保つ', () => {
  const list = [{ role: 'user', text: 'a' }, { role: 'bot', text: 'b' }, { role: 'user', text: 'c' }];
  assert.deepStrictEqual(withoutAt(list, 1), [{ role: 'user', text: 'a' }, { role: 'user', text: 'c' }]);
});

test('U1406: 先頭と末尾の発言も外せる', () => {
  const list = ['x', 'y', 'z'];
  assert.deepStrictEqual(withoutAt(list, 0), ['y', 'z']);
  assert.deepStrictEqual(withoutAt(list, 2), ['x', 'y']);
});

test('U1406: 一件しか無い時に外すと空の配列になる', () => {
  assert.deepStrictEqual(withoutAt([{ role: 'user', text: 'a' }], 0), []);
});

test('U1406: 範囲外・整数でない位置は、内容を変えずに返す', () => {
  const list = ['x', 'y'];
  for (const idx of [-1, 2, 99, 0.5, NaN, Infinity, '1', null, undefined]) {
    assert.deepStrictEqual(withoutAt(list, idx), ['x', 'y'], `位置 ${String(idx)}`);
  }
  assert.deepStrictEqual(withoutAt([], 0), []);
});

test('U1406: 元の配列は変わらず、戻り値は別の配列になる', () => {
  const list = [{ role: 'user', text: 'a' }, { role: 'bot', text: 'b' }];
  const before = JSON.stringify(list);
  const out = withoutAt(list, 0);
  assert.strictEqual(JSON.stringify(list), before, '元の配列の中身が変わらない');
  assert.strictEqual(list.length, 2, '元の配列の長さが変わらない');
  assert.notStrictEqual(out, list, '戻り値は新しい配列');
  const same = withoutAt(list, 9);
  assert.notStrictEqual(same, list, '範囲外でも戻り値は複製');
});

// ---- 画面の試験 ----

/**
 * {"責務":"gui/chat を配る一時サーバーを起動する（/package は空の機能の応答だけ返す）","戻り値":"{server,port}"}
 */
function startChat() {
  const server = http.createServer((req, res) => {
    if (req.method === 'POST' && req.url === '/package') {
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify({ models: [] }));
      return;
    }
    const name = req.url === '/' ? 'index.html' : path.basename(req.url.split('?')[0]);
    const file = path.join(CHAT_DIR, name);
    if (req.url.startsWith('/resources') || !fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
    res.end(fs.readFileSync(file));
  });
  return new Promise((resolve) => server.listen(0, '127.0.0.1', () => resolve({ server, port: server.address().port })));
}

const HISTORY = [
  { role: 'user', text: 'いち' },
  { role: 'bot', text: 'に' },
  { role: 'user', text: 'さん' },
];

/**
 * {"責務":"履歴を入れた画面をブラウザで開き、試験の処理を行う","引数":{"fn":"(page)=>Promise の試験の処理"},"副作用":"ブラウザを起動して閉じる"}
 */
async function withSeededPage(fn) {
  const { server, port } = await startChat();
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:${port}/`);
    await page.evaluate((h) => window.localStorage.setItem('oll.chat.history.v1', JSON.stringify(h)), HISTORY);
    await page.reload();
    await page.waitForSelector('.msg-del', { timeout: 10000 });
    await fn(page);
  } finally {
    await browser.close();
    server.closeAllConnections();
    server.close();
  }
}

/**
 * {"責務":"保存されている履歴を読む","引数":{"page":"画面"},"戻り値":"履歴の配列（Promise）"}
 */
function savedHistory(page) {
  return page.evaluate(() => JSON.parse(window.localStorage.getItem('oll.chat.history.v1')));
}

test('U1406: 消すボタンで、その発言だけが画面と保存から消え、表示の形は変わらない', async () => {
  await withSeededPage(async (page) => {
    assert.strictEqual(await page.locator('.msg-del').count(), 3, '発言ごとに消すボタンが付く');
    assert.strictEqual(await page.textContent('.msg.user >> nth=0'), 'いち', '発言の本文は消すボタンを含まない');
    await page.locator('.msg-del').nth(1).click();
    assert.strictEqual(await page.locator('.msg').count(), 2, '一件だけ消える');
    assert.deepStrictEqual(await page.locator('.msg').allTextContents(), ['いち', 'さん']);
    assert.deepStrictEqual(await savedHistory(page), [{ role: 'user', text: 'いち' }, { role: 'user', text: 'さん' }], '保存し直される');
    assert.match(await page.textContent('#status'), /発言を消しました/);
  });
});

test('U1406: 「履歴を消す」は確認を出し、了承しなければ残る', async () => {
  await withSeededPage(async (page) => {
    let message = '';
    page.once('dialog', (d) => { message = d.message(); d.dismiss(); });
    await page.click('#clear');
    assert.match(message, /会話 3 件を消します/, '件数を含む確認の文');
    assert.strictEqual(await page.locator('.msg').count(), 3, '了承しなければ消えない');
    assert.deepStrictEqual(await savedHistory(page), HISTORY, '保存も変わらない');
  });
});

test('U1406: 「履歴を消す」を了承すると、空にして保存し直す', async () => {
  await withSeededPage(async (page) => {
    page.once('dialog', (d) => d.accept());
    await page.click('#clear');
    assert.strictEqual(await page.locator('.msg').count(), 0);
    assert.deepStrictEqual(await savedHistory(page), []);
  });
});

// ---- 定型文（U1801）。純粋な関数 parseSnippets・addSnippet・removeSnippet を vm で取り出して試す ----

test('U1801: 壊れた保存値は空の一覧になる', () => {
  for (const raw of [null, undefined, '', '{', 'not json', '{"name":"a","text":"b"}', '"text"', '42', 'null']) {
    assert.deepStrictEqual(parseSnippets(raw), [], `保存値 ${String(raw)}`);
  }
});

test('U1801: 要素のうち名前と本文が空でない文字列のものだけ残す', () => {
  const raw = JSON.stringify([
    { name: 'あ', text: 'いい' },
    { name: 1, text: 'x' },
    { name: 'い', text: null },
    { name: '  ', text: 'x' },
    { name: 'う', text: '' },
    null,
    'str',
    { name: 'え', text: 'お', extra: true },
  ]);
  assert.deepStrictEqual(parseSnippets(raw), [{ name: 'あ', text: 'いい' }, { name: 'え', text: 'お' }]);
});

test('U1801: 一覧は 50 件までに切って読む', () => {
  const raw = JSON.stringify(Array.from({ length: 60 }, (_, i) => ({ name: `n${i}`, text: 't' })));
  const out = parseSnippets(raw);
  assert.strictEqual(out.length, 50);
  assert.strictEqual(out[49].name, 'n49');
});

test('U1801: 追加すると末尾に足し、元の一覧は変えない', () => {
  const list = [{ name: 'a', text: 'x' }];
  const r = addSnippet(list, '  b  ', '本文');
  assert.strictEqual(r.error, null);
  assert.deepStrictEqual(r.list, [{ name: 'a', text: 'x' }, { name: 'b', text: '本文' }]);
  assert.strictEqual(list.length, 1, '元の配列は変わらない');
});

test('U1801: 名前か本文が空なら拒否し、理由を返す', () => {
  for (const [name, text] of [['', 'x'], ['   ', 'x'], [null, 'x'], ['a', ''], ['a', '  \n'], ['a', undefined]]) {
    const r = addSnippet([], name, text);
    assert.strictEqual(typeof r.error, 'string', `名前 ${String(name)} 本文 ${String(text)}`);
    assert.deepStrictEqual(r.list, []);
  }
});

test('U1801: 本文は 4000 文字まで。4001 文字は拒否し、4000 文字は通る', () => {
  assert.strictEqual(addSnippet([], 'ok', 'あ'.repeat(4000)).error, null);
  const over = addSnippet([], 'ng', 'あ'.repeat(4001));
  assert.match(over.error, /4000 文字/);
  assert.deepStrictEqual(over.list, []);
});

test('U1801: 一覧が 50 件のとき、新しい名前は拒否し、同じ名前の置き換えは通る', () => {
  const full = Array.from({ length: 50 }, (_, i) => ({ name: `n${i}`, text: 't' }));
  const reject = addSnippet(full, 'new', 'x');
  assert.match(reject.error, /50 件/);
  assert.strictEqual(reject.list.length, 50);
  const replace = addSnippet(full, 'n3', '更新');
  assert.strictEqual(replace.error, null, '件数の上限に当たっても置き換えは通る');
  assert.strictEqual(replace.list.length, 50);
  assert.deepStrictEqual(replace.list[3], { name: 'n3', text: '更新' });
});

test('U1801: 同じ名前の保存は本文を置き換え、件数は増えず順序も保つ', () => {
  const list = [{ name: 'a', text: '一' }, { name: 'b', text: '二' }];
  const r = addSnippet(list, 'a', '新しい');
  assert.strictEqual(r.error, null);
  assert.deepStrictEqual(r.list, [{ name: 'a', text: '新しい' }, { name: 'b', text: '二' }]);
});

test('U1801: removeSnippet は名前の一件を外し、無い名前では内容を変えない', () => {
  const list = [{ name: 'a', text: '一' }, { name: 'b', text: '二' }, { name: 'c', text: '三' }];
  assert.deepStrictEqual(removeSnippet(list, 'b'), [{ name: 'a', text: '一' }, { name: 'c', text: '三' }]);
  assert.deepStrictEqual(removeSnippet(list, '無い'), list);
  assert.strictEqual(list.length, 3, '元の配列は変わらない');
  assert.deepStrictEqual(removeSnippet([], 'a'), []);
});

// ---- 補助（U1910）。単位換算・和暦・伏せ字・表記の検査の純粋な関数を vm で取り出して試す ----
const formatConvert = (text) => EXP.formatConvert(text);
const formatWareki = (text, today) => EXP.formatWareki(text, today);
const formatRedact = (text) => EXP.formatRedact(text);
const formatTerms = (text, raw) => EXP.formatTerms(text, raw);
const findPersonal = (text) => plain(EXP.findPersonal(text));
const maskPersonal = (text) => plain(EXP.maskPersonal(text));
const parseTermPairs = (raw) => plain(EXP.parseTermPairs(raw));
const findTerms = (text, pairs) => plain(EXP.findTerms(text, pairs));

test('U1910: 単位換算は「数値 単位 から 単位」の形だけを受け、結果を文にする', () => {
  assert.strictEqual(formatConvert('10 km から m'), '10 km = 10000 m');
  assert.strictEqual(formatConvert('1 inch から cm'), '1 inch = 2.54 cm');
  assert.strictEqual(formatConvert('-3.5 kg から g'), '-3.5 kg = -3500 g');
  assert.strictEqual(formatConvert('0 C から F'), '0 C = 32 F');
  assert.strictEqual(formatConvert('32 F から C'), '32 F = 0 C');
  assert.strictEqual(formatConvert('0 C から K'), '0 C = 273.15 K');
  assert.strictEqual(formatConvert(''), '', '空の入力は何も出さない');
});

test('U1910: 単位換算の拒否（形・種類の違い・未知の単位・有限でない値）', () => {
  assert.match(formatConvert('10 km'), /書き方|形/);
  assert.match(formatConvert('abc'), /書き方|形/);
  assert.match(formatConvert('1 m から g'), /種類の違う/);
  assert.match(formatConvert('1 foo から m'), /知らない単位/);
  assert.match(EXP.convertUnitValue(NaN, 'm', 'cm').error, /数値/);
});

test('U1910: 単位換算の往復の誤差は 1e-9 以内', () => {
  const r1 = EXP.convertUnitValue(1, 'kg', 'lb');
  const back = EXP.convertUnitValue(r1.value, 'lb', 'kg');
  assert.ok(Math.abs(back.value - 1) < 1e-9, `往復 ${back.value}`);
  const k = EXP.convertUnitValue(20, 'C', 'K');
  const c = EXP.convertUnitValue(k.value, 'K', 'C');
  assert.ok(Math.abs(c.value - 20) < 1e-9, `温度の往復 ${c.value}`);
});

test('U1910: 和暦は西暦の日付（YYYY-MM-DD）だけを受け、元号の境目と元年を正しく扱う', () => {
  const today = '2026-12-14';
  assert.strictEqual(formatWareki('2026-12-14', today), '令和8年12月14日');
  assert.strictEqual(formatWareki('2019-05-01', today), '令和元年5月1日');
  assert.strictEqual(formatWareki('2019-04-30', today), '平成31年4月30日');
  assert.strictEqual(formatWareki('1989-01-07', today), '昭和64年1月7日');
  assert.strictEqual(formatWareki('1868-10-23', today), '明治元年10月23日');
  assert.strictEqual(formatWareki('2024-02-29', today), '令和6年2月29日', 'うるう日');
  assert.strictEqual(formatWareki('', today), '');
});

test('U1910: 和暦の拒否（不正な日付・未来・明治より前・形）', () => {
  const today = '2026-12-14';
  assert.match(formatWareki('2023-02-29', today), /YYYY-MM-DD/, '実在しない日');
  assert.match(formatWareki('2026/12/14', today), /YYYY-MM-DD/, '区切りの形');
  assert.match(formatWareki('2999-01-01', today), /未来/);
  assert.match(formatWareki('1868-10-22', today), /対象外/);
});

test('U1910: 伏せ字は電話・メール・郵便番号を「＊」にし、年号や金額は伏せない', () => {
  const text = '電話 03-1234-5678 と 090-1234-5678、メール a.b@example.com、〒123-4567 東京';
  const r = maskPersonal(text);
  assert.strictEqual(r.count, 4);
  assert.ok(!/1234|example|123-4567/.test(r.masked), `伏せ残り: ${r.masked}`);
  assert.ok(r.masked.includes('＊'));
  assert.ok(r.masked.length < text.length, '見つかった箇所は一つの＊に置き換わる（文字数は短くなる）');
  const plainText = '2026年の売上は1,000円、ID 12345';
  assert.deepStrictEqual(maskPersonal(plainText), { masked: plainText, count: 0 });
});

test('U1910: 伏せ字の種類と重なり（電話を郵便番号として二重に数えない・空の入力）', () => {
  assert.deepStrictEqual(findPersonal('090-1234-5678').map((h) => h.kind), ['電話']);
  assert.deepStrictEqual(findPersonal('09012345678').map((h) => h.kind), ['電話']);
  assert.deepStrictEqual(findPersonal('〒123-4567').map((h) => h.kind), ['郵便番号']);
  assert.deepStrictEqual(findPersonal(''), []);
  assert.deepStrictEqual(maskPersonal(''), { masked: '', count: 0 });
  assert.strictEqual(formatRedact(''), '');
  assert.strictEqual(formatRedact('連絡先 090-1234-5678'), '伏せた件数: 1 件\n連絡先 ＊');
});

test('U1910: 表記の対は「禁止語,推奨語」の行だけを採り、既定は空', () => {
  assert.deepStrictEqual(parseTermPairs(''), []);
  assert.deepStrictEqual(parseTermPairs(undefined), []);
  assert.deepStrictEqual(
    parseTermPairs('ら抜き,可能\r\n\n,推奨だけ\n禁止だけ\n a , b \n'),
    [{ ban: 'ら抜き', prefer: '可能' }, { ban: 'a', prefer: 'b' }]);
});

test('U1910: 表記の検査は大文字小文字を区別せず、重なりも両方返す', () => {
  const hits = findTerms('Apple apple', [{ ban: 'APPLE', prefer: 'fruit' }]);
  assert.deepStrictEqual(hits.map((h) => h.start), [0, 6]);
  assert.strictEqual(findTerms('aaa', [{ ban: 'aa', prefer: 'x' }]).length, 2, '重なる位置は両方');
});

test('U1910: 表記の検査の結果の文（対が空・文が空・見つからない・見つかる）', () => {
  assert.match(formatTerms('文', ''), /対の表が空/, '既定は検査しない');
  assert.strictEqual(formatTerms('', 'a,b'), '');
  assert.strictEqual(formatTerms('無し', 'a,b'), '禁止語は見つかりませんでした');
  assert.strictEqual(formatTerms('みつかる', 'みつ,見つ'), '「みつ」→「見つ」（0〜2 文字目）');
});

// 読み上げ（U1917）の純粋な関数。対応の判定は環境を引数で渡し、音声は鳴らさない。
const speechEnv = (over) => Object.assign({
  speechSynthesis: { speak() {}, cancel() {} },
  SpeechSynthesisUtterance: function () {},
}, over);

test('U1917: speechSynthesis と SpeechSynthesisUtterance の両方がある時だけ対応とみなす', () => {
  assert.strictEqual(EXP.speechSupported(speechEnv({})), true);
  assert.strictEqual(EXP.speechSupported(speechEnv({ SpeechSynthesisUtterance: undefined })), false);
  assert.strictEqual(EXP.speechSupported(speechEnv({ speechSynthesis: undefined })), false);
  assert.strictEqual(EXP.speechSupported(speechEnv({ speechSynthesis: { cancel() {} } })), false);
  assert.strictEqual(EXP.speechSupported(speechEnv({ speechSynthesis: null })), false);
  assert.strictEqual(EXP.speechSupported({}), false);
  assert.strictEqual(EXP.speechSupported(null), false);
});

test('U1917: 見出し・箇条書き・番号・強調・インラインコードの記号を取り除く', () => {
  const src = '# 見出し\n- 一つ目\n2. 二つ目\n**太字**と*斜体*と`コード`です';
  assert.strictEqual(EXP.speechText(src), '見出し\n一つ目\n二つ目\n太字と斜体とコードです');
});

test('U1917: コードの囲みは捨てて中身は残し、リンクは文字だけ読む', () => {
  const src = '例:\n```js\nconst a = 1;\n```\n[公式](https://example.com) を見てください';
  assert.strictEqual(EXP.speechText(src), '例:\nconst a = 1;\n公式 を見てください');
});

test('U1917: 読む内容が無ければ空の文字列にする', () => {
  assert.strictEqual(EXP.speechText(''), '');
  assert.strictEqual(EXP.speechText('   \n  '), '');
  assert.strictEqual(EXP.speechText('```\n```'), '');
  assert.strictEqual(EXP.speechText('# \n- '), '');
  assert.strictEqual(EXP.speechText(undefined), '');
});

test('U1917: 本文の HTML 風の文字はそのまま読む（画面には出さず、読み上げの文字列にだけ使う）', () => {
  assert.strictEqual(EXP.speechText('<b>x</b>'), '<b>x</b>');
});
