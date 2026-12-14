// 学習画面の操作（U1201・U1202）の試験。gui/learn/operations.js の純粋な部品を確かめる（通信と画面は使わない）。
// 確かめること: (a) 比較の要求は二つの成果物の場所を両方含む、(b) 損失の推移の点は EVENT 行の損失の数だけできる、
// (c) 追加学習の要求は成果物の場所を含み、学習の設定を変えない、(d) 経過時間の表示は秒を分と秒に直す。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const ops = require('../../gui/learn/operations.js');

test('(a) 比較の要求は二つの成果物の場所を両方含む', () => {
  const chk = ops.validateCompare({ a: ' ./models/a ', b: './models/b', dataset: './data/valid.txt', device: 'cpu' });
  assert.strictEqual(chk.ok, true);
  assert.strictEqual(chk.reqs.length, 2);
  assert.strictEqual(chk.reqs[0].model_dir, './models/a');
  assert.strictEqual(chk.reqs[1].model_dir, './models/b');
  // 両方とも同じ評価集合と device で、既存の評価の op を使う
  assert.deepStrictEqual(chk.reqs.map((r) => r.dataset), ['./data/valid.txt', './data/valid.txt']);
  assert.strictEqual(ops.COMPARE_OP, 'evaluate');
  // 同じ成果物や空の場所は送らない
  assert.strictEqual(ops.validateCompare({ a: './m', b: './m', dataset: 'd', device: 'auto' }).ok, false);
  assert.strictEqual(ops.validateCompare({ a: './m', b: '', dataset: 'd', device: 'auto' }).ok, false);
  assert.strictEqual(ops.validateCompare({ a: './m', b: './n', dataset: 'd', device: 'gpu' }).ok, false);
});

test('(b) 損失の推移の点は EVENT 行の損失の数だけできる', () => {
  const events = [
    { name: 'model', data: { arch: 'transformer' } },
    { name: 'progress', data: { step: 1, steps: 10, loss: 3.5 } },
    { name: 'progress', data: { step: 2, steps: 10, loss: 3.1 } },
    { name: 'warning', data: { message: 'x' } },
    { name: 'progress', data: { step: 3, steps: 10, loss: 'nan' } },
    { name: 'progress', data: { step: 4, steps: 10, loss: 2.7 } },
  ];
  const points = ops.lossPoints(events);
  const withLoss = events.filter((e) => e.data && typeof e.data.loss === 'number').length;
  assert.strictEqual(points.length, withLoss);
  assert.deepStrictEqual(points.map((p) => p.loss), [3.5, 3.1, 2.7]);
  assert.strictEqual(ops.lossPoints([]).length, 0);
  // 折れ線は点の数と同じだけの座標を持つ（一点でも描ける）
  const line = ops.lossPolyline(points, 300, 120, 8);
  assert.strictEqual(line.split(' ').length, points.length);
  assert.strictEqual(ops.lossPolyline([], 300, 120, 8), '');
});

test('(c) 追加学習の要求は成果物の場所を含み、学習の設定を変えない', () => {
  const trainReq = { dataset: './data/train.txt', out_dir: './models/next', arch: 'transformer', steps: 200, batch_size: 16, lr: 0.003, seed: 0, valid_fraction: 0.1, d_model: 64, n_layer: 2, n_head: 4, context: 64, device: 'cpu', precision: 'fp32' };
  const built = ops.buildContinueRequest(trainReq, './models/base');
  assert.strictEqual(built.ok, true);
  assert.strictEqual(built.op, 'train');
  assert.strictEqual(built.req.init_model_dir, './models/base');
  // 学習の設定（追加の一項目を除く）は元の要求と同じ値のまま
  const { init_model_dir, ...rest } = built.req;
  assert.deepStrictEqual(rest, trainReq);
  // 元の成果物と同じ出力先、または空の元は送らない
  assert.strictEqual(ops.buildContinueRequest({ ...trainReq, out_dir: './models/base' }, './models/base').ok, false);
  assert.strictEqual(ops.buildContinueRequest(trainReq, '').ok, false);
});

test('(d) 経過時間の表示は秒を分と秒に直す', () => {
  assert.strictEqual(ops.formatElapsed(0), '0秒');
  assert.strictEqual(ops.formatElapsed(45), '45秒');
  assert.strictEqual(ops.formatElapsed(125), '2分5秒');
  assert.strictEqual(ops.formatElapsed(3600), '60分0秒');
  assert.strictEqual(ops.formatElapsed(59.9), '59秒');
  assert.strictEqual(ops.formatElapsed(-1), '不明');
  assert.strictEqual(ops.formatElapsed(NaN), '不明');
});

