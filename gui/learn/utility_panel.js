// 学習画面の補助機能（U2805）の入力の検査と、要求の作成の純粋な部品。
// 12 個の op（utility_unit ほか）の入力欄の定義（UTILITY_FIELDS）と、入力の値から要求を作る validateUtility を持つ。
// 画面（app.js）と試験（tools/gui/test_utility_panel.js）の両方から使う。通信や DOM の要素には触れない。
// 検査は画面の入力の段階で行い、誤りは errors に画面の文言で入れる。要求の形は utility_ops.py の各 *_op に合わせる。
(function (root) {
  "use strict";

  var MAX_EXIF_B64 = 1048576; // 写真の base64 の上限（utility_ops.EXIF_B64_MAX と同じ 1 MiB）
  var NUMBER_RE = /^[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?$/; // 数の文字列（空白を除いてから見る）
  var INTEGER_RE = /^[+-]?\d+$/; // 整数の文字列
  var DATE_RE = /^(\d{4})-(\d{2})-(\d{2})$/; // YYYY-MM-DD
  var BASE64_RE = /^[A-Za-z0-9+/]+={0,2}$/; // base64 の文字だけで、末尾の = は二つまで

  // 12 個の補助機能の op の名前（utility_ops.OPS と serve_main の許可リストに対応する）
  var UTILITY_OPS = [
    "utility_unit", "utility_wareki", "utility_terms", "utility_redact", "utility_diff", "utility_exif",
    "utility_timeline", "utility_geojson", "utility_stl", "utility_speaker_turns", "utility_one_hand_order",
    "utility_annotation_layout"
  ];

  // {"責務":"op ごとの入力欄の定義を作る小さな関数。key・label・kind・placeholder を一つの形にそろえる","引数":{"key":"要求の項目の名前","label":"画面の名前","kind":"text・textarea・number・json・select のどれか","extra":"placeholder や options など追加の項目"},"戻り値":"入力欄の定義の辞書","副作用":"なし","エラー":"なし"}
  function field(key, label, kind, extra) {
    var f = { key: key, label: label, kind: kind };
    if (extra) { Object.keys(extra).forEach(function (k) { f[k] = extra[k]; }); }
    return f;
  }

  // 選択欄に出す名前（op の名前ごとに、利用者に分かる短い名前）
  var UTILITY_TITLES = {
    utility_unit: "単位換算", utility_wareki: "和暦と西暦", utility_terms: "禁止語の検査", utility_redact: "伏せ字",
    utility_diff: "差分", utility_exif: "写真の位置の削除", utility_timeline: "年表", utility_geojson: "GeoJSON の要約",
    utility_stl: "STL の要約", utility_speaker_turns: "発言の区間", utility_one_hand_order: "片手の操作の順",
    utility_annotation_layout: "注釈の配置"
  };

  // 入力欄の定義。画面はこの一覧から入力欄を作り、検査（validateUtility）は同じ key と label を使う
  var UTILITY_FIELDS = {
    utility_unit: [
      field("value", "値", "number", { placeholder: "例: 1" }),
      field("src", "元の単位", "text", { placeholder: "例: inch" }),
      field("dst", "換算後の単位", "text", { placeholder: "例: cm" })
    ],
    utility_wareki: [
      field("era", "元号（空欄なら西暦を和暦へ）", "text", { placeholder: "例: 令和（和暦から西暦へ送る時だけ）" }),
      field("year", "年（和暦は「元」も可）", "text", { placeholder: "例: 2026 または 元" }),
      field("month", "月", "integer", { placeholder: "例: 12" }),
      field("day", "日", "integer", { placeholder: "例: 14" })
    ],
    utility_terms: [
      field("text", "本文", "textarea", { placeholder: "調べる本文" }),
      field("pairs", "禁止語と推奨語（JSON）", "json", { placeholder: "例: [{\"ban\": \"見れる\", \"prefer\": \"見られる\"}]" })
    ],
    utility_redact: [
      field("text", "伏せる本文", "textarea", { placeholder: "電話・メール・郵便番号を含む本文" })
    ],
    utility_diff: [
      field("old", "旧の文書", "textarea", { placeholder: "比べる前の文書" }),
      field("new", "新の文書", "textarea", { placeholder: "比べた後の文書" })
    ],
    utility_exif: [
      field("data_b64", "JPEG（base64）", "textarea", { placeholder: "JPEG のバイト列を base64 にした文字列（1 MiB まで）" })
    ],
    utility_timeline: [
      field("mode", "入力の種類", "select", { options: [["text", "本文から日付を取り出す"], ["events", "日付つきの出来事を並べる"]] }),
      field("text", "本文（本文から取り出す時）", "textarea", { placeholder: "例: 2026年12月14日と2025/01/02" }),
      field("events", "出来事（JSON。並べる時）", "json", { placeholder: "例: [{\"date\": \"2026-12-14\", \"text\": \"提出\"}]" })
    ],
    utility_geojson: [
      field("text", "GeoJSON の文字列", "textarea", { placeholder: "{\"type\": \"FeatureCollection\", ...}" })
    ],
    utility_stl: [
      field("text", "ASCII の STL の文字列", "textarea", { placeholder: "solid ... endsolid" })
    ],
    utility_speaker_turns: [
      field("utterances", "発言（JSON）", "json", { placeholder: "例: [{\"speaker\": \"A\", \"start\": 0, \"text\": \"こんにちは\"}]" })
    ],
    utility_one_hand_order: [
      field("actions", "操作（JSON）", "json", { placeholder: "例: [{\"name\": \"保存\", \"priority\": 3}]" }),
      field("handedness", "利き手", "select", { options: [["right", "右手"], ["left", "左手"]] })
    ],
    utility_annotation_layout: [
      field("width", "画面の幅", "number", { placeholder: "例: 800" }),
      field("height", "画面の高さ", "number", { placeholder: "例: 600" }),
      field("annotations", "注釈（JSON）", "json", { placeholder: "例: [{\"id\": \"a\", \"x\": 10, \"y\": 10, \"w\": 100, \"h\": 40}]" })
    ]
  };

  // {"責務":"入力欄の名前を、画面の文言の項目名として返す","引数":{"op":"op の名前","key":"項目の名前"},"戻り値":"画面の名前。見つからなければ項目名そのもの"}
  function labelOf(op, key) {
    var list = UTILITY_FIELDS[op] || [];
    for (var i = 0; i < list.length; i++) {
      if (list[i].key === key) { return list[i].label; }
    }
    return key;
  }

  // {"責務":"値を文字列として取り出す（無ければ空文字。前後の空白は除く）","引数":{"v":"入力の値の辞書","key":"項目の名前"},"戻り値":"文字列"}
  function strOf(v, key) {
    var x = v ? v[key] : undefined;
    return typeof x === "string" ? x.trim() : "";
  }

  // {"責務":"空でない文字列を求める。空（空白だけを含む）なら画面の文言をエラーに入れる。本文は入力のまま返す（前後の空白や改行を消さない）","引数":{"op":"op の名前","v":"入力の値","key":"項目","e":"エラーの辞書"},"戻り値":"入力のままの文字列（空の時は空文字）"}
  function needText(op, v, key, e) {
    var raw = v && typeof v[key] === "string" ? v[key] : "";
    if (raw.trim() === "") { e[key] = labelOf(op, key) + "を入力してください"; }
    return raw;
  }

  // {"責務":"数の欄を検査して数にする（真偽値や空、有限でない値は拒否する）","引数":{"op":"op の名前","v":"入力の値","key":"項目","e":"エラーの辞書"},"戻り値":"数。誤りなら null"}
  function needNumber(op, v, key, e) {
    var s = strOf(v, key);
    if (s === "" || !NUMBER_RE.test(s)) {
      e[key] = labelOf(op, key) + "は数で入力してください";
      return null;
    }
    var n = Number(s);
    if (!isFinite(n)) { e[key] = labelOf(op, key) + "は有限の数で入力してください"; return null; }
    return n;
  }

  // {"責務":"整数の欄を検査して整数にする","引数":{"op":"op の名前","v":"入力の値","key":"項目","e":"エラーの辞書"},"戻り値":"整数。誤りなら null"}
  function needInteger(op, v, key, e) {
    var s = strOf(v, key);
    if (s === "" || !INTEGER_RE.test(s)) {
      e[key] = labelOf(op, key) + "は整数で入力してください";
      return null;
    }
    return Number(s);
  }

  // {"責務":"JSON の欄を検査し、空でない一覧として取り出す","引数":{"op":"op の名前","v":"入力の値","key":"項目","e":"エラーの辞書"},"戻り値":"一覧。誤りや空なら null（エラーに文言を入れる）"}
  function needJsonList(op, v, key, e) {
    var s = strOf(v, key);
    if (s === "") { e[key] = labelOf(op, key) + "を入力してください"; return null; }
    var parsed;
    try { parsed = JSON.parse(s); } catch (err) { e[key] = labelOf(op, key) + "は JSON の形で入力してください"; return null; }
    if (!Array.isArray(parsed)) { e[key] = labelOf(op, key) + "は一覧（[ ]で囲む）で入力してください"; return null; }
    if (parsed.length === 0) { e[key] = labelOf(op, key) + "を一つ以上入力してください"; return null; }
    return parsed;
  }

  // {"責務":"値が空でない文字列かを確かめる（空白だけの文字列は空とみなす）","引数":{"x":"検査する値"},"戻り値":"真偽"}
  function isNonEmptyString(x) { return typeof x === "string" && x.trim() !== ""; }
  // {"責務":"値が有限の数かを確かめる（真偽値や文字列は数としない）","引数":{"x":"検査する値"},"戻り値":"真偽"}
  function isFiniteNumber(x) { return typeof x === "number" && isFinite(x); }

  // {"責務":"YYYY-MM-DD の文字列が実在する日付かを確かめる","引数":{"s":"日付の文字列"},"戻り値":"真偽（形式が正しく、存在する日付なら真）"}
  function isRealDate(s) {
    var m = DATE_RE.exec(s);
    if (!m) { return false; }
    var y = Number(m[1]), mo = Number(m[2]), d = Number(m[3]);
    var dt = new Date(Date.UTC(y, mo - 1, d));
    return dt.getUTCFullYear() === y && dt.getUTCMonth() === mo - 1 && dt.getUTCDate() === d;
  }

  // 12 個の op ごとの要求の作り方。誤りは e に入れ、要求は返す（誤りが無い時だけ使う）
  var BUILDERS = {
    // {"責務":"単位換算の要求を作る","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_unit: function (v, e) {
      var value = needNumber("utility_unit", v, "value", e);
      // 単位の名前は前後の空白を除いて送る
      var src = needText("utility_unit", v, "src", e).trim();
      var dst = needText("utility_unit", v, "dst", e).trim();
      return { value: value, src: src, dst: dst };
    },
    // {"責務":"和暦の要求を作る（元号があれば和暦から西暦へ、なければ西暦から和暦へ）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_wareki: function (v, e) {
      var era = strOf(v, "era");
      var month = needInteger("utility_wareki", v, "month", e);
      var day = needInteger("utility_wareki", v, "day", e);
      var req;
      if (era === "") {
        var year = needInteger("utility_wareki", v, "year", e);
        req = { year: year, month: month, day: day };
      } else {
        // 元年は「元」の文字でも送れる（wareki.GANNEN と同じ）。それ以外は整数
        var yearText = strOf(v, "year");
        var yearValue = yearText === "元" ? "元" : needInteger("utility_wareki", v, "year", e);
        req = { era: era, year: yearValue, month: month, day: day };
      }
      return req;
    },
    // {"責務":"禁止語の一覧の要求を作る","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_terms: function (v, e) {
      var text = needText("utility_terms", v, "text", e);
      var pairs = needJsonList("utility_terms", v, "pairs", e);
      if (pairs) {
        var bad = pairs.some(function (p) { return !p || typeof p !== "object" || !isNonEmptyString(p.ban) || !isNonEmptyString(p.prefer); });
        if (bad) { e.pairs = "禁止語と推奨語は、ban と prefer に空でない文字列を入れてください"; }
      }
      return { text: text, pairs: pairs };
    },
    // {"責務":"伏せ字の要求を作る","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_redact: function (v, e) {
      return { text: needText("utility_redact", v, "text", e) };
    },
    // {"責務":"差分の要求を作る","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_diff: function (v, e) {
      var old = needText("utility_diff", v, "old", e);
      var neu = needText("utility_diff", v, "new", e);
      return { old: old, new: neu };
    },
    // {"責務":"位置情報の削除の要求を作る（base64 の形と大きさを先に見る）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_exif: function (v, e) {
      var b64 = needText("utility_exif", v, "data_b64", e);
      if (b64 !== "") {
        if (b64.length > MAX_EXIF_B64) { e.data_b64 = "画像が大きすぎます（base64 で 1 MiB まで）"; }
        else if (!BASE64_RE.test(b64) || b64.length % 4 !== 0) { e.data_b64 = "JPEG は base64 の文字列で入力してください"; }
      }
      return { data_b64: b64 };
    },
    // {"責務":"年表の要求を作る。mode が events なら出来事の一覧、text なら本文から日付を取り出す","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_timeline: function (v, e) {
      var mode = strOf(v, "mode");
      if (mode === "events") {
        var events = needJsonList("utility_timeline", v, "events", e);
        if (events) {
          var badItem = events.some(function (it) { return !it || typeof it !== "object" || !isRealDate(String(it.date)) || !isNonEmptyString(it.text); });
          if (badItem) { e.events = "出来事は date（YYYY-MM-DD の実在する日付）と text（空でない文字列）を入れてください"; }
        }
        return { events: events };
      }
      if (mode !== "text") { e.mode = "入力の種類は本文か出来事のどちらかを選んでください"; return {}; }
      return { text: needText("utility_timeline", v, "text", e) };
    },
    // {"責務":"GeoJSON の要約の要求を作る","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_geojson: function (v, e) {
      return { text: needText("utility_geojson", v, "text", e) };
    },
    // {"責務":"STL の要約の要求を作る","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_stl: function (v, e) {
      return { text: needText("utility_stl", v, "text", e) };
    },
    // {"責務":"発言の区間化の要求を作る（話者・開始秒・本文の形と、開始秒の昇順を確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_speaker_turns: function (v, e) {
      var list = needJsonList("utility_speaker_turns", v, "utterances", e);
      if (!list) { return {}; }
      var out = [];
      var prev = null;
      for (var i = 0; i < list.length; i++) {
        var u = list[i];
        if (!u || typeof u !== "object" || !isNonEmptyString(u.speaker) || !isFiniteNumber(u.start) || u.start < 0 || typeof u.text !== "string") {
          e.utterances = "発言は speaker（空でない文字列）・start（0 以上の数）・text（文字列）を入れてください（" + (i + 1) + " 件目）";
          return {};
        }
        if (prev !== null && u.start < prev) { e.utterances = "開始秒は前の発言より小さくならないように並べてください（" + (i + 1) + " 件目）"; return {}; }
        prev = u.start;
        out.push({ speaker: u.speaker, start: u.start, text: u.text });
      }
      return { utterances: out };
    },
    // {"責務":"片手の操作の並べ替えの要求を作る（name の重複と priority の整数を確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_one_hand_order: function (v, e) {
      var list = needJsonList("utility_one_hand_order", v, "actions", e);
      var hand = strOf(v, "handedness");
      if (hand !== "right" && hand !== "left") { e.handedness = "利き手は右手か左手を選んでください"; }
      if (!list) { return {}; }
      var seen = {};
      var out = [];
      for (var i = 0; i < list.length; i++) {
        var a = list[i];
        if (!a || typeof a !== "object" || !isNonEmptyString(a.name) || !isFiniteNumber(a.priority) || a.priority < 0 || Math.floor(a.priority) !== a.priority) {
          e.actions = "操作は name（空でない文字列）と priority（0 以上の整数）を入れてください（" + (i + 1) + " 件目）";
          return {};
        }
        if (seen[a.name]) { e.actions = "操作の name が重複しています: " + a.name; return {}; }
        seen[a.name] = true;
        out.push({ name: a.name, priority: a.priority });
      }
      return { actions: out, handedness: hand };
    },
    // {"責務":"注釈の配置の要求を作る（画面の大きさ・注釈の形・id の重複を確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_annotation_layout: function (v, e) {
      var width = needNumber("utility_annotation_layout", v, "width", e);
      var height = needNumber("utility_annotation_layout", v, "height", e);
      if (width !== null && width <= 0) { e.width = "画面の幅は正の数で入力してください"; }
      if (height !== null && height <= 0) { e.height = "画面の高さは正の数で入力してください"; }
      var list = needJsonList("utility_annotation_layout", v, "annotations", e);
      if (!list) { return {}; }
      var seen = {};
      var out = [];
      for (var i = 0; i < list.length; i++) {
        var n = list[i];
        var ok = n && typeof n === "object" && isNonEmptyString(n.id) && isFiniteNumber(n.x) && isFiniteNumber(n.y) &&
          isFiniteNumber(n.w) && n.w > 0 && isFiniteNumber(n.h) && n.h > 0;
        if (!ok) { e.annotations = "注釈は id（空でない文字列）・x・y（数）・w・h（正の数）を入れてください（" + (i + 1) + " 件目）"; return {}; }
        if (seen[n.id]) { e.annotations = "注釈の id が重複しています: " + n.id; return {}; }
        seen[n.id] = true;
        out.push({ id: n.id, x: n.x, y: n.y, w: n.w, h: n.h });
      }
      return { width: width, height: height, annotations: out };
    }
  };

  // {"責務":"補助機能の入力の値を検査し、op の要求を作る。通信や画面には触れない","処理":["op が 12 個のどれかを確かめる（未知の名前は errors.op）","op ごとの作り方で入力を検査し、誤りを errors に画面の文言で入れる","誤りが無ければ ok を真にして要求を返す"],"引数":{"opName":"op の名前","values":"入力欄の値の辞書（文字列。欄の key をキーにする）"},"戻り値":"{ok, req, errors}。ok が真の時だけ req を使う","副作用":"なし","エラー":"誤りは例外にせず errors に入れる"}
  function validateUtility(opName, values) {
    if (!Object.prototype.hasOwnProperty.call(BUILDERS, opName)) {
      return { ok: false, req: {}, errors: { op: "補助機能の名前が正しくありません" } };
    }
    var v = values && typeof values === "object" ? values : {};
    var errors = {};
    var req = BUILDERS[opName](v, errors);
    var ok = Object.keys(errors).length === 0;
    return { ok: ok, req: ok ? req : {}, errors: errors };
  }

  // {"責務":"表示の欄に入れる値を文字列にする（数は文字列にし、有限でない数や欠けた値は空文字にする）","引数":{"x":"表示する値"},"戻り値":"文字列"}
  function cellText(x) {
    if (typeof x === "string") { return x; }
    if (typeof x === "number" && isFinite(x)) { return String(x); }
    return "";
  }

  // {"責務":"話者ごとの区間 1 件を、表の 1 行（話者・開始・終了・本文の 4 個の文字列）にする","引数":{"turn":"区間の辞書 {speaker, start, end, text}"},"戻り値":"4 個の文字列の配列","副作用":"なし","エラー":"なし。辞書でない時や欠けた項目は空文字の行になる"}
  function speakerTurnRow(turn) {
    var t = turn && typeof turn === "object" ? turn : {};
    return [cellText(t.speaker), cellText(t.start), cellText(t.end), cellText(t.text)];
  }

  // {"責務":"op の結果が区間の形（turns の列）なら、その全件を表の行の列にする。区間の形でなければ null を返し、呼び元は JSON 表示のままにする","引数":{"result":"op の結果の辞書（{turns: [...]} を期待する）"},"戻り値":"行（4 個の文字列の配列）の列。区間の形でなければ null","副作用":"なし","エラー":"なし"}
  function speakerTurnRows(result) {
    var turns = result && typeof result === "object" ? result.turns : undefined;
    if (!Array.isArray(turns)) { return null; }
    return turns.map(function (t) { return speakerTurnRow(t); });
  }

  var api = {
    UTILITY_OPS: UTILITY_OPS,
    UTILITY_TITLES: UTILITY_TITLES,
    UTILITY_FIELDS: UTILITY_FIELDS,
    labelOf: labelOf,
    validateUtility: validateUtility,
    speakerTurnRow: speakerTurnRow,
    speakerTurnRows: speakerTurnRows
  };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OllUtilityPanel = api; }
})(typeof window !== "undefined" ? window : (typeof self !== "undefined" ? self : undefined));
