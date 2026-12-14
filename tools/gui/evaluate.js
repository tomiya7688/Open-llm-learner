#!/usr/bin/env node
// GUI の評価機（U392・U453）。gui/chat の画面を Playwright で開き、規則ごとの合否を JSON で出す。
// 規則: (a) 入力欄と送信ボタン、(b) 送信の往復、(c) 色のコントラスト（WCAG AA）、(d) 幅 390px の横スクロール、
//       (e) 履歴の保存と再表示、(f) 停止、(g) 再生成、(h) 画像の送信、(n) 学習画面の試し打ち（静的）。
// 判定できない規則は unknown にする（例: サーバーが無い、画像の機能が出ていない、停止を押す前に応答が終わった）。
// pass になるのは全規則が pass の時だけ。fail も unknown（未確認）も合格にしない。
// 使い方: node evaluate.js [URL またはポート番号]（既定は http://127.0.0.1:8080/）
// 終了コード: pass が真なら 0、偽なら 1。実行そのものが失敗した時は 2。
'use strict';
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const { resolveUrl } = require('./self_review');

const VIEWPORT = { width: 390, height: 844 };
const API_PATH = '/package';
// サーバーが /package を持たない時の応答。この時は不合格ではなく未確認にする
const MISSING_API_STATUS = [404, 405, 501];
const INPUT_SELECTOR = '#form input[type="text"]'; // 発言の入力欄（トークン欄など他の form は含めない）
const SEND_SELECTOR = '#form button[type="submit"], #form input[type="submit"]';
const BOT_SELECTOR = '.msg.bot';
const USER_SELECTOR = '.msg.user';
const MSG_SELECTOR = '.msg';
const STOP_SELECTOR = '#stop';
const STOP_VISIBLE_SELECTOR = '#stop:not([hidden])';
const REGEN_SELECTOR = '#regen';
const IMAGE_PICK_SELECTOR = '#image-pick';
const FILE_SELECTOR = '#image-file';
const IMAGE_GEN_SELECTOR = '#image-gen';
const CLEAR_SELECTOR = '#clear';
const TOKEN_BOX_SELECTOR = '#token-box';
const MODEL_SWITCH_SELECTOR = '#model-switch';
const MODEL_SELECT_SELECTOR = '#model-select';
const MODEL_SETTLE_MS = 500; // capabilities の応答が画面に反映されるのを待つ時間
const GEN_MESSAGE = '青い四角';
// Markdown の見本。強調・コードに加え、エスケープされるべき script タグを含む
const MARKDOWN_SAMPLE = '**太字** と `code` <script>alert(1)</script>';
const ROUND_TRIP_TIMEOUT_MS = 5000;
const BOT_WAIT_MS = 3000;
const STOP_WAIT_MS = 1000; // 送信中の「停止」が出るのを待つ時間。出る前に応答が終われば未確認にする
const TEST_MESSAGE = '評価テスト';
const STOP_MESSAGE = '停止評価テスト';
// 画像の送信の試験に使う 1×1 の PNG（画面は 32×32 に縮小して送る）
const PROBE_PNG_BASE64 = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==';
const AXE_PATH = require.resolve('axe-core/axe.min.js');

/**
 * {"責務":"規則の結果を同じ形の値にする","処理":["名前・合否・理由を一つのオブジェクトにまとめる"],
 *  "引数":{"name":"規則の名前","status":"pass|fail|unknown","reason":"理由（日本語）"},"戻り値":"{name,status,reason}"}
 */
function rule(name, status, reason) {
  return { name, status, reason };
}

/**
 * {"責務":"規則 (a) 入力欄と送信ボタンが存在するかを判定","処理":["入力欄の有無を見る","送信ボタンの有無を見る","両方あれば pass、無いものを理由に書く"],
 *  "引数":{"dom":"{inputFound:真偽, sendFound:真偽}（DOM から集めた値）"},"戻り値":"規則の結果",
 *  "補足":"判定だけを行い、ブラウザには触らない"}
 */
function ruleControlsExist(dom) {
  const missing = [];
  if (!dom.inputFound) missing.push('入力欄');
  if (!dom.sendFound) missing.push('送信ボタン');
  if (missing.length === 0) return rule('controls_exist', 'pass', '入力欄と送信ボタンがあります');
  return rule('controls_exist', 'fail', `${missing.join('と')}が見つかりません`);
}

/**
 * {"責務":"規則 (b) 送信の往復が返答まで届いたかを判定","処理":["送れなかった時は未確認","応答が無い・/package が無い時は未確認","返答の文字があれば pass、無ければ fail"],
 *  "引数":{"obs":"{tried:真偽, response:null|{status:数値}, botText:文字列|null}（送信の観測値）"},"戻り値":"規則の結果",
 *  "補足":"サーバーが無い環境で不合格にしないため、未確認（unknown）を使う"}
 */
function ruleRoundTrip(obs) {
  const name = 'round_trip';
  if (!obs.tried) return rule(name, 'unknown', '入力欄か送信ボタンが無いため、送信を試せず未確認です');
  if (!obs.response) return rule(name, 'unknown', '応答なし: POST ' + API_PATH + ' の応答が無いため未確認です（サーバーが無い可能性）');
  if (MISSING_API_STATUS.includes(obs.response.status)) {
    return rule(name, 'unknown', `サーバーに ${API_PATH} が無いため未確認です（HTTP ${obs.response.status}）`);
  }
  if (typeof obs.botText === 'string' && obs.botText.trim() !== '') {
    return rule(name, 'pass', '応答欄に返答が出ました');
  }
  return rule(name, 'fail', `返答が応答欄に出ません（HTTP ${obs.response.status}）`);
}

