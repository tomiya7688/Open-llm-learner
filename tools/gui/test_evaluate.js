// evaluate.js の試験。規則の判定は値から単体で試験し、画面を使う試験は一時的な静的サーバーで行う。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFile } = require('child_process');
const {
  ruleControlsExist,
  ruleRoundTrip,
  ruleContrast,
  ruleNoHorizontalScroll,
  ruleHistory,
  ruleStop,
  ruleRegenerate,
  ruleImageSend,
  ruleImageGenerate,
  ruleMarkdown,
  ruleClearHistory,
  ruleTokenPrompt,
  ruleModelSwitch,
  summarize,
} = require('./evaluate');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css' };
const SCRIPT = path.join(__dirname, 'evaluate.js');
const CHAT_DIR = path.join(__dirname, '..', '..', 'gui', 'chat');

/**
 * {"責務":"フォルダを配る一時サーバーを起動する（api があれば先に試す）","引数":{"dir":"配るフォルダ","api":"(req,res)=>真偽の関数（省略可）。true なら処理済み"},"戻り値":"{server,port}"}
 */
function serve(dir, api) {
  const server = http.createServer((req, res) => {
    if (api && api(req, res)) return;
    const pathname = req.url.split('?')[0];
    const name = pathname === '/' ? 'index.html' : path.basename(pathname);
    const file = path.join(dir, name);
    if (!fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
    res.end(fs.readFileSync(file));
  });
  return new Promise((resolve) => server.listen(0, '127.0.0.1', () => resolve({ server, port: server.address().port })));
}

/**
 * {"責務":"/package に返答する API の代わり（テスト用）","引数":{"req":"要求","res":"応答"},"戻り値":"処理したら真"}
 */
function fakeApi(req, res) {
  if (req.method === 'POST' && req.url === '/package') {
    req.resume();
    res.writeHead(200, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({ text: '返答です' }));
    return true;
  }
  return false;
}

/**
 * {"責務":"evaluate.js を別プロセスで走らせる（サーバーを止めないよう非同期）","引数":{"port":"ポート"},"戻り値":"Promise<{status,json}>"}
 */
function run(port) {
  return new Promise((resolve) => {
    execFile(process.execPath, [SCRIPT, String(port)], { encoding: 'utf8' }, (err, stdout, stderr) => {
      resolve({ status: err ? err.code : 0, json: JSON.parse(stdout), stderr });
    });
  });
}

/**
 * {"責務":"規則の名前で結果を引く","引数":{"json":"評価の JSON","name":"規則の名前"},"戻り値":"規則の結果"}
 */
function findRule(json, name) {
  return json.rules.find((r) => r.name === name);
}

test('規則 (a): 入力欄と送信ボタンの有無で合否が決まる', () => {
  assert.strictEqual(ruleControlsExist({ inputFound: true, sendFound: true }).status, 'pass');
  const noSend = ruleControlsExist({ inputFound: true, sendFound: false });
  assert.strictEqual(noSend.status, 'fail');
  assert.ok(noSend.reason.includes('送信ボタン'));
  assert.strictEqual(ruleControlsExist({ inputFound: false, sendFound: false }).status, 'fail');
});

test('規則 (b): 送れない・応答が無い・/package が無い時は不合格ではなく未確認', () => {
  assert.strictEqual(ruleRoundTrip({ tried: false, response: null, botText: null }).status, 'unknown');
  const none = ruleRoundTrip({ tried: true, response: null, botText: null });
  assert.strictEqual(none.status, 'unknown');
  assert.ok(none.reason.includes('応答なし'));
  assert.strictEqual(ruleRoundTrip({ tried: true, response: { status: 404 }, botText: null }).status, 'unknown');
  assert.strictEqual(ruleRoundTrip({ tried: true, response: { status: 501 }, botText: null }).status, 'unknown');
});

test('規則 (b): 返答が応答欄に出れば pass、出なければ fail', () => {
  assert.strictEqual(ruleRoundTrip({ tried: true, response: { status: 200 }, botText: '返答' }).status, 'pass');
  assert.strictEqual(ruleRoundTrip({ tried: true, response: { status: 200 }, botText: null }).status, 'fail');
  assert.strictEqual(ruleRoundTrip({ tried: true, response: { status: 200 }, botText: '  ' }).status, 'fail');
  assert.strictEqual(ruleRoundTrip({ tried: true, response: { status: 500 }, botText: null }).status, 'fail');
});

test('規則 (c): 違反は fail、判定できない文字は unknown、全部通れば pass', () => {
  assert.strictEqual(ruleContrast({ violations: 2, incomplete: 0, passes: 10 }).status, 'fail');
  assert.strictEqual(ruleContrast({ violations: 0, incomplete: 1, passes: 10 }).status, 'unknown');
  assert.strictEqual(ruleContrast({ violations: 0, incomplete: 0, passes: 0 }).status, 'unknown');
  assert.strictEqual(ruleContrast({ violations: 0, incomplete: 0, passes: 10 }).status, 'pass');
  // 違反と未確認が両方あれば、違反を優先して fail
  assert.strictEqual(ruleContrast({ violations: 1, incomplete: 1, passes: 10 }).status, 'fail');
});

test('規則 (d): 文書の幅が表示幅を超えたら fail', () => {
  assert.strictEqual(ruleNoHorizontalScroll({ scrollWidth: 390, clientWidth: 390, width: 390 }).status, 'pass');
  const over = ruleNoHorizontalScroll({ scrollWidth: 600, clientWidth: 390, width: 390 });
  assert.strictEqual(over.status, 'fail');
  assert.ok(over.reason.includes('210px'));
});

test('規則 (e): 再読込の後に発言が出れば pass、出なければ fail、試せない・保存できない時は unknown', () => {
  assert.strictEqual(ruleHistory({ tried: true, storageOk: true, reappeared: true }).status, 'pass');
  assert.strictEqual(ruleHistory({ tried: true, storageOk: true, reappeared: false }).status, 'fail');
  assert.strictEqual(ruleHistory({ tried: false, storageOk: null, reappeared: false }).status, 'unknown');
  const noStorage = ruleHistory({ tried: true, storageOk: false, reappeared: false });
  assert.strictEqual(noStorage.status, 'unknown');
  assert.ok(noStorage.reason.includes('localStorage'));
});

test('規則 (f): 停止ボタンが無ければ fail、送信中が見えなければ unknown、停止した旨が出れば pass', () => {
  const base = { tried: true, buttonExists: true, busyObserved: true, stoppedText: true, undecided: false };
  assert.strictEqual(ruleStop(base).status, 'pass');
  assert.strictEqual(ruleStop({ ...base, stoppedText: false }).status, 'fail');
  assert.strictEqual(ruleStop({ ...base, buttonExists: false }).status, 'fail');
  assert.strictEqual(ruleStop({ ...base, busyObserved: false, stoppedText: false }).status, 'unknown');
  // 応答が先に失敗した時は、停止の良し悪しを判定できないため unknown
  assert.strictEqual(ruleStop({ ...base, stoppedText: false, undecided: true }).status, 'unknown');
  assert.strictEqual(ruleStop({ tried: false, buttonExists: false, busyObserved: false, stoppedText: false, undecided: false }).status, 'unknown');
});

test('規則 (g): 返答が無い時は unknown、2xx と新しい返答で pass、サーバーが無い時は unknown', () => {
  const ok = { buttonExists: true, hadReply: true, response: { status: 200 }, botAfter: '返答' };
  assert.strictEqual(ruleRegenerate(ok).status, 'pass');
  assert.strictEqual(ruleRegenerate({ ...ok, hadReply: false }).status, 'unknown');
  assert.strictEqual(ruleRegenerate({ ...ok, buttonExists: false }).status, 'fail');
  assert.strictEqual(ruleRegenerate({ ...ok, botAfter: null }).status, 'fail');
  assert.strictEqual(ruleRegenerate({ ...ok, response: { status: 500 }, botAfter: null }).status, 'fail');
  assert.strictEqual(ruleRegenerate({ ...ok, response: { status: 404 }, botAfter: null }).status, 'unknown');
  assert.strictEqual(ruleRegenerate({ ...ok, response: null, botAfter: null }).status, 'fail');
});

test('規則 (h): 画像の機能が無ければ unknown、応答が無い・/package が無ければ unknown、説明が出れば pass', () => {
  assert.strictEqual(ruleImageSend({ visible: false, response: null, botText: null }).status, 'unknown');
  assert.strictEqual(ruleImageSend({ visible: true, response: null, botText: null }).status, 'unknown');
  assert.strictEqual(ruleImageSend({ visible: true, response: { status: 405 }, botText: null }).status, 'unknown');
  assert.strictEqual(ruleImageSend({ visible: true, response: { status: 200 }, botText: '画像の説明: 猫' }).status, 'pass');
  assert.strictEqual(ruleImageSend({ visible: true, response: { status: 200 }, botText: '返答' }).status, 'fail');
  assert.strictEqual(ruleImageSend({ visible: true, response: { status: 500 }, botText: null }).status, 'fail');
});

test('規則 (i): 画像の生成は、機能が無ければ unknown、指示文と画像が出れば pass、出なければ fail', () => {
  const ok = { visible: true, response: { status: 200 }, botText: '画像の指示文: 青い四角', hasCanvas: true };
  assert.strictEqual(ruleImageGenerate(ok).status, 'pass');
  assert.strictEqual(ruleImageGenerate({ ...ok, visible: false }).status, 'unknown');
  assert.strictEqual(ruleImageGenerate({ ...ok, response: null }).status, 'unknown');
  assert.strictEqual(ruleImageGenerate({ ...ok, response: { status: 404 } }).status, 'unknown');
  assert.strictEqual(ruleImageGenerate({ ...ok, hasCanvas: false }).status, 'fail');
  assert.strictEqual(ruleImageGenerate({ ...ok, botText: '返答' }).status, 'fail');
  assert.strictEqual(ruleImageGenerate({ ...ok, response: { status: 500 }, botText: null }).status, 'fail');
});

test('規則 (j): Markdown は、描画関数が無ければ unknown、変換とエスケープが揃えば pass', () => {
  const html = '<p><strong>太字</strong> と <code>code</code> &lt;script&gt;</p>';
  assert.strictEqual(ruleMarkdown({ available: true, html }).status, 'pass');
  assert.strictEqual(ruleMarkdown({ available: false, html: null }).status, 'unknown');
  assert.strictEqual(ruleMarkdown({ available: true, html: '<p>太字 code</p>' }).status, 'fail');
  assert.strictEqual(ruleMarkdown({ available: true, html: html + '<script>x</script>' }).status, 'fail');
});

test('規則 (k): 履歴を消すは、空になれば pass、残れば fail、ボタンが無ければ fail、発言が無ければ unknown', () => {
  const ok = { tried: true, buttonExists: true, before: 4, after: 0, afterReload: 0 };
  assert.strictEqual(ruleClearHistory(ok).status, 'pass');
  assert.strictEqual(ruleClearHistory({ ...ok, afterReload: 2 }).status, 'fail');
  assert.strictEqual(ruleClearHistory({ ...ok, after: 1 }).status, 'fail');
  assert.strictEqual(ruleClearHistory({ ...ok, buttonExists: false }).status, 'fail');
  assert.strictEqual(ruleClearHistory({ ...ok, before: 0 }).status, 'unknown');
  assert.strictEqual(ruleClearHistory({ ...ok, tried: false }).status, 'unknown');
});

test('規則 (l): トークンの入力欄は、401 の後に出れば pass、前から見える・出ない・欄が無いなら fail', () => {
  const ok = { tried: true, boxExists: true, visibleBefore: false, visibleAfter: true };
  assert.strictEqual(ruleTokenPrompt(ok).status, 'pass');
  assert.strictEqual(ruleTokenPrompt({ ...ok, visibleAfter: false }).status, 'fail');
  assert.strictEqual(ruleTokenPrompt({ ...ok, visibleBefore: true }).status, 'fail');
  assert.strictEqual(ruleTokenPrompt({ ...ok, boxExists: false }).status, 'fail');
  assert.strictEqual(ruleTokenPrompt({ ...ok, tried: false }).status, 'unknown');
});

test('規則 (m): モデルの切り替えは、2 件だけ出て選んだ model を送れば pass', () => {
  const ok = { tried: true, selectExists: true, shownWithOne: false, shownWithTwo: true, sentModel: 'm-b', chosen: 'm-b' };
  assert.strictEqual(ruleModelSwitch(ok).status, 'pass');
  assert.strictEqual(ruleModelSwitch({ ...ok, shownWithOne: true }).status, 'fail');
  assert.strictEqual(ruleModelSwitch({ ...ok, shownWithTwo: false, chosen: null }).status, 'fail');
  assert.strictEqual(ruleModelSwitch({ ...ok, sentModel: null }).status, 'fail');
  assert.strictEqual(ruleModelSwitch({ ...ok, selectExists: false }).status, 'fail');
  assert.strictEqual(ruleModelSwitch({ ...ok, tried: false }).status, 'unknown');
});

test('summarize: 全規則が pass の時だけ真。fail・unknown・空は真にしない', () => {
  const p = { name: 'a', status: 'pass', reason: '' };
  assert.strictEqual(summarize([p, { ...p, name: 'b' }]).pass, true);
  assert.strictEqual(summarize([p, { ...p, status: 'fail' }]).pass, false);
  assert.strictEqual(summarize([p, { ...p, status: 'unknown' }]).pass, false);
  assert.strictEqual(summarize([]).pass, false);
});

test('evaluate: サーバーが無い時は往復が未確認になり、終了コードは 1', async () => {
  const { server, port } = await serve(CHAT_DIR);
  try {
    const { status, json, stderr } = await run(port);
    assert.strictEqual(stderr, '');
    assert.strictEqual(json.pass, false);
    assert.strictEqual(status, 1);
    assert.strictEqual(findRule(json, 'controls_exist').status, 'pass');
    assert.strictEqual(findRule(json, 'round_trip').status, 'unknown');
    // 送った発言は履歴に保存されて再読込で出るため pass。返答が無いので再生成は未確認、停止は応答の失敗で判定できず未確認
    assert.strictEqual(findRule(json, 'history').status, 'pass');
    assert.strictEqual(findRule(json, 'regenerate').status, 'unknown');
    assert.strictEqual(findRule(json, 'stop').status, 'unknown');
    assert.strictEqual(findRule(json, 'image_send').status, 'unknown');
    assert.strictEqual(findRule(json, 'image_generate').status, 'unknown');
    assert.strictEqual(findRule(json, 'markdown').status, 'pass');
    assert.strictEqual(findRule(json, 'token_prompt').status, 'pass');
    assert.strictEqual(findRule(json, 'clear_history').status, 'pass');
    assert.strictEqual(findRule(json, 'model_switch').status, 'pass');
    assert.strictEqual(json.rules.length, 13);
    for (const name of ['controls_exist', 'round_trip', 'history', 'stop', 'regenerate', 'image_send',
      'contrast_aa', 'no_horizontal_scroll']) {
      const r = findRule(json, name);
      assert.ok(r, name);
      assert.ok(['pass', 'fail', 'unknown'].includes(r.status));
      assert.strictEqual(typeof r.reason, 'string');
    }
  } finally { server.close(); }
});

test('evaluate: /package が応答すれば往復は pass、終了コードは pass に従う', async () => {
  const { server, port } = await serve(CHAT_DIR, fakeApi);
  try {
    const { status, json } = await run(port);
    assert.strictEqual(findRule(json, 'round_trip').status, 'pass');
    // 返答があるので、再生成は送り直して返答が出る（pass）。画像の機能は無いので未確認。停止は速い応答で揺れるため状態だけ確かめる
    assert.strictEqual(findRule(json, 'history').status, 'pass');
    assert.strictEqual(findRule(json, 'regenerate').status, 'pass');
    assert.strictEqual(findRule(json, 'image_send').status, 'unknown');
    assert.ok(['pass', 'fail', 'unknown'].includes(findRule(json, 'stop').status));
    assert.strictEqual(json.pass, json.rules.every((r) => r.status === 'pass'));
    assert.strictEqual(status, json.pass ? 0 : 1);
  } finally { server.close(); }
});

test('evaluate: 入力欄が無く色が薄く横に広い画面は fail を出す', async () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'eval-broken-'));
  fs.writeFileSync(path.join(tmp, 'index.html'),
    '<!DOCTYPE html><html lang="ja"><head><title>x</title></head><body>' +
    '<p style="color:#aaa;background:#fff">薄い文字</p><div style="width:600px">横に広い</div>' +
    '</body></html>');
  const { server, port } = await serve(tmp);
  try {
    const { status, json } = await run(port);
    assert.strictEqual(status, 1);
    assert.strictEqual(json.pass, false);
    assert.strictEqual(findRule(json, 'controls_exist').status, 'fail');
    assert.strictEqual(findRule(json, 'round_trip').status, 'unknown');
    assert.strictEqual(findRule(json, 'contrast_aa').status, 'fail');
    assert.strictEqual(findRule(json, 'no_horizontal_scroll').status, 'fail');
  } finally { server.close(); fs.rmSync(tmp, { recursive: true, force: true }); }
});
