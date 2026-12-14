// 学習画面の操作の純粋な部品（U1201・U1202）。比較の要求、損失の推移の点と折れ線、経過時間の表示、追加学習の要求を作る。
// 画面（app.js）と試験（tools/gui/test_operations_ui.js）の両方から使う。通信や画面の要素には触れない。
// 追加学習は既存の train op の init_model_dir を使う（finetune という op は無い）。学習の仕組みは変えない。
(function (root) {
  "use strict";

  var COMPARE_OP = "evaluate"; // 比較は既存の評価の op を二回呼ぶ（render_eval_table と同じ列の結果を使う）
  var CONTINUE_OP = "train"; // 追加学習は既存の学習の op を呼ぶ（init_model_dir で元の成果物の重みから始める）
  var DEVICES = ["auto", "cpu", "cuda"];

  // {"責務":"文字列が空でないか調べ、前後の空白を除いて返す","引数":{"s":"入力の値"},"戻り値":"空でない文字列。空や文字列でない時は null"}
  function nonEmpty(s) {
    return typeof s === "string" && s.trim() !== "" ? s.trim() : null;
  }

  // {"責務":"二つの成果物を同じ評価集合で比べる要求を作る（検査を通ったものだけ）","処理":["a と b の保存先は空でない文字列、かつ互いに違うこと","dataset は空でない文字列、device は auto・cpu・cuda のどれか","検査が通れば、a と b の評価の要求を a・b の順に作る（同じ dataset と device）"],"引数":{"v":"{a, b, dataset, device}"},"戻り値":"{ok, reqs, labels, errors}。reqs は evaluate の要求の配列（二つ）。errors は項目名から理由への辞書"}
  function validateCompare(v) {
    var errors = {};
    var a = nonEmpty(v.a);
    var b = nonEmpty(v.b);
    var dataset = nonEmpty(v.dataset);
    if (!a) { errors.a = "比べる成果物 A の保存先を入力してください"; }
    if (!b) { errors.b = "比べる成果物 B の保存先を入力してください"; }
    if (a && b && a === b) { errors.b = "A と B には違う成果物を指定してください"; }
    if (!dataset) { errors.dataset = "評価に使うデータの場所を入力してください"; }
    if (DEVICES.indexOf(v.device) < 0) { errors.device = "device は auto、cpu、cuda のどれかにしてください"; }
    if (Object.keys(errors).length) { return { ok: false, reqs: [], labels: [], errors: errors }; }
    return {
      ok: true,
      reqs: [
        { model_dir: a, dataset: dataset, device: v.device },
        { model_dir: b, dataset: dataset, device: v.device }
      ],
      labels: [a, b],
      errors: {}
    };
  }

  // {"責務":"二つの評価の結果から、表示用の一行の判定を作る（損失が小さい方がよい）","引数":{"la":"A の名前","ra":"A の評価の結果","lb":"B の名前","rb":"B の評価の結果"},"戻り値":"判定の文字列。損失が数でなければ「比べられません」"}
  function compareSummary(la, ra, lb, rb) {
    var x = ra && typeof ra.loss === "number" ? ra.loss : null;
    var y = rb && typeof rb.loss === "number" ? rb.loss : null;
    if (x === null || y === null) { return "損失が無いため比べられません"; }
    if (x === y) { return "損失は同じです"; }
    return "損失が小さいのは " + (x < y ? la : lb) + " です";
  }

  // {"責務":"EVENT 行の列から、損失の推移の点を取り出す（損失が数の行だけ。行の数と点の数は一致する）","処理":["各行の data.loss が有限の数の行だけ残す","step は data.step が数ならそれを、無ければ残った行の順番（1 から）を使う"],"引数":{"events":"{name, data} の配列"},"戻り値":"[{step, loss}] の配列"}
  function lossPoints(events) {
    var out = [];
    (Array.isArray(events) ? events : []).forEach(function (ev) {
      var d = ev && ev.data;
      if (!d || typeof d.loss !== "number" || !isFinite(d.loss)) { return; }
      var step = typeof d.step === "number" && isFinite(d.step) ? d.step : out.length + 1;
      out.push({ step: step, loss: d.loss });
    });
    return out;
  }

  // {"責務":"損失の点を SVG の polyline の points の文字列にする（横は点の順番、縦は損失の最小と最大の範囲）","処理":["点が無ければ空文字","最大と最小が同じ時は中央に描く","余白 pad を四辺に取る"],"引数":{"points":"[{step, loss}]","width":"描く幅","height":"描く高さ","pad":"余白"},"戻り値":"\"x,y x,y ...\" の文字列"}
  function lossPolyline(points, width, height, pad) {
    if (!Array.isArray(points) || points.length === 0) { return ""; }
    var lows = points.map(function (p) { return p.loss; });
    var lo = Math.min.apply(null, lows);
    var hi = Math.max.apply(null, lows);
    var innerW = width - 2 * pad;
    var innerH = height - 2 * pad;
    return points.map(function (p, i) {
      var x = points.length === 1 ? pad + innerW / 2 : pad + (innerW * i) / (points.length - 1);
      var y = hi === lo ? pad + innerH / 2 : pad + innerH * (1 - (p.loss - lo) / (hi - lo));
      return round1(x) + "," + round1(y);
    }).join(" ");
  }

  // {"責務":"小数を一桁に丸める（描画の座標の表示を短くする）","引数":{"x":"数"},"戻り値":"丸めた数"}
  function round1(x) { return Math.round(x * 10) / 10; }

  // {"責務":"学習規則の一覧から、選んだ規則の説明（description）を取り出す（U1405）","処理":["一覧の中から name と同じ id の規則を探す","見つかり description が空でない文字列なら、それを返す","無い・説明が無い時は空の文字列を返す"],"引数":{"rules":"preset_list の rules（id と description の項目の配列）","name":"選んだ規則の名前"},"戻り値":"説明の文字列。無ければ空の文字列","副作用":"なし"}
  function ruleDescription(rules, name) {
    var list = Array.isArray(rules) ? rules : [];
    for (var i = 0; i < list.length; i++) {
      var r = list[i];
      if (r && r.id === name) {
        return typeof r.description === "string" ? r.description : "";
      }
    }
    return "";
  }

  // {"責務":"経過時間の秒を、分と秒の表示にする（秒を分と秒に直す）","処理":["数でない・負・有限でない時は「不明」","60 秒未満は「N秒」","60 秒以上は「M分S秒」（秒は小数を切り捨てる）"],"引数":{"sec":"経過時間の秒"},"戻り値":"例: 45秒、2分5秒、60分0秒、不明"}
  function formatElapsed(sec) {
    if (typeof sec !== "number" || !isFinite(sec) || sec < 0) { return "不明"; }
    var whole = Math.floor(sec);
    if (whole < 60) { return whole + "秒"; }
    return Math.floor(whole / 60) + "分" + (whole % 60) + "秒";
  }

  // {"責務":"追加学習の要求を作る。学習の設定は変えず、init_model_dir だけを足す（既存の train op をそのまま使う）","処理":["base（元の成果物の保存先）が空でなければ検査を通す","出力先（out_dir）が元の成果物と同じなら拒否する（元を上書きしない）","検査が通れば、trainReq の全ての項目をそのまま写し、init_model_dir を足す"],"引数":{"trainReq":"検査を通った学習の要求（validateTrain の req）","base":"元の成果物の保存先"},"戻り値":"{ok, op, req, errors}。op は train"}
  function buildContinueRequest(trainReq, base) {
    var errors = {};
    var b = nonEmpty(base);
    if (!b) { errors.base = "続きを学習する成果物を一覧から選んでください"; }
    if (b && nonEmpty(trainReq.out_dir) === b) { errors.out_dir = "出力先には元の成果物と違うフォルダを指定してください（元を上書きしないため）"; }
    if (Object.keys(errors).length) { return { ok: false, op: CONTINUE_OP, req: {}, errors: errors }; }
    var req = Object.assign({}, trainReq, { init_model_dir: b });
    return { ok: true, op: CONTINUE_OP, req: req, errors: {} };
  }

  // 設定の保存・読込（U1401・O4）。秘密のキー（token・api_key・password・secret を含む鍵）は保存も画面への反映もしない
  var SECRET_KEY_RE = /token|api_key|apikey|password|secret/i;
  var PROFILE_SAVE_OP = "profile_save"; // 設定の保存の op（profile_store.save_profile）
  var PROFILE_LOAD_OP = "profile_load"; // 設定の読込の op（profile_store.load_profile）

  // {"責務":"鍵の名前が秘密（token・api_key・password・secret を含む）かを調べる","引数":{"key":"鍵の名前"},"戻り値":"秘密なら真。大文字小文字は問わない"}
  function isSecretKey(key) {
    return SECRET_KEY_RE.test(String(key));
  }

  // {"責務":"設定の辞書から秘密の鍵を除いた新しい辞書を作る（入れ子の辞書も同じく調べる。元の辞書は変えない）","処理":["辞書でなければ空の辞書を返す","秘密の鍵は捨てる","値が辞書なら、同じ処理を再帰的にかける"],"引数":{"obj":"設定の辞書"},"戻り値":"秘密の鍵を含まない新しい辞書"}
  function stripSecrets(obj) {
    if (!obj || typeof obj !== "object" || Array.isArray(obj)) { return {}; }
    var out = {};
    Object.keys(obj).forEach(function (k) {
      if (isSecretKey(k)) { return; }
      var v = obj[k];
      out[k] = v && typeof v === "object" && !Array.isArray(v) ? stripSecrets(v) : v;
    });
    return out;
  }

  // {"責務":"設定の保存の要求を作る。名前と置き場の前後の空白を除き、秘密の鍵を外してから検査する","処理":["置き場（root）と名前（name）が空なら拒否","profile が辞書でない、または秘密を外した後に鍵が無ければ拒否","検査が通れば {root, name, profile} を作る（profile は秘密を含まない写し）"],"引数":{"root":"成果物の置き場のフォルダ","name":"設定の名前","profile":"画面の値の辞書（資源・時間枠・学習規則）"},"戻り値":"{ok, op, req, errors}。op は profile_save。errors は項目名から理由への辞書"}
  function buildProfileSaveRequest(root, name, profile) {
    var errors = {};
    var r = nonEmpty(root);
    var n = nonEmpty(name);
    var clean = stripSecrets(profile);
    if (!r) { errors.root = "成果物の置き場のフォルダを指定してください"; }
    if (!n) { errors.name = "保存する設定の名前を入力してください"; }
    if (!profile || typeof profile !== "object" || Array.isArray(profile) || Object.keys(clean).length === 0) {
      errors.profile = "保存する設定の値がありません";
    }
    if (Object.keys(errors).length) { return { ok: false, op: PROFILE_SAVE_OP, req: {}, errors: errors }; }
    return { ok: true, op: PROFILE_SAVE_OP, req: { root: r, name: n, profile: clean }, errors: {} };
  }

  // {"責務":"設定の読込の要求を作る。置き場と名前の前後の空白を除き、空なら拒否する","引数":{"root":"成果物の置き場のフォルダ","name":"読む設定の名前"},"戻り値":"{ok, op, req, errors}。op は profile_load。errors は項目名から理由への辞書"}
  function buildProfileLoadRequest(root, name) {
    var errors = {};
    var r = nonEmpty(root);
    var n = nonEmpty(name);
    if (!r) { errors.root = "成果物の置き場のフォルダを指定してください"; }
    if (!n) { errors.name = "読み込む設定の名前を入力してください"; }
    if (Object.keys(errors).length) { return { ok: false, op: PROFILE_LOAD_OP, req: {}, errors: errors }; }
    return { ok: true, op: PROFILE_LOAD_OP, req: { root: r, name: n }, errors: {} };
  }

  // {"責務":"読込の応答から、画面の欄へ戻す値の辞書を作る（秘密の鍵は除く）","処理":["応答の profile が辞書でなければ空の辞書","秘密の鍵を外す（stripSecrets）"],"引数":{"res":"profile_load の応答（{name, profile} を含む。result の中身でも可）"},"戻り値":"画面へ戻す {鍵: 値} の辞書。読めなければ空の辞書"}
  function profileToValues(res) {
    var src = res && typeof res === "object" ? (res.result && typeof res.result === "object" ? res.result : res) : null;
    return stripSecrets(src && src.profile);
  }

  // 設定の単独ファイルの書き出し・取り込み（U1407）。秘密は含めない（書き出しは profile_store が token を拒否し、取り込みも同じ検査を通る）
  var PROFILE_EXPORT_OP = "profile_export"; // 設定の書き出しの op（profile_file.export_profile）
  var PROFILE_IMPORT_OP = "profile_import"; // 設定の取り込みの op（profile_file.import_profile）

  // {"責務":"設定の書き出しの要求を作る（成果物の設定を、書き出し先のフォルダの profile.json へ写す）。既にあれば既存の op が拒否する（上書きしない）","処理":["置き場（root）・成果物の名前（name）・書き出し先のフォルダ（dest）の前後の空白を除く","どれかが空なら拒否する","検査が通れば {root, name, dest} の要求を作る（秘密は含めない）"],"引数":{"root":"成果物の置き場のフォルダ","name":"書き出す成果物のフォルダ名","dest":"書き出し先のフォルダのパス"},"戻り値":"{ok:true, op, req} または {ok:false, error}。error は利用者へ出す日本語の一文"}
  function buildProfileExportRequest(root, name, dest) {
    var r = nonEmpty(root);
    var n = nonEmpty(name);
    var d = nonEmpty(dest);
    if (!r) { return { ok: false, error: "成果物の置き場のフォルダを指定してください" }; }
    if (!n) { return { ok: false, error: "設定を書き出す成果物のフォルダ名を入力してください" }; }
    if (!d) { return { ok: false, error: "設定の書き出し先のフォルダを入力してください" }; }
    return { ok: true, op: PROFILE_EXPORT_OP, req: { root: r, name: n, dest: d } };
  }

  // {"責務":"設定の取り込みの要求を作る（指定の profile.json を、成果物の設定として置く）。既にあれば既存の op が拒否する（上書きしない）","処理":["置き場（root）・取り込み先の成果物の名前（name）・取り込むファイル（source）の前後の空白を除く","どれかが空なら拒否する","検査が通れば {root, name, source} の要求を作る（秘密は含めない。検査は op が行う）"],"引数":{"root":"成果物の置き場のフォルダ","name":"取り込み先の成果物のフォルダ名","source":"取り込む profile.json のパス"},"戻り値":"{ok:true, op, req} または {ok:false, error}。error は利用者へ出す日本語の一文"}
  function buildProfileImportRequest(root, name, source) {
    var r = nonEmpty(root);
    var n = nonEmpty(name);
    var s = nonEmpty(source);
    if (!r) { return { ok: false, error: "成果物の置き場のフォルダを指定してください" }; }
    if (!n) { return { ok: false, error: "取り込み先の成果物のフォルダ名を入力してください" }; }
    if (!s) { return { ok: false, error: "取り込む設定ファイル（profile.json）のパスを入力してください" }; }
    return { ok: true, op: PROFILE_IMPORT_OP, req: { root: r, name: n, source: s } };
  }

  var BUNDLE_EXPORT_OP = "bundle_export"; // 成果物の書き出しの op（別の PC へ持ち運ぶ・O6）
  var BUNDLE_IMPORT_OP = "bundle_import"; // 成果物の取り込みの op（持ち運びのフォルダから置き場へ・O6）

  // {"責務":"成果物の書き出しの要求を作る（書き出し先のフォルダへ、成果物を持ち運び用に写す）。上書きや成果物の中への書き出しは既存の op が拒否する","処理":["置き場（root）・成果物の名前（name）・書き出し先（dest）の前後の空白を除く","どれかが空なら拒否する","検査が通れば {root, name, dest} の要求を作る（秘密は含めない）"],"引数":{"root":"成果物の置き場のフォルダ","name":"書き出す成果物のフォルダ名","dest":"書き出し先のフォルダのパス"},"戻り値":"{ok:true, req} または {ok:false, error}。error は利用者へ出す日本語の一文"}
  function buildBundleExportRequest(root, name, dest) {
    var r = nonEmpty(root);
    var n = nonEmpty(name);
    var d = nonEmpty(dest);
    if (!r) { return { ok: false, error: "成果物の置き場のフォルダを指定してください" }; }
    if (!n) { return { ok: false, error: "書き出す成果物のフォルダ名を入力してください" }; }
    if (!d) { return { ok: false, error: "書き出し先のフォルダを入力してください" }; }
    return { ok: true, req: { root: r, name: n, dest: d } };
  }

  // {"責務":"成果物の取り込みの要求を作る（持ち運びのフォルダから置き場へ、取り込み後の名前で写す）。取り込み先が既にあれば既存の op が拒否する（上書きしない）","処理":["置き場（root）・持ち運びのフォルダ（bundle）・取り込み後の名前（name）の前後の空白を除く","どれかが空なら拒否する","検査が通れば {root, name, bundle} の要求を作る（秘密は含めない）"],"引数":{"root":"成果物の置き場のフォルダ","name":"取り込み後のフォルダ名","bundle":"持ち運びのフォルダのパス"},"戻り値":"{ok:true, req} または {ok:false, error}。error は利用者へ出す日本語の一文"}
  function buildBundleImportRequest(root, name, bundle) {
    var r = nonEmpty(root);
    var n = nonEmpty(name);
    var b = nonEmpty(bundle);
    if (!r) { return { ok: false, error: "成果物の置き場のフォルダを指定してください" }; }
    if (!b) { return { ok: false, error: "持ち運びのフォルダを入力してください" }; }
    if (!n) { return { ok: false, error: "取り込み後のフォルダ名を入力してください" }; }
    return { ok: true, req: { root: r, name: n, bundle: b } };
  }

  // {"責務":"学習規則の欄の値から、学習の要求に入れる規則の鍵（rule）の辞書を作る（U1410）。鍵の名前は presets.py の preset_apply が読む rule と同じ","処理":["id が空・空白だけ・文字列でない時は空の辞書","rules の中に同じ id の規則が無い時は空の辞書（未知の規則は送らない）","一覧にある id なら {rule: id} を返す（前後の空白は除く）"],"引数":{"rules":"preset_list の rules（id の項目の配列）","id":"学習規則の欄の値"},"戻り値":"{rule: id} または空の辞書","副作用":"なし"}
  function ruleRequestKey(rules, id) {
    var key = nonEmpty(id);
    if (!key) { return {}; }
    var list = Array.isArray(rules) ? rules : [];
    for (var i = 0; i < list.length; i++) {
      if (list[i] && list[i].id === key) { return { rule: key }; }
    }
    return {};
  }

  var AUDIT_VIEW_OP = "audit_view"; // 監査記録の閲覧の op（読むだけ。U1404）
  var AUDIT_DEFAULT_LIMIT = 100; // 件数の指定が無い・不正な時の既定
  var AUDIT_MAX_LIMIT = 500; // 画面から一度に求める件数の上限（サーバーの上限 1000 より小さく保つ）

  // {"責務":"監査記録の閲覧の要求を作る。期間・利用者・操作名は前後の空白を除き、空なら None（絞らない）として送る","処理":["since・until・user・op は nonEmpty で整える（空・空白だけは null）","limit は整数に丸め、1〜500 に収める。数でない時は既定の 100","期間は文字列のまま送る（形の検査はサーバーの search_records に任せる）"],"引数":{"v":"{since, until, user, op, limit}（画面の欄の値。limit は数または文字列）"},"戻り値":"{op, req}。op は audit_view。req は since・until・user・op（None 可）と limit（整数）"}
  function buildAuditRequest(v) {
    var src = v || {};
    var n = Math.floor(Number(src.limit));
    var limit = isFinite(n) && String(src.limit).trim() !== "" ? Math.min(AUDIT_MAX_LIMIT, Math.max(1, n)) : AUDIT_DEFAULT_LIMIT;
    return {
      op: AUDIT_VIEW_OP,
      req: {
        since: nonEmpty(src.since),
        until: nonEmpty(src.until),
        user: nonEmpty(src.user),
        op: nonEmpty(src.op),
        limit: limit
      }
    };
  }

  var EVAL_HISTORY_OP = "benchmark_history_read"; // 評価の結果の読み戻しの op（benchhistory_ops.history_read_op。読むだけ。U1408）
  var EVAL_HISTORY_LIMIT = 100; // 読み戻す件数（benchhistory.LIMIT_MAX と同じ上限）

  // {"責務":"置き場の実パスと成果物のフォルダ名から、成果物フォルダのパスを作る（区切りは置き場のパスに合わせる）","処理":["置き場の末尾の区切りを除く","パスに \\ が有り / が無ければ \\ を、それ以外は / を区切りにする","置き場・区切り・名前を続ける"],"引数":{"root":"置き場の実パス","name":"成果物のフォルダ名"},"戻り値":"成果物フォルダのパスの文字列","副作用":"なし"}
  function artifactPath(root, name) {
    var r = String(root || "");
    var sep = r.indexOf("\\") >= 0 && r.indexOf("/") < 0 ? "\\" : "/";
    return r.replace(/[\\/]+$/, "") + sep + String(name);
  }

  // {"責務":"成果物の評価の履歴を読む要求を作る（読むだけ。末尾から最大 100 件）","処理":["modelDir が空でない文字列でなければ拒否する","検査が通れば {model_dir, limit} の要求を作る"],"引数":{"modelDir":"成果物のフォルダのパス"},"戻り値":"{ok, op, req, error}。op は benchmark_history_read。error は利用者へ出す日本語の一文","副作用":"なし"}
  function buildEvalHistoryRequest(modelDir) {
    var m = nonEmpty(modelDir);
    if (!m) { return { ok: false, op: EVAL_HISTORY_OP, req: {}, error: "成果物のフォルダが指定されていません" }; }
    return { ok: true, op: EVAL_HISTORY_OP, req: { model_dir: m, limit: EVAL_HISTORY_LIMIT }, error: "" };
  }

  // {"責務":"評価の履歴（bench_history の行）から、一覧に出す一行の要約を作る（結果が無ければ「評価なし」）","処理":["記録が配列でない・空なら「評価なし」","件数を数え、最新（末尾）の合否と困惑度を文にする","困惑度が数でなければ「-」とする"],"引数":{"records":"古い順の記録の配列（pass・perplexity を持つ）"},"戻り値":"例: 評価 3 件・最新 合格・困惑度 12.35。無ければ「評価なし」","副作用":"なし"}
  function evalSummary(records) {
    var list = Array.isArray(records) ? records : [];
    if (list.length === 0) { return "評価なし"; }
    var last = list[list.length - 1] || {};
    var ppl = typeof last.perplexity === "number" && isFinite(last.perplexity) ? String(Math.round(last.perplexity * 100) / 100) : "-";
    return "評価 " + list.length + " 件・最新 " + (last.pass === true ? "合格" : "不合格") + "・困惑度 " + ppl;
  }

  // {"責務":"一覧で選んだ成果物のうち、比べる二つを取り出す（ちょうど二つで、同じ成果物でない時だけ通す）","処理":["選んだ保存先の重複を除く","二つ以外は拒否（一つ・三つ以上は比べられない）","同じ保存先が二回選ばれた時は拒否する","二つなら選んだ順の {a, b} を返す"],"引数":{"picked":"選んだ成果物の保存先の配列（選んだ順）"},"戻り値":"{ok, a, b, error}。error は利用者へ出す日本語の一文"}
  function pickPair(picked) {
    var list = Array.isArray(picked) ? picked : [];
    if (list.length !== 2) { return { ok: false, a: "", b: "", error: "比べる成果物を二つ選んでください（今 " + list.length + " つ）" }; }
    if (list[0] === list[1]) { return { ok: false, a: "", b: "", error: "A と B には違う成果物を選んでください" }; }
    return { ok: true, a: list[0], b: list[1], error: "" };
  }

  // 文字の大きさ（U1409）。端末の localStorage に段階の名前だけを保存する。倍率は文書のルートの --text-scale に入れる。
  var TEXT_SIZE_KEY = "oll.textsize.v1";
  var TEXT_SIZES = { standard: 1, large: 1.25, xlarge: 1.5 }; // 三段階と倍率。既定は standard（倍率 1）
  var TEXT_SIZE_DEFAULT = "standard";
  // 保護（U1409）。子どもが使う時のための確認の切り替え。既定はオフで、保存の値は "on" のときだけオン。
  var PROTECT_KEY = "oll.protect.v1";

  // {"責務":"保存された文字の大きさの値を検査し、段階と倍率を決める。不正な値は既定（標準）に戻す","処理":["値が三段階の名前のどれかと一致する時だけ、その段階を使う（継承された名前も含め、自分の鍵だけを見る）","それ以外（null・数・未知の文字列）は既定の標準に戻す"],"引数":{"raw":"localStorage から読んだ値（無ければ null）"},"戻り値":"{key, scale}。key は三段階のどれか、scale はその倍率（標準は 1）","副作用":"なし"}
  function decideTextSize(raw) {
    var known = typeof raw === "string" && Object.prototype.hasOwnProperty.call(TEXT_SIZES, raw);
    var key = known ? raw : TEXT_SIZE_DEFAULT;
    return { key: key, scale: TEXT_SIZES[key] };
  }

  // {"責務":"保存された保護の値から、保護をオンにするかを決める。オフが既定で、オンと保存された時だけ真にする","引数":{"raw":"localStorage から読んだ値（無ければ null）"},"戻り値":"真偽値（真なら保護がオン）","副作用":"なし"}
  function protectFromStored(raw) {
    return raw === "on";
  }

  // {"責務":"学習の開始の前に出す確認文を作る。保護がオフなら確認は要らない","処理":["保護がオフ（真以外）なら null を返す","オンなら、開始する作業の名前を入れた確認文を返す（名前が空なら「学習」）"],"引数":{"protectOn":"保護がオンか（真偽値）","what":"開始する作業の名前（例: 学習）"},"戻り値":"確認文の文字列。確認が要らない時は null","副作用":"なし"}
  function startConfirmText(protectOn, what) {
    if (protectOn !== true) { return null; }
    var name = nonEmpty(what) || "学習";
    return "保護がオンです。" + name + "を開始します。よろしいですか？";
  }

  // 暗い表示（U1501）。端末の localStorage に "on" か "off" を保存する。既定は明るい表示（off）
  var DARK_KEY = "oll.darkmode.v1";
  var DARK_DEFAULT = "off";

  // {"責務":"保存された暗い表示の値を検査し、\"on\" か \"off\" に決める。不正な値は既定の明るい表示（off）に戻す","処理":["値が文字列で \"on\" と一致する時だけ on にする","それ以外（null・未知の文字列・大文字の ON など）は既定の off にする"],"引数":{"raw":"localStorage から読んだ値（無ければ null）"},"戻り値":"\"on\" か \"off\"","副作用":"なし"}
  function decideDarkMode(raw) {
    return raw === "on" ? "on" : DARK_DEFAULT;
  }

  // 縦書き（U1703）。端末の localStorage に "on" か "off" を保存する。既定は横書き（off）
  var VERTICAL_KEY = "oll.vertical.v1";
  var VERTICAL_DEFAULT = "off";

  // {"責務":"保存された縦書きの値を検査し、\"on\" か \"off\" に決める。不正な値は既定の横書き（off）に戻す","処理":["値が文字列で \"on\" と一致する時だけ on にする","それ以外（null・未知の文字列・大文字の ON など）は既定の off にする"],"引数":{"raw":"localStorage から読んだ値（無ければ null）"},"戻り値":"\"on\" か \"off\"","副作用":"なし"}
  function decideVerticalMode(raw) {
    return raw === "on" ? "on" : VERTICAL_DEFAULT;
  }

  // 完了の印（U1503）。学習が完了したら、ページのタイトルの先頭にこの印を付ける
  var DONE_MARK = "✓ ";

  // {"責務":"ページのタイトルの先頭に完了の印を付ける（既に付いていれば二重にしない）","処理":["題名が既に完了の印で始まる時は、そのまま返す","それ以外は完了の印を先頭に付ける"],"引数":{"title":"印を付ける前の題名"},"戻り値":"完了の印を付けた題名の文字列","副作用":"なし"}
  function markDoneTitle(title) {
    var t = String(title);
    return t.indexOf(DONE_MARK) === 0 ? t : DONE_MARK + t;
  }

  // {"責務":"完了の印を付けた題名から印を外し、元の題名に戻す（印が無ければそのまま返す）","処理":["先頭が完了の印と一致する時だけ、その印を一つ外す","それ以外は題名をそのまま返す"],"引数":{"title":"完了の印を付けた題名"},"戻り値":"元に戻した題名の文字列","副作用":"なし"}
  function unmarkDoneTitle(title) {
    var t = String(title);
    return t.indexOf(DONE_MARK) === 0 ? t.slice(DONE_MARK.length) : t;
  }

  var api = {
    DARK_KEY: DARK_KEY,
    decideDarkMode: decideDarkMode,
    VERTICAL_KEY: VERTICAL_KEY,
    decideVerticalMode: decideVerticalMode,
    DONE_MARK: DONE_MARK,
    markDoneTitle: markDoneTitle,
    unmarkDoneTitle: unmarkDoneTitle,
    TEXT_SIZE_KEY: TEXT_SIZE_KEY,
    PROTECT_KEY: PROTECT_KEY,
    TEXT_SIZES: TEXT_SIZES,
    decideTextSize: decideTextSize,
    protectFromStored: protectFromStored,
    startConfirmText: startConfirmText,
    EVAL_HISTORY_OP: EVAL_HISTORY_OP,
    artifactPath: artifactPath,
    buildEvalHistoryRequest: buildEvalHistoryRequest,
    evalSummary: evalSummary,
    pickPair: pickPair,
    AUDIT_VIEW_OP: AUDIT_VIEW_OP,
    buildAuditRequest: buildAuditRequest,
    BUNDLE_EXPORT_OP: BUNDLE_EXPORT_OP,
    BUNDLE_IMPORT_OP: BUNDLE_IMPORT_OP,
    buildBundleExportRequest: buildBundleExportRequest,
    buildBundleImportRequest: buildBundleImportRequest,
    COMPARE_OP: COMPARE_OP,
    CONTINUE_OP: CONTINUE_OP,
    validateCompare: validateCompare,
    compareSummary: compareSummary,
    lossPoints: lossPoints,
    lossPolyline: lossPolyline,
    formatElapsed: formatElapsed,
    ruleDescription: ruleDescription,
    ruleRequestKey: ruleRequestKey,
    buildContinueRequest: buildContinueRequest,
    PROFILE_SAVE_OP: PROFILE_SAVE_OP,
    PROFILE_LOAD_OP: PROFILE_LOAD_OP,
    isSecretKey: isSecretKey,
    stripSecrets: stripSecrets,
    buildProfileSaveRequest: buildProfileSaveRequest,
    buildProfileLoadRequest: buildProfileLoadRequest,
    profileToValues: profileToValues,
    PROFILE_EXPORT_OP: PROFILE_EXPORT_OP,
    PROFILE_IMPORT_OP: PROFILE_IMPORT_OP,
    buildProfileExportRequest: buildProfileExportRequest,
    buildProfileImportRequest: buildProfileImportRequest
  };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  else { root.OllLearnOps = api; }
})(typeof self !== "undefined" ? self : this);