/**
 * {"責務":"規則 (c) 文字の色のコントラストが WCAG AA を満たすかを判定","処理":["違反があれば fail","判定できない文字があれば unknown","検査した文字が無ければ unknown、全部通れば pass"],
 *  "引数":{"counts":"{violations:数値, incomplete:数値, passes:数値}（axe の color-contrast の該当ノード数）"},"戻り値":"規則の結果",
 *  "補足":"基準は axe-core の color-contrast（通常の文字 4.5:1）"}
 */
function ruleContrast(counts) {
  const name = 'contrast_aa';
  if (counts.violations > 0) {
    return rule(name, 'fail', `WCAG AA（4.5:1）を満たさない文字が ${counts.violations} 件あります`);
  }
  if (counts.incomplete > 0) {
    return rule(name, 'unknown', `背景色を機械的に判定できない文字が ${counts.incomplete} 件あり、未確認です`);
  }
  if (counts.passes === 0) return rule(name, 'unknown', '検査できる文字がありません');
  return rule(name, 'pass', `WCAG AA（4.5:1）を満たします（検査した文字 ${counts.passes} 件）`);
}

/**
 * {"責務":"規則 (d) 幅 390px で横スクロールが出ないかを判定","処理":["文書の幅が表示幅を超えていれば fail","超えていなければ pass"],
 *  "引数":{"m":"{scrollWidth:数値, clientWidth:数値, width:数値}（文書の幅の測定値）"},"戻り値":"規則の結果"}
 */
function ruleNoHorizontalScroll(m) {
  const name = 'no_horizontal_scroll';
  if (m.scrollWidth > m.clientWidth) {
    return rule(name, 'fail', `幅 ${m.width}px で横に ${m.scrollWidth - m.clientWidth}px はみ出しています`);
  }
  return rule(name, 'pass', `幅 ${m.width}px で横スクロールはありません`);
}

/**
 * {"責務":"文字列に、空でない文字があるかを判定する","処理":["文字列でなければ偽","空白を除いて一文字でもあれば真"],
 *  "引数":{"s":"判定する値（文字列・null・未定義を含む）"},"戻り値":"真偽"}
 */
function hasText(s) {
  return typeof s === 'string' && s.trim() !== '';
}

/**
 * {"責務":"規則 (e) 送った発言が再読込の後も表示されるか（履歴の保存と再表示）を判定","処理":["試せなければ未確認","localStorage が使えなければ未確認","再読込の後に発言が出れば pass、出なければ fail"],
 *  "引数":{"obs":"{tried:真偽, storageOk:真偽, reappeared:真偽}（送信と再読込の観測値）"},"戻り値":"規則の結果"}
 */
function ruleHistory(obs) {
  const name = 'history';
  if (!obs.tried) return rule(name, 'unknown', '入力欄か送信ボタンが無いため、履歴を試せず未確認です');
  if (obs.storageOk === false) return rule(name, 'unknown', 'localStorage が使えないため、履歴の保存は未確認です');
  if (obs.reappeared) return rule(name, 'pass', '送った発言が再読込の後も表示されました');
  return rule(name, 'fail', '送った発言が再読込の後に表示されません');
}

/**
 * {"責務":"規則 (f) 送信中の「停止」で送信を止め、停止した旨が出るかを判定","処理":["試せなければ未確認","停止ボタンが無ければ fail","送信中の表示が出ない・押せなかった時は未確認","停止した旨が出れば pass","応答が先に終わった・失敗した時は未確認（停止の良し悪しを判定できない）","送信が終わらなければ fail"],
 *  "引数":{"obs":"{tried:真偽, buttonExists:真偽, busyObserved:真偽, stoppedText:真偽, undecided:真偽}（停止の観測値）"},"戻り値":"規則の結果",
 *  "補足":"応答が速いと送信中の表示が出ないため、その時は未確認にする。サーバーが無く応答が失敗した時も、停止の良し悪しは判定できないため未確認にする"}
 */
function ruleStop(obs) {
  const name = 'stop';
  if (!obs.tried) return rule(name, 'unknown', '入力欄か送信ボタンが無いため、停止を試せず未確認です');
  if (!obs.buttonExists) return rule(name, 'fail', '「停止」ボタンが画面にありません');
  if (!obs.busyObserved) return rule(name, 'unknown', '送信中の表示が出る前に応答が終わったため、停止を試せず未確認です');
  if (obs.stoppedText) return rule(name, 'pass', '「停止」で送信を止め、停止した旨を表示しました');
  if (obs.undecided) return rule(name, 'unknown', '停止の前に応答が終わった（または失敗した）ため、停止を判定できず未確認です');
  return rule(name, 'fail', '「停止」を押しても送信が止まらず、停止した旨も表示されません');
}

/**
 * {"責務":"規則 (g) 返答の後の「再生成」で同じ発言を送り直し、返答が出るかを判定","処理":["返答が無ければ未確認（送り直す対象が無い）","再生成ボタンが無ければ fail","サーバーが無い（404・405・501）時は未確認","2xx の応答と新しい返答があれば pass、なければ fail"],
 *  "引数":{"obs":"{buttonExists:真偽, hadReply:真偽, response:null|{status:数値}, botAfter:文字列|null}（再生成の観測値）"},"戻り値":"規則の結果"}
 */