test('(e) 設定の保存の要求は置き場・名前・設定を含み、名前が空なら拒否する（U1401）', () => {
  const profile = { device: 'cpu', precision: 'fp32', auto_minutes: '10', lr_mode: 'manual', review_preset: '' };
  const chk = ops.buildProfileSaveRequest(' ./models ', '  夜間用 ', profile);
  assert.strictEqual(chk.ok, true);
  assert.strictEqual(chk.op, 'profile_save');
  assert.deepStrictEqual(chk.req, { root: './models', name: '夜間用', profile });
  // 名前が空・空白だけなら要求を作らない
  assert.strictEqual(ops.buildProfileSaveRequest('./models', '   ', profile).ok, false);
  assert.ok(ops.buildProfileSaveRequest('./models', '', profile).errors.name);
  // 設定が空の辞書なら拒否する。置き場が空でも拒否する
  assert.ok(ops.buildProfileSaveRequest('./models', 'x', {}).errors.profile);
  assert.ok(ops.buildProfileSaveRequest('', 'x', profile).errors.root);
});

test('(f) 設定の読込の要求は置き場と名前を含み、空なら拒否する。秘密のキーは保存も戻しもしない（U1401）', () => {
  const load = ops.buildProfileLoadRequest('./models', ' 夜間用 ');
  assert.strictEqual(load.ok, true);
  assert.strictEqual(load.op, 'profile_load');
  assert.deepStrictEqual(load.req, { root: './models', name: '夜間用' });
  assert.strictEqual(ops.buildProfileLoadRequest('./models', '').ok, false);

  // 秘密のキー（token・api_key・password・secret を含む鍵）は保存の要求から外れる
  const dirty = { device: 'cpu', HF_TOKEN: 'abc', api_key: 'k', Password: 'p', nested: { my_secret: 's', lr_mode: 'auto' } };
  const saved = ops.buildProfileSaveRequest('./models', 'n', dirty);
  assert.strictEqual(saved.ok, true);
  assert.deepStrictEqual(saved.req.profile, { device: 'cpu', nested: { lr_mode: 'auto' } });
  assert.strictEqual(JSON.stringify(saved.req).includes('abc'), false);
  // 元の辞書は変えない
  assert.strictEqual(dirty.HF_TOKEN, 'abc');

  // 読込の応答から画面へ戻す値は、秘密を除いた辞書だけ（result の包みでも同じ）
  const res = { name: 'n', profile: { device: 'cuda', token: 'x', api_key: 'y' } };
  assert.deepStrictEqual(ops.profileToValues(res), { device: 'cuda' });
  assert.deepStrictEqual(ops.profileToValues({ result: res }), { device: 'cuda' });
  assert.deepStrictEqual(ops.profileToValues(null), {});
  assert.strictEqual(ops.isSecretKey('auth_TOKEN_x'), true);
  assert.strictEqual(ops.isSecretKey('device'), false);
});

test('(g) 持ち運びの書き出しと取り込みの要求は前後の空白を除き、空なら拒否する（O6）', () => {
  // 書き出し: 置き場・名前・書き出し先の前後の空白を除いた要求を作る
  const exp = ops.buildBundleExportRequest(' ./models ', ' model-a ', ' /media/usb/model-a ');
  assert.strictEqual(exp.ok, true);
  assert.deepStrictEqual(exp.req, { root: './models', name: 'model-a', dest: '/media/usb/model-a' });
  assert.strictEqual(ops.BUNDLE_EXPORT_OP, 'bundle_export');
  // 空の入力（空白だけを含む）は拒否し、要求を作らない
  assert.strictEqual(ops.buildBundleExportRequest('./models', '  ', '/media/x').ok, false);
  assert.strictEqual(ops.buildBundleExportRequest('./models', 'a', '').ok, false);
  assert.strictEqual(ops.buildBundleExportRequest('', 'a', '/media/x').ok, false);
  assert.strictEqual(ops.buildBundleExportRequest('./models', 'a', '/media/x').error === undefined, true);

  // 取り込み: 置き場・持ち運びのフォルダ・取り込み後の名前の前後の空白を除いた要求を作る
  const imp = ops.buildBundleImportRequest(' ./models ', ' model-b ', ' /media/usb/model-a ');
  assert.strictEqual(imp.ok, true);
  assert.deepStrictEqual(imp.req, { root: './models', name: 'model-b', bundle: '/media/usb/model-a' });
  assert.strictEqual(ops.BUNDLE_IMPORT_OP, 'bundle_import');
  assert.strictEqual(ops.buildBundleImportRequest('./models', '', '/media/x').ok, false);
  assert.strictEqual(ops.buildBundleImportRequest('./models', 'b', '   ').ok, false);
  assert.strictEqual(ops.buildBundleImportRequest(null, 'b', '/media/x').ok, false);

  // 要求に秘密（token など）は入らない
  assert.strictEqual(JSON.stringify(imp.req).toLowerCase().includes('token'), false);
});