function ruleRegenerate(obs) {
  const name = 'regenerate';
  if (!obs.hadReply) return rule(name, 'unknown', '返答が無いため、再生成を試せず未確認です');
  if (!obs.buttonExists) return rule(name, 'fail', '「再生成」ボタンが画面にありません');
  if (obs.response && MISSING_API_STATUS.includes(obs.response.status)) {
    return rule(name, 'unknown', `サーバーに ${API_PATH} が無いため未確認です（HTTP ${obs.response.status}）`);
  }
  const ok = obs.response && obs.response.status >= 200 && obs.response.status < 300;
  if (ok && hasText(obs.botAfter)) return rule(name, 'pass', '再生成で返答が出ました');
  return rule(name, 'fail', `再生成で返答が出ません（${obs.response ? 'HTTP ' + obs.response.status : '要求が送られませんでした'}）`);
}

/**
 * {"責務":"規則 (h) 画像の送信で、画像の説明が返答欄に出るかを判定","処理":["画像の機能が画面に出ていなければ未確認","応答が無い・/package が無い時は未確認","返答欄に「画像の説明」が出れば pass、出なければ fail"],
 *  "引数":{"obs":"{visible:真偽, response:null|{status:数値}, botText:文字列|null}（画像の送信の観測値）"},"戻り値":"規則の結果",
 *  "補足":"画像の機能が無い配信は不合格ではなく未確認にする（画面は機能を隠すため）"}
 */
function ruleImageSend(obs) {
  const name = 'image_send';
  if (!obs.visible) return rule(name, 'unknown', '画像の機能が画面に出ていないため、画像の送信は未確認です');
  if (!obs.response) return rule(name, 'unknown', '応答なし: 画像の送信の応答が無いため未確認です（サーバーが無い可能性）');
  if (MISSING_API_STATUS.includes(obs.response.status)) {
    return rule(name, 'unknown', `サーバーに ${API_PATH} が無いため未確認です（HTTP ${obs.response.status}）`);
  }
  if (hasText(obs.botText) && obs.botText.includes('画像の説明')) {
    return rule(name, 'pass', '画像を送ると、画像の説明が返答欄に出ました');
  }
  return rule(name, 'fail', `画像の説明が返答欄に出ません（HTTP ${obs.response.status}）`);
}

/**
 * {"責務":"規則 (i) 画像の生成で、指示文と生成した画像が返答欄に出るかを判定","処理":["「画像を生成」が見えなければ未確認","応答が無い・/package が無い時は未確認","「画像の指示文」と画像（canvas）が返答欄にあれば pass、なければ fail"],
 *  "引数":{"obs":"{visible:真偽, response:null|{status:数値}, botText:文字列|null, hasCanvas:真偽}（画像の生成の観測値）"},"戻り値":"規則の結果",
 *  "補足":"画像生成の機能が無い配信では、画面がボタンを隠すため不合格ではなく未確認にする"}
 */
function ruleImageGenerate(obs) {
  const name = 'image_generate';
  if (!obs.visible) return rule(name, 'unknown', '画像を生成する機能が画面に出ていないため、未確認です');
  if (!obs.response) return rule(name, 'unknown', '応答なし: 画像の生成の応答が無いため未確認です（サーバーが無い可能性）');
  if (MISSING_API_STATUS.includes(obs.response.status)) {
    return rule(name, 'unknown', `サーバーに ${API_PATH} が無いため未確認です（HTTP ${obs.response.status}）`);
  }
  if (hasText(obs.botText) && obs.botText.includes('画像の指示文') && obs.hasCanvas) {
    return rule(name, 'pass', '画像を生成すると、指示文と画像が返答欄に出ました');
  }
  return rule(name, 'fail', `生成した画像が返答欄に出ません（HTTP ${obs.response.status}）`);
}

/**
 * {"責務":"規則 (j) Markdown の描画（強調・コード）と、HTML のエスケープを判定","処理":["描画関数が無ければ未確認","強調とコードのタグが出ていなければ fail","生の script タグが残っていれば fail","全部満たせば pass"],
 *  "引数":{"obs":"{available:真偽, html:文字列|null}（見本の文を描画した HTML）"},"戻り値":"規則の結果",
 *  "補足":"画面の描画関数 window.OllMarkdown.render を、見本の文で直接呼んで確かめる"}
 */
function ruleMarkdown(obs) {
  const name = 'markdown';
  if (!obs.available || typeof obs.html !== 'string') {
    return rule(name, 'unknown', 'Markdown の描画関数が画面に無いため未確認です');
  }
  if (/<script/i.test(obs.html)) return rule(name, 'fail', '見本の script タグがエスケープされず、そのまま残っています');
  if (!/<strong>/.test(obs.html) || !/<code>/.test(obs.html)) {
    return rule(name, 'fail', '太字（strong）かコード（code）に変換されていません');
  }
  return rule(name, 'pass', '強調とコードを変換し、HTML はエスケープされました');
}

/**
 * {"責務":"規則 (k) 「履歴を消す」で画面と保存の履歴が空になるかを判定","処理":["試せなければ未確認","ボタンが無ければ fail","消す前に発言が無ければ未確認","消した後に画面か再読込に発言が残れば fail、なければ pass"],
 *  "引数":{"obs":"{tried:真偽, buttonExists:真偽, before:数値, after:数値, afterReload:数値}（発言の数の観測値）"},"戻り値":"規則の結果"}
 */
function ruleClearHistory(obs) {
  const name = 'clear_history';
  if (!obs.tried) return rule(name, 'unknown', '入力欄か送信ボタンが無いため、履歴を消す操作を試せず未確認です');
  if (!obs.buttonExists) return rule(name, 'fail', '「履歴を消す」ボタンが画面にありません');
  if (!(obs.before > 0)) return rule(name, 'unknown', '消す前に発言が無いため未確認です');
  if (obs.after === 0 && obs.afterReload === 0) return rule(name, 'pass', '「履歴を消す」で、画面と再読込の後の履歴が空になりました');
  return rule(name, 'fail', `履歴が残っています（消した後 ${obs.after} 件、再読込の後 ${obs.afterReload} 件）`);
}

/**
 * {"責務":"規則 (l) 401 の時に、トークンの入力欄が出るかを判定","処理":["試せなければ未確認","入力欄が元から無ければ fail","401 の前から見えていれば fail（隠す規則に反する）","401 の後に見えれば pass"],
 *  "引数":{"obs":"{tried:真偽, boxExists:真偽, visibleBefore:真偽, visibleAfter:真偽}（401 を返す偽の配信での観測値）"},"戻り値":"規則の結果"}
 */
function ruleTokenPrompt(obs) {
  const name = 'token_prompt';
  if (!obs.tried) return rule(name, 'unknown', '入力欄か送信ボタンが無いため、401 を試せず未確認です');
  if (!obs.boxExists) return rule(name, 'fail', 'トークンの入力欄が画面にありません');
  if (obs.visibleBefore) return rule(name, 'fail', 'トークンの入力欄が 401 の前から見えています');
  if (obs.visibleAfter) return rule(name, 'pass', '401 の応答で、トークンの入力欄が出ました');
  return rule(name, 'fail', '401 の応答を受けても、トークンの入力欄が出ません');
}

/**
 * {"責務":"規則 (m) モデルの切り替えが、2 件以上の時だけ出て、選んだ model を送るかを判定","処理":["試せなければ未確認","選択欄が元から無ければ fail","1 件の時に出ていれば fail","2 件の時に出ていなければ fail","選んだ model が送られていなければ fail、全部満たせば pass"],
 *  "引数":{"obs":"{tried:真偽, selectExists:真偽, shownWithOne:真偽, shownWithTwo:真偽, sentModel:文字列|null, chosen:文字列|null}"},"戻り値":"規則の結果"}
 */
function ruleModelSwitch(obs) {
  const name = 'model_switch';
  if (!obs.tried) return rule(name, 'unknown', '入力欄か送信ボタンが無いため、モデルの切り替えを試せず未確認です');
  if (!obs.selectExists) return rule(name, 'fail', 'モデルの選択欄が画面にありません');
  if (obs.shownWithOne) return rule(name, 'fail', 'モデルが 1 件だけなのに、選択欄が出ています');
  if (!obs.shownWithTwo) return rule(name, 'fail', 'モデルが 2 件あるのに、選択欄が出ません');
  if (obs.sentModel !== obs.chosen || !obs.chosen) {
    return rule(name, 'fail', `選んだモデル（${obs.chosen}）が要求に付きません（送った値: ${obs.sentModel}）`);
  }
  return rule(name, 'pass', '2 件以上の時だけ選択欄が出て、選んだ model を送りました');
}

/**
 * {"責務":"規則 (n) 学習画面（gui/learn）に試し打ちの欄があり、長さ・文脈の上限と案内を持つかを静的に判定する（U562）","処理":["画面の HTML が読めなければ未確認","成果物の選択欄・入力欄・長さの欄・結果の欄・案内が揃っているか見る","画面の JS が package_run を呼び、上限の文言を持つか見る"],
 *  "引数":{"obs":"{html:文字列|null, js:文字列|null}（gui/learn/index.html と app.js の本文）"},"戻り値":"規則の結果","補足":"ブラウザは使わず、ファイルの内容だけを見る"}
 */
function ruleLearnTrial(obs) {
  const name = 'learn_trial';
  if (typeof obs.html !== 'string' || typeof obs.js !== 'string') return rule(name, 'unknown', '学習画面のファイルが読めず未確認です');
  const missing = ['trial-model', 'trial-text', 'trial-max', 'trial-out', 'trial-empty']
    .filter((id) => !obs.html.includes(`id="${id}"`));
  if (missing.length) return rule(name, 'fail', `学習画面に試し打ちの部品がありません: ${missing.join(', ')}`);
  if (!obs.js.includes('package_run')) return rule(name, 'fail', '学習画面が package_run を呼んでいません');
  if (!obs.js.includes('上限を超えています') || !obs.js.includes('長すぎます')) return rule(name, 'fail', '長さ・文脈の上限を日本語で拒否する文言がありません');
  return rule(name, 'pass', '学習画面に試し打ちの欄と、長さ・文脈の拒否の文言があります');
}

/**
 * {"責務":"学習画面（gui/learn）の HTML と JS を読む（U562）","引数":{},"戻り値":"{html, js}。読めないものは null"}
 */
function readLearnFiles() {
  const dir = path.join(__dirname, '..', '..', 'gui', 'learn');
  const read = (n) => { try { return fs.readFileSync(path.join(dir, n), 'utf8'); } catch (e) { return null; } };
  return { html: read('index.html'), js: read('app.js') };
}