test('(h) 監査記録の閲覧の要求は空の欄を None にし、件数を 1〜500 に収める（U1404）', () => {
  // 前後の空白を除き、期間・利用者・操作名を文字列のまま送る
  const full = ops.buildAuditRequest({ since: ' 2026-01-01T00:00:00Z ', until: '2026-01-31T00:00:00Z', user: ' alice ', op: ' /ops/train ', limit: '20' });
  assert.strictEqual(full.op, 'audit_view');
  assert.deepStrictEqual(full.req, { since: '2026-01-01T00:00:00Z', until: '2026-01-31T00:00:00Z', user: 'alice', op: '/ops/train', limit: 20 });
  // 空・空白だけの欄は None として送る
  const empty = ops.buildAuditRequest({ since: '', until: '   ', user: '', op: ' ', limit: '' });
  assert.deepStrictEqual(empty.req, { since: null, until: null, user: null, op: null, limit: 100 });
  // 件数は 1 から 500 に収まり、数でなければ既定の 100
  assert.strictEqual(ops.buildAuditRequest({ limit: '0' }).req.limit, 1);
  assert.strictEqual(ops.buildAuditRequest({ limit: '-5' }).req.limit, 1);
  assert.strictEqual(ops.buildAuditRequest({ limit: '100000' }).req.limit, 500);
  assert.strictEqual(ops.buildAuditRequest({ limit: 'abc' }).req.limit, 100);
  assert.strictEqual(ops.buildAuditRequest({ limit: 12.7 }).req.limit, 12);
  assert.strictEqual(ops.AUDIT_VIEW_OP, 'audit_view');
});

test('(e) 学習規則の説明は、選んだ規則の description を返し、無ければ空の文字列', () => {
  // 規則の一覧（preset_list の rules）から、選んだ名前の説明を取り出す（U1405）
  const rules = [
    { id: 'rule-quick', description: '試す: 短い学習で動作を確かめる。' },
    { id: 'rule-standard', description: '標準: 既定の学習規則。' },
    { id: 'rule-careful', description: '' },
    { id: 'rule-none' },
  ];
  assert.strictEqual(ops.ruleDescription(rules, 'rule-quick'), '試す: 短い学習で動作を確かめる。');
  assert.strictEqual(ops.ruleDescription(rules, 'rule-standard'), '標準: 既定の学習規則。');
  // 説明が空・項目が無い・名前が一覧に無い時は空の文字列
  assert.strictEqual(ops.ruleDescription(rules, 'rule-careful'), '');
  assert.strictEqual(ops.ruleDescription(rules, 'rule-none'), '');
  assert.strictEqual(ops.ruleDescription(rules, 'manual'), '');
  // 一覧が無い・配列でない時も空の文字列
  assert.strictEqual(ops.ruleDescription(undefined, 'rule-quick'), '');
  assert.strictEqual(ops.ruleDescription(null, 'rule-quick'), '');
});

test('(f) 学習規則の鍵は、正しい id のときだけ rule として入る（空・一覧に無い時は入れない）', () => {
  // 規則の一覧（preset_list の rules）に無い id や空の欄の値は、要求に鍵を入れない（U1410）
  const rules = [
    { id: 'rule-quick' },
    { id: 'rule-standard' },
    { id: 'rule-careful' },
  ];
  // 正しい id は、presets.py の preset_apply が読む鍵 rule で入る
  assert.deepStrictEqual(ops.ruleRequestKey(rules, 'rule-careful'), { rule: 'rule-careful' });
  assert.deepStrictEqual(ops.ruleRequestKey(rules, ' rule-quick '), { rule: 'rule-quick' });
  // 空・空白だけ・未設定の欄は鍵を入れない
  assert.deepStrictEqual(ops.ruleRequestKey(rules, ''), {});
  assert.deepStrictEqual(ops.ruleRequestKey(rules, '   '), {});
  assert.deepStrictEqual(ops.ruleRequestKey(rules, undefined), {});
  // 一覧に無い id は送らない（未知の規則を要求に入れない）
  assert.deepStrictEqual(ops.ruleRequestKey(rules, 'rule-none'), {});
  assert.deepStrictEqual(ops.ruleRequestKey(rules, 'manual'), {});
  // 一覧が無い・配列でない時も鍵を入れない
  assert.deepStrictEqual(ops.ruleRequestKey([], 'rule-standard'), {});
  assert.deepStrictEqual(ops.ruleRequestKey(undefined, 'rule-standard'), {});
});

test('(i) 評価の結果の要約は、記録が無ければ「評価なし」、あれば件数・最新の合否・困惑度を一行にする（U1408）', () => {
  // 記録が無い・配列でない・空の時は「評価なし」
  assert.strictEqual(ops.evalSummary([]), '評価なし');
  assert.strictEqual(ops.evalSummary(undefined), '評価なし');
  assert.strictEqual(ops.evalSummary(null), '評価なし');
  // 件数と最新（末尾）の合否・困惑度（小数二桁に丸める）
  const recs = [
    { pass: false, perplexity: 20.1 },
    { pass: true, perplexity: 12.345 }
  ];
  assert.strictEqual(ops.evalSummary(recs), '評価 2 件・最新 合格・困惑度 12.35');
  // 最新が不合格で、困惑度が数でなければ「-」
  assert.strictEqual(ops.evalSummary([{ pass: true, perplexity: 3 }, { pass: false, perplexity: null }]), '評価 2 件・最新 不合格・困惑度 -');
});

test('(j) 成果物のフォルダのパスは置き場の区切りに合わせ、読む要求は読むだけの op（U1408）', () => {
  assert.strictEqual(ops.artifactPath('./models', 'm1'), './models/m1');
  assert.strictEqual(ops.artifactPath('/data/models/', 'm1'), '/data/models/m1');
  assert.strictEqual(ops.artifactPath('C:\\models', 'm1'), 'C:\\models\\m1');
  assert.strictEqual(ops.EVAL_HISTORY_OP, 'benchmark_history_read');
  const req = ops.buildEvalHistoryRequest('./models/m1');
  assert.strictEqual(req.ok, true);
  assert.strictEqual(req.op, 'benchmark_history_read');
  assert.deepStrictEqual(req.req, { model_dir: './models/m1', limit: 100 });
  // 空の成果物は要求を作らない
  assert.strictEqual(ops.buildEvalHistoryRequest('  ').ok, false);
  assert.ok(ops.buildEvalHistoryRequest('').error.length > 0);
});

test('(k) 比べる二つは、ちょうど二つで違う成果物の時だけ通り、選んだ順を保つ（U1408）', () => {
  const ok = ops.pickPair(['./m/b', './m/a']);
  assert.strictEqual(ok.ok, true);
  assert.strictEqual(ok.a, './m/b');
  assert.strictEqual(ok.b, './m/a');
  // 一つ・三つ以上・空は拒否する
  assert.strictEqual(ops.pickPair(['./m/a']).ok, false);
  assert.strictEqual(ops.pickPair(['./m/a', './m/b', './m/c']).ok, false);
  assert.strictEqual(ops.pickPair([]).ok, false);
  assert.strictEqual(ops.pickPair(undefined).ok, false);
  // 同じ成果物を二回選んだ時は拒否する
  assert.strictEqual(ops.pickPair(['./m/a', './m/a']).ok, false);
  assert.ok(ops.pickPair(['./m/a']).error.length > 0);
});

test('(l) 設定の書き出しと取り込みの要求は前後の空白を除き、空なら拒否する。秘密は含めない（U1407）', () => {
  const exp = ops.buildProfileExportRequest(' ./models ', ' 夜間用 ', ' /media/usb/settings ');
  assert.strictEqual(exp.ok, true);
  assert.strictEqual(exp.op, 'profile_export');
  assert.deepStrictEqual(exp.req, { root: './models', name: '夜間用', dest: '/media/usb/settings' });
  assert.strictEqual(ops.buildProfileExportRequest('', 'x', 'd').ok, false);
  assert.ok(ops.buildProfileExportRequest('./models', '  ', 'd').error);
  assert.ok(ops.buildProfileExportRequest('./models', 'x', '').error);

  const imp = ops.buildProfileImportRequest('./models', ' model-b ', ' /media/usb/settings/profile.json ');
  assert.strictEqual(imp.ok, true);
  assert.strictEqual(imp.op, 'profile_import');
  assert.deepStrictEqual(imp.req, { root: './models', name: 'model-b', source: '/media/usb/settings/profile.json' });
  assert.strictEqual(ops.buildProfileImportRequest('./models', 'x', '   ').ok, false);
  assert.ok(ops.buildProfileImportRequest('./models', '', 'p').error);
  assert.ok(ops.buildProfileImportRequest(null, 'x', 'p').error);
  assert.strictEqual(ops.PROFILE_EXPORT_OP, 'profile_export');
  assert.strictEqual(ops.PROFILE_IMPORT_OP, 'profile_import');
});