/**
 * {"責務":"全規則の結果から合否をまとめる","処理":["規則が一つも無ければ不合格","全規則が pass の時だけ合格"],
 *  "引数":{"rules":"規則の結果の配列"},"戻り値":"{pass:真偽, rules:配列}",
 *  "補足":"fail も unknown も合格にしない"}
 */
function summarize(rules) {
  const pass = rules.length > 0 && rules.every((r) => r.status === 'pass');
  return { pass, rules };
}

/**
 * {"責務":"axe の結果からノード数を数える","処理":["各分類の nodes の長さを足す"],
 *  "引数":{"list":"axe の violations・incomplete・passes の配列"},"戻り値":"ノード数"}
 */
function countNodes(list) {
  return list.reduce((n, item) => n + item.nodes.length, 0);
}

/**
 * {"責務":"送信の往復を一度試し、観測値を集める","処理":["応答を受ける準備をする","入力欄に文字を入れて送信する","応答の状態を読む","応答欄の最後の返答を読む"],
 *  "引数":{"page":"Playwright の Page"},"戻り値":"{tried,response,botText}",
 *  "副作用":"画面に発言が一つ増える"}
 */
async function observeRoundTrip(page) {
  // 送信前に待ち受けを作っておく（応答が先に来ても取り逃がさないため）
  const responded = page
    .waitForResponse(
      (r) => r.request().method() === 'POST' && new URL(r.url()).pathname === API_PATH,
      { timeout: ROUND_TRIP_TIMEOUT_MS },
    )
    .catch(() => null);
  await page.fill(INPUT_SELECTOR, TEST_MESSAGE);
  await page.click(SEND_SELECTOR);
  const res = await responded;
  if (res) {
    // 応答があっても返答の描画は少し遅れるので、返答の出現を短く待つ
    await page.waitForSelector(BOT_SELECTOR, { timeout: BOT_WAIT_MS }).catch(() => null);
  }
  const botText = await page.$$eval(BOT_SELECTOR, (els) => (els.length ? els[els.length - 1].textContent : null));
  return { tried: true, response: res ? { status: res.status() } : null, botText };
}

/**
 * {"責務":"POST /package の応答かどうかを判定する（待ち受けの条件に使う）","処理":["メソッドが POST で、パスが /package なら真"],
 *  "引数":{"r":"Playwright の Response"},"戻り値":"真偽"}
 */
function isPackagePost(r) {
  return r.request().method() === 'POST' && new URL(r.url()).pathname === API_PATH;
}

/**
 * {"責務":"送信中（送れない状態）が終わるまで短く待つ","処理":["送信ボタンが有効になるまで待つ（待ち切れたら何もしない）"],
 *  "引数":{"page":"Playwright の Page"},"戻り値":"なし","副作用":"待つだけで画面は変えない"}
 */
async function waitIdle(page) {
  await page.waitForFunction(() => !document.getElementById('send').disabled, null, { timeout: BOT_WAIT_MS })
    .catch(() => null);
}

/**
 * {"責務":"画面の最後の要素が返答（bot）になるまで待ち、その返答の文字を読む","処理":["最後の要素が bot になるか、待ち時間が切れるまで待つ","最後の返答の文字を返す（無ければ null）"],
 *  "引数":{"page":"Playwright の Page"},"戻り値":"返答の文字（無ければ null）","副作用":"なし"}
 */
async function readLastBot(page) {
  await page.waitForFunction(() => {
    const els = document.querySelectorAll('.msg');
    return els.length > 0 && els[els.length - 1].classList.contains('bot');
  }, null, { timeout: BOT_WAIT_MS }).catch(() => null);
  return page.$$eval(BOT_SELECTOR, (els) => (els.length ? els[els.length - 1].textContent : null));
}

/**
 * {"責務":"送った発言が再読込の後も出るかを、同じ文脈の別のページで確かめる（履歴の保存と再表示）","処理":["localStorage が使えるかを調べる","同じ文脈で新しいページを開き、利用者の発言を読む","発言の中に評価の文があれば再表示と判定する"],
 *  "引数":{"context":"Playwright の BrowserContext（localStorage を共有する）","page":"送信に使った Page","url":"評価する URL"},
 *  "戻り値":"{tried,storageOk,reappeared}","副作用":"新しいページを一つ開いて閉じる"}
 */
async function observeHistory(context, page, url) {
  const storageOk = await page.evaluate(() => {
    try {
      window.localStorage.setItem('__oll_probe', '1');
      window.localStorage.removeItem('__oll_probe');
      return true;
    } catch (e) {
      return false;
    }
  });
  const again = await context.newPage();
  try {
    await again.goto(url, { waitUntil: 'load' });
    const texts = await again.$$eval(USER_SELECTOR, (els) => els.map((e) => e.textContent));
    return { tried: true, storageOk, reappeared: texts.some((t) => t.includes(TEST_MESSAGE)) };
  } finally {
    await again.close();
  }
}

/**
 * {"責務":"返答の後の「再生成」を一度押し、同じ発言が送り直されて返答が出るかを観測する","処理":["再生成ボタンの有無と、最後が返答かを見る","返答があれば、送信の待ち受けを作ってから再生成を押す","応答と、その後の返答の文字を読む"],
 *  "引数":{"page":"Playwright の Page"},"戻り値":"{buttonExists,hadReply,response,botAfter}","副作用":"画面に返答が一つ増える（再生成）"}
 */
async function observeRegenerate(page) {
  const buttonExists = (await page.$(REGEN_SELECTOR)) !== null;
  const hadReply = await page.$$eval(MSG_SELECTOR, (els) =>
    els.length > 0 && els[els.length - 1].classList.contains('bot'));
  if (!buttonExists || !hadReply) return { buttonExists, hadReply, response: null, botAfter: null };
  await waitIdle(page);
  const responded = page.waitForResponse(isPackagePost, { timeout: ROUND_TRIP_TIMEOUT_MS }).catch(() => null);
  await page.click(REGEN_SELECTOR, { timeout: STOP_WAIT_MS }).catch(() => null);
  const res = await responded;
  const botAfter = res ? await readLastBot(page) : null;
  return { buttonExists, hadReply, response: res ? { status: res.status() } : null, botAfter };
}

/**
 * {"責務":"送信中に「停止」を押し、停止した旨が出るかを観測する","処理":["停止ボタンの有無を見る","発言を送り、送信中の「停止」が出るのを短く待つ","出たら押し、停止した旨の表示を待つ"],
 *  "引数":{"page":"Playwright の Page"},"戻り値":"{tried,buttonExists,busyObserved,stoppedText}",
 *  "副作用":"画面に発言が一つ増える（応答は止まる）",
 *  "補足":"応答が速いと送信中の表示が出ないため、busyObserved が偽になり未確認になる"}
 */
async function observeStop(page) {
  const buttonExists = (await page.$(STOP_SELECTOR)) !== null;
  await waitIdle(page);
  await page.fill(INPUT_SELECTOR, STOP_MESSAGE);
  await page.click(SEND_SELECTOR);
  let busyObserved = await page.waitForSelector(STOP_VISIBLE_SELECTOR, { timeout: STOP_WAIT_MS })
    .then(() => true, () => false);
  let stoppedText = false;
  let undecided = false;
  if (busyObserved) {
    // 押せなかった時（押す前に応答が終わり、停止が隠れた時）は、停止の良し悪しを判定しない
    busyObserved = await page.click(STOP_SELECTOR, { timeout: STOP_WAIT_MS }).then(() => true, () => false);
  }
  if (busyObserved) {
    // 送信が終わる（送信ボタンが有効になる）まで待つ。終わらなければ停止が効いていない
    const ended = await page.waitForFunction(
      () => !document.getElementById('send').disabled,
      null,
      { timeout: BOT_WAIT_MS },
    ).then(() => true, () => false);
    if (ended) {
      const text = await page.$eval('#status', (el) => el.textContent);
      stoppedText = /停止しました/.test(text);
      // 停止の表示が無いまま終わった時は、応答が先に終わった（または失敗した）ため判定できない
      undecided = !stoppedText;
    }
  }
  return { tried: true, buttonExists, busyObserved, stoppedText, undecided };
}

/**
 * {"責務":"画像を送る操作の有無を見て、使える時は画像を一枚送り、返答を観測する","処理":["画像を送るボタンが見えるかを見る（見えなければ送らない）","PNG を入力欄に入れ、応答を待つ","返答の文字を読む"],
 *  "引数":{"page":"Playwright の Page"},"戻り値":"{visible,response,botText}","副作用":"画面に画像の発言が一つ増える"}
 */
async function observeImage(page) {
  const visible = await page.$eval(IMAGE_PICK_SELECTOR, (el) => !el.hidden).catch(() => false);
  if (!visible) return { visible: false, response: null, botText: null };
  await waitIdle(page);
  const responded = page.waitForResponse(isPackagePost, { timeout: ROUND_TRIP_TIMEOUT_MS }).catch(() => null);
  await page.setInputFiles(FILE_SELECTOR, {
    name: 'probe.png',
    mimeType: 'image/png',
    buffer: Buffer.from(PROBE_PNG_BASE64, 'base64'),
  });
  const res = await responded;
  const botText = res ? await readLastBot(page) : null;
  return { visible: true, response: res ? { status: res.status() } : null, botText };
}

/**
 * {"責務":"画像を生成する操作を試し、指示文と画像が返答欄に出るかを観測する","処理":["「画像を生成」が見えるかを見る（見えなければ押さない）","入力欄に指示文を入れて押し、応答を待つ","最後の返答の文字と canvas の有無を読む"],
 *  "引数":{"page":"Playwright の Page"},"戻り値":"{visible,response,botText,hasCanvas}","副作用":"画面に指示文と画像の発言が増える"}
 */
async function observeImageGenerate(page) {
  const visible = await page.$eval(IMAGE_GEN_SELECTOR, (el) => !el.hidden).catch(() => false);
  if (!visible) return { visible: false, response: null, botText: null, hasCanvas: false };
  await waitIdle(page);
  const responded = page.waitForResponse(isPackagePost, { timeout: ROUND_TRIP_TIMEOUT_MS }).catch(() => null);
  await page.fill(INPUT_SELECTOR, GEN_MESSAGE);
  await page.click(IMAGE_GEN_SELECTOR);
  const res = await responded;
  const botText = res ? await readLastBot(page) : null;
  const hasCanvas = await page.$$eval(BOT_SELECTOR, (els) => els.length > 0 && !!els[els.length - 1].querySelector('canvas'));
  return { visible: true, response: res ? { status: res.status() } : null, botText, hasCanvas };
}

/**
 * {"責務":"Markdown の描画関数に見本の文を渡し、変換結果の HTML を観測する","処理":["window.OllMarkdown.render があるかを見る","強調・コード・script タグを含む文を描画する"],
 *  "引数":{"page":"Playwright の Page"},"戻り値":"{available,html}","副作用":"なし（描画の結果を読むだけ）"}
 */