test('(g) 文字の大きさの倍率は三段階の名前から決まり、既定は標準（倍率 1）（U1409）', () => {
  assert.strictEqual(ops.TEXT_SIZE_KEY, 'oll.textsize.v1');
  assert.deepStrictEqual(ops.decideTextSize('standard'), { key: 'standard', scale: 1 });
  assert.deepStrictEqual(ops.decideTextSize('large'), { key: 'large', scale: 1.25 });
  assert.deepStrictEqual(ops.decideTextSize('xlarge'), { key: 'xlarge', scale: 1.5 });
});

test('(h) 不正な保存値（null・数・未知の名前・継承された名前）は既定（標準）に戻す（U1409）', () => {
  for (const raw of [null, undefined, 1.25, '', 'huge', 'toString', '__proto__', { key: 'large' }]) {
    assert.deepStrictEqual(ops.decideTextSize(raw), { key: 'standard', scale: 1 }, String(raw));
  }
  // 保護は既定でオフ。"on" と保存された時だけオン
  assert.strictEqual(ops.protectFromStored(null), false);
  assert.strictEqual(ops.protectFromStored('off'), false);
  assert.strictEqual(ops.protectFromStored('ON'), false);
  assert.strictEqual(ops.protectFromStored('on'), true);
});

test('(i) 保護がオンの時だけ、学習の開始の確認文を返す（U1409）', () => {
  assert.strictEqual(ops.startConfirmText(false, '学習'), null);
  assert.strictEqual(ops.startConfirmText(undefined, '学習'), null);
  const text = ops.startConfirmText(true, '学習');
  assert.strictEqual(typeof text, 'string');
  assert.ok(text.indexOf('学習を開始します') >= 0);
  // 名前が空なら「学習」を使う
  assert.ok(ops.startConfirmText(true, '  ').indexOf('学習を開始します') >= 0);
});

test('(j) 暗い表示の保存値: "on" は on、"off"・不正値・null は off（既定は明るい表示。U1501）', () => {
  assert.strictEqual(ops.DARK_KEY, 'oll.darkmode.v1');
  assert.strictEqual(ops.decideDarkMode('on'), 'on');
  assert.strictEqual(ops.decideDarkMode('off'), 'off');
  for (const raw of [null, undefined, '', 'ON', 'true', 1, 'toString', '__proto__', { v: 'on' }]) {
    assert.strictEqual(ops.decideDarkMode(raw), 'off', String(raw));
  }
});

test('(k) 完了の印: 題名の先頭に印を付け、外すと元の題名に戻る。二重には付かない（U1503）', () => {
  assert.strictEqual(ops.DONE_MARK, '✓ ');
  assert.strictEqual(ops.markDoneTitle('OLL 学習'), '✓ OLL 学習');
  assert.strictEqual(ops.markDoneTitle('✓ OLL 学習'), '✓ OLL 学習');
  assert.strictEqual(ops.unmarkDoneTitle('✓ OLL 学習'), 'OLL 学習');
  assert.strictEqual(ops.unmarkDoneTitle('OLL 学習'), 'OLL 学習');
  // 付けてから外すと元に戻る
  assert.strictEqual(ops.unmarkDoneTitle(ops.markDoneTitle('学習画面')), '学習画面');
  // 印が途中にある題名は外さない
  assert.strictEqual(ops.unmarkDoneTitle('学習 ✓ 完了'), '学習 ✓ 完了');
});

test('(l) 縦書きの保存値: "on" だけ on、"off"・不正値・null は off（既定は横書き。U1703）', () => {
  assert.strictEqual(ops.VERTICAL_KEY, 'oll.vertical.v1');
  assert.strictEqual(ops.decideVerticalMode('on'), 'on');
  assert.strictEqual(ops.decideVerticalMode('off'), 'off');
  for (const raw of [null, undefined, '', 'ON', 'true', 1, 'toString', '__proto__', { v: 'on' }]) {
    assert.strictEqual(ops.decideVerticalMode(raw), 'off', String(raw));
  }
});