async function observeMarkdown(page) {
  return page.evaluate((sample) => {
    const md = window.OllMarkdown;
    if (!md || typeof md.render !== 'function') return { available: false, html: null };
    return { available: true, html: String(md.render(sample)) };
  }, MARKDOWN_SAMPLE);
}

/**
 * {"責務":"「履歴を消す」を押し、画面と再読込の後で発言が無くなるかを観測する","処理":["ボタンの有無と、消す前の発言の数を読む","押して、画面の発言の数を読む","同じ文脈の別のページを開き、発言の数を読む"],
 *  "引数":{"context":"BrowserContext","page":"送信に使った Page","url":"評価する URL"},"戻り値":"{tried,buttonExists,before,after,afterReload}","副作用":"保存された履歴を消す（評価用の文脈の中だけ）"}
 */
async function observeClear(context, page, url) {
  const buttonExists = (await page.$(CLEAR_SELECTOR)) !== null;
  const before = await page.$$eval(MSG_SELECTOR, (els) => els.length);
  if (!buttonExists) return { tried: true, buttonExists, before, after: before, afterReload: before };
  await waitIdle(page);
  page.once('dialog', (d) => d.accept()); // 「履歴を消す」の確認（U1406）は了承する
  await page.click(CLEAR_SELECTOR, { timeout: STOP_WAIT_MS }).catch(() => null);
  const after = await page.$$eval(MSG_SELECTOR, (els) => els.length);
  const again = await context.newPage();
  try {
    await again.goto(url, { waitUntil: 'load' });
    const afterReload = await again.$$eval(MSG_SELECTOR, (els) => els.length);
    return { tried: true, buttonExists, before, after, afterReload };
  } finally {
    await again.close();
  }
}

/**
 * {"責務":"/package が 401 を返す偽の配信で、トークンの入力欄が出るかを観測する","処理":["新しいページで、発言の送信だけ /package を 401 にする","入力欄の表示を見てから、発言を送る","401 の後の表示を見る"],
 *  "引数":{"context":"BrowserContext","url":"評価する URL"},"戻り値":"{tried,boxExists,visibleBefore,visibleAfter}","副作用":"新しいページを一つ開いて閉じる"}
 */
async function observeToken(context, url) {
  const again = await context.newPage();
  try {
    // 起動時の capabilities は通し、発言の送信だけを 401 にする（起動時の 401 で欄が出るのを避けるため）
    await again.route(`**${API_PATH}`, (route) => {
      let kind = null;
      try { kind = JSON.parse(route.request().postData() || '{}').kind; } catch (e) { kind = null; }
      if (kind === 'capabilities') {
        return route.fulfill({ status: 200, contentType: 'application/json', body: '{}' });
      }
      return route.fulfill({ status: 401, contentType: 'application/json', body: JSON.stringify({ error: 'unauthorized' }) });
    });
    await again.goto(url, { waitUntil: 'load' });
    const boxExists = (await again.$(TOKEN_BOX_SELECTOR)) !== null;
    const visible = () => again.$eval(TOKEN_BOX_SELECTOR, (el) => !el.hidden).catch(() => false);
    const visibleBefore = await visible();
    await again.fill(INPUT_SELECTOR, TEST_MESSAGE);
    await again.click(SEND_SELECTOR);
    await again.waitForSelector(`${TOKEN_BOX_SELECTOR}:not([hidden])`, { timeout: BOT_WAIT_MS }).catch(() => null);
    return { tried: true, boxExists, visibleBefore, visibleAfter: await visible() };
  } finally {
    await again.close();
  }
}

/**
 * {"責務":"capabilities の models の件数を偽装して、モデルの選択欄の出方と送る model を観測する","処理":["models が 1 件の配信で欄が出るかを見る","models が 2 件の配信で欄が出るかを見る","2 件目を選んで送り、要求の model を読む"],
 *  "引数":{"context":"BrowserContext","url":"評価する URL"},"戻り値":"{tried,selectExists,shownWithOne,shownWithTwo,sentModel,chosen}","副作用":"新しいページを二つ開いて閉じる"}
 */
async function observeModelSwitch(context, url) {
  const open = async (models, sent) => {
    const p = await context.newPage();
    await p.route(`**${API_PATH}`, (route) => {
      let body = {};
      try { body = JSON.parse(route.request().postData() || '{}'); } catch (e) { body = {}; }
      if (body.kind === 'capabilities') {
        return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ models: models.map((id) => ({ id })) }) });
      }
      if (sent) sent.model = body.model === undefined ? null : body.model;
      return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ text: '返答です' }) });
    });
    await p.goto(url, { waitUntil: 'load' });
    // capabilities の取得と表示の反映を少し待つ
    await p.waitForTimeout(MODEL_SETTLE_MS);
    return p;
  };
  const shown = (p) => p.$eval(MODEL_SWITCH_SELECTOR, (el) => !el.hidden).catch(() => false);
  const one = await open(['m-a']);
  let selectExists = false;
  let shownWithOne = false;
  try {
    selectExists = (await one.$(MODEL_SELECT_SELECTOR)) !== null;
    shownWithOne = await shown(one);
  } finally { await one.close(); }
  const sent = { model: null };
  const two = await open(['m-a', 'm-b'], sent);
  try {
    const shownWithTwo = await shown(two);
    let chosen = null;
    if (shownWithTwo) {
      await two.selectOption(MODEL_SELECT_SELECTOR, 'm-b');
      chosen = 'm-b';
      const responded = two.waitForResponse(isPackagePost, { timeout: ROUND_TRIP_TIMEOUT_MS }).catch(() => null);
      await two.fill(INPUT_SELECTOR, TEST_MESSAGE);
      await two.click(SEND_SELECTOR);
      await responded;
    }
    return { tried: true, selectExists, shownWithOne, shownWithTwo, sentModel: sent.model, chosen };
  } finally { await two.close(); }
}

/**
 * {"責務":"画面を開いて十三の規則を評価し、合否を返す","処理":["画面を開く","入力欄と送信ボタンを見る","送信の往復を試す","履歴の再表示・再生成・停止・画像の送信と生成を観測する","Markdown・401・モデルの切り替えを観測する","axe で色を検査する","横スクロールを測る","履歴を消す操作を最後に試す","規則をまとめる"],
 *  "引数":{"url":"評価する URL"},"戻り値":"{pass,rules}",
 *  "副作用":"ブラウザを起動して画面に発言を一つ足す（保存はしない）",
 *  "エラー":"ブラウザの起動や画面の読込に失敗した時は例外のまま投げる"}
 */
async function evaluate(url) {
  const axeSource = fs.readFileSync(AXE_PATH, 'utf8');
  const browser = await chromium.launch();
  try {
    const context = await browser.newContext({
      viewport: { width: VIEWPORT.width, height: VIEWPORT.height },
      deviceScaleFactor: 1,
    });
    const page = await context.newPage();
    await page.goto(url, { waitUntil: 'load' });

    const dom = await page.evaluate(
      ([inSel, sendSel]) => ({
        inputFound: !!document.querySelector(inSel),
        sendFound: !!document.querySelector(sendSel),
      }),
      [INPUT_SELECTOR, SEND_SELECTOR],
    );
    const rules = [ruleControlsExist(dom)];

    const tried = dom.inputFound && dom.sendFound;
    const obs = tried
      ? await observeRoundTrip(page)
      : { tried: false, response: null, botText: null };
    rules.push(ruleRoundTrip(obs));

    // 履歴・再生成・停止・画像は、送信の後の画面で観測する（送信の結果に続けて試すため）
    const history = tried
      ? await observeHistory(context, page, url)
      : { tried: false, storageOk: null, reappeared: false };
    rules.push(ruleHistory(history));

    const regen = tried ? await observeRegenerate(page) : { buttonExists: false, hadReply: false, response: null, botAfter: null };
    rules.push(ruleRegenerate(regen));

    const stop = tried
      ? await observeStop(page)
      : { tried: false, buttonExists: false, busyObserved: false, stoppedText: false, undecided: false };
    rules.push(ruleStop(stop));

    const image = tried ? await observeImage(page) : { visible: false, response: null, botText: null };
    rules.push(ruleImageSend(image));

    const gen = tried ? await observeImageGenerate(page) : { visible: false, response: null, botText: null, hasCanvas: false };
    rules.push(ruleImageGenerate(gen));

    rules.push(ruleMarkdown(await observeMarkdown(page)));

    rules.push(ruleTokenPrompt(tried
      ? await observeToken(context, url)
      : { tried: false, boxExists: false, visibleBefore: false, visibleAfter: false }));

    rules.push(ruleModelSwitch(tried
      ? await observeModelSwitch(context, url)
      : { tried: false, selectExists: false, shownWithOne: false, shownWithTwo: false, sentModel: null, chosen: null }));

    // 色と幅は送信後の画面で測る（発言が増えた後の状態も対象にするため）
    await page.evaluate(axeSource);
    const axe = await page.evaluate(() =>
      axe.run(document, { runOnly: { type: 'rule', values: ['color-contrast'] } }),
    );
    rules.push(ruleContrast({
      violations: countNodes(axe.violations),
      incomplete: countNodes(axe.incomplete),
      passes: countNodes(axe.passes),
    }));

    const metrics = await page.evaluate(() => ({
      scrollWidth: document.documentElement.scrollWidth,
      clientWidth: document.documentElement.clientWidth,
    }));
    rules.push(ruleNoHorizontalScroll({ ...metrics, width: VIEWPORT.width }));

    // 履歴を消す操作は画面を空にするため、色と幅を測った後の最後に試す
    rules.push(ruleClearHistory(tried
      ? await observeClear(context, page, url)
      : { tried: false, buttonExists: false, before: 0, after: 0, afterReload: 0 }));

    await context.close();
    rules.push(ruleLearnTrial(readLearnFiles()));
    return summarize(rules);
  } finally {
    await browser.close();
  }
}

/**
 * {"責務":"入口。評価の JSON を標準出力に出し、合否に応じた終了コードを返す","処理":["URL を決める","評価する","JSON を出す"],
 *  "引数":{"argv":"コマンドライン引数"},"戻り値":"終了コード（pass は 0、それ以外は 1）"}
 */
async function main(argv) {
  const result = await evaluate(resolveUrl(argv[2]));
  process.stdout.write(JSON.stringify(result, null, 2) + '\n');
  return result.pass ? 0 : 1;
}

if (require.main === module) {
  main(process.argv).then(
    (code) => process.exit(code),
    (e) => {
      process.stderr.write(`evaluate: ${e.message}\n`);
      process.exit(2);
    },
  );
}

module.exports = {
  evaluate,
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
  ruleLearnTrial,
  summarize,
};
