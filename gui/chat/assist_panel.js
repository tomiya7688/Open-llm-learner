// チャット画面の補助（片手の並び・注釈の配置）の入力の検査と、結果の表の部品。
// 検査は画面の入力の段階で行い、誤りは errors に画面の文言で入れる。要求の形は assist_ops.py の各 *_op に合わせる。
// 通信や DOM には触れない純粋な関数だけを持つ。画面（app.js）と試験（tools/gui/test_chat_assist.js）の両方から使う。
(function (root) {
  "use strict";

  var NUMBER_RE = /^[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?$/; // 数の文字列（前後の空白を除いてから見る）
  var HANDEDNESS = ["right", "left"]; // 利き手の値（assist_ops と one_hand_layout の許す値）

  // {"責務":"文字列の入力を前後の空白を除いて取り出す（文字列でなければ空文字）","引数":{"x":"入力の値"},"戻り値":"文字列"}
  function strOf(x) {
    return typeof x === "string" ? x.trim() : "";
  }

  // {"責務":"JSON の一覧の欄を検査し、空でない配列として取り出す","引数":{"text":"欄の文字列","label":"画面の項目名"},"戻り値":"{list} または {error}（error は画面の文言）","副作用":"なし"}
  function parseList(text, label) {
    var s = strOf(text);
    if (s === "") { return { error: label + "を入力してください" }; }
    var parsed;
    try { parsed = JSON.parse(s); } catch (err) { return { error: label + "は JSON の形で入力してください" }; }
    if (!Array.isArray(parsed)) { return { error: label + "は一覧（[ ]で囲む）で入力してください" }; }
    if (parsed.length === 0) { return { error: label + "を一つ以上入力してください" }; }
    return { list: parsed };
  }

  // {"責務":"正の有限の数の欄を検査して数にする（空・数でない・0 以下を拒否する）","引数":{"text":"欄の文字列","label":"画面の項目名"},"戻り値":"{value} または {error}","副作用":"なし"}
  function parsePositiveNumber(text, label) {
    var s = strOf(text);
    if (s === "" || !NUMBER_RE.test(s)) { return { error: label + "は数で入力してください" }; }
    var n = Number(s);
    if (!isFinite(n)) { return { error: label + "は有限の数で入力してください" }; }
    if (n <= 0) { return { error: label + "は正の数で入力してください" }; }
    return { value: n };
  }

  // {"責務":"値が有限の数かを確かめる（真偽値や文字列は数としない）","引数":{"x":"検査する値"},"戻り値":"真偽"}
  function isFiniteNumber(x) {
    return typeof x === "number" && isFinite(x);
  }

  // {"責務":"操作の一覧の中身（名前と優先度）を検査する。名前は空でない文字列で重複させず、優先度は 0 以上の整数にする","引数":{"list":"JSON から得た配列"},"戻り値":"最初に見つかった誤りの文言。誤りが無ければ null","副作用":"なし"}
  function checkActions(list) {
    var seen = [];
    for (var i = 0; i < list.length; i++) {
      var no = i + 1;
      var item = list[i];
      if (!item || typeof item !== "object" || Array.isArray(item)) {
        return "操作の " + no + " 番目は名前と優先度を持つ辞書で入力してください";
      }
      var name = item.name;
      if (typeof name !== "string" || name.trim() === "") {
        return "操作の " + no + " 番目の名前は空でない文字列にしてください";
      }
      // 同じ名前は二つの操作を区別できないので拒否する
      if (seen.indexOf(name) >= 0) { return "名前が重複しています: " + name; }
      seen.push(name);
      var priority = item.priority;
      if (!isFiniteNumber(priority) || !Number.isInteger(priority) || priority < 0) {
        return "操作の " + no + " 番目の優先度は 0 以上の整数にしてください";
      }
    }
    return null;
  }

  // {"責務":"注釈の一覧の中身（id・位置・枠の大きさ）を検査する。id は空でない文字列で重複させず、x・y は有限の数、w・h は有限の正の数にする","引数":{"list":"JSON から得た配列"},"戻り値":"最初に見つかった誤りの文言。誤りが無ければ null","副作用":"なし"}
  function checkAnnotations(list) {
    var seen = [];
    for (var i = 0; i < list.length; i++) {
      var no = i + 1;
      var ann = list[i];
      if (!ann || typeof ann !== "object" || Array.isArray(ann)) {
        return "注釈の " + no + " 番目は id・x・y・w・h を持つ辞書で入力してください";
      }
      if (typeof ann.id !== "string" || ann.id.trim() === "") {
        return "注釈の " + no + " 番目の id は空でない文字列にしてください";
      }
      if (seen.indexOf(ann.id) >= 0) { return "注釈の id が重複しています: " + ann.id; }
      seen.push(ann.id);
      if (!isFiniteNumber(ann.x) || !isFiniteNumber(ann.y)) {
        return "注釈の " + no + " 番目の x と y は有限の数にしてください";
      }
      if (!isFiniteNumber(ann.w) || !isFiniteNumber(ann.h) || ann.w <= 0 || ann.h <= 0) {
        return "注釈の " + no + " 番目の w と h は正の有限の数にしてください";
      }
    }
    return null;
  }

  // {"責務":"片手の並びの入力を検査し、utility_one_hand_order の要求を作る","引数":{"input":"{actions: 操作の JSON の文字列, handedness: 利き手の値}"},"戻り値":"{ok, errors, req}。errors は項目名（actions・handedness）ごとの文言、req は誤りが無い時だけの要求","副作用":"なし"}
  function validateOneHand(input) {
    var src = input || {};
    var errors = {};
    var hand = typeof src.handedness === "string" ? src.handedness : "";
    if (HANDEDNESS.indexOf(hand) < 0) { errors.handedness = "利き手は右手か左手を選んでください"; }
    var parsed = parseList(src.actions, "操作");
    if (parsed.error) {
      errors.actions = parsed.error;
    } else {
      var msg = checkActions(parsed.list);
      if (msg) { errors.actions = msg; }
    }
    var ok = Object.keys(errors).length === 0;
    return {
      ok: ok,
      errors: errors,
      req: ok ? { actions: parsed.list, handedness: hand } : null
    };
  }

  // {"責務":"注釈の配置の入力を検査し、utility_annotation_layout の要求を作る","引数":{"input":"{width: 幅の文字列, height: 高さの文字列, annotations: 注釈の JSON の文字列}"},"戻り値":"{ok, errors, req}。errors は項目名（width・height・annotations）ごとの文言、req は誤りが無い時だけの要求","副作用":"なし"}
  function validateAnnotationLayout(input) {
    var src = input || {};
    var errors = {};
    var width = parsePositiveNumber(src.width, "画面の幅");
    var height = parsePositiveNumber(src.height, "画面の高さ");
    if (width.error) { errors.width = width.error; }
    if (height.error) { errors.height = height.error; }
    var parsed = parseList(src.annotations, "注釈");
    if (parsed.error) {
      errors.annotations = parsed.error;
    } else {
      var msg = checkAnnotations(parsed.list);
      if (msg) { errors.annotations = msg; }
    }
    var ok = Object.keys(errors).length === 0;
    return {
      ok: ok,
      errors: errors,
      req: ok ? { width: width.value, height: height.value, annotations: parsed.list } : null
    };
  }

  // {"責務":"片手の並びの応答から、画面に出す行（順番と名前）を作る","引数":{"doc":"応答の辞書（names の配列を持つ）"},"戻り値":"{no, name} の配列。names が無ければ空配列","副作用":"なし"}
  function oneHandRows(doc) {
    var names = doc && Array.isArray(doc.names) ? doc.names : [];
    return names.map(function (name, i) { return { no: i + 1, name: String(name) }; });
  }

  // {"責務":"注釈の配置の応答から、表に出す行（id・x・y・placed）を作る","引数":{"doc":"応答の辞書（placed の配列を持つ）"},"戻り値":"{id, x, y, placed} の文字列の配列。placed が無ければ空配列","副作用":"なし"}
  function annotationRows(doc) {
    var placed = doc && Array.isArray(doc.placed) ? doc.placed : [];
    return placed.map(function (p) {
      return { id: String(p.id), x: String(p.x), y: String(p.y), placed: String(p.placed) };
    });
  }

  var api = {
    OPS: { oneHand: "utility_one_hand_order", annotation: "utility_annotation_layout" },
    HANDEDNESS: HANDEDNESS,
    validateOneHand: validateOneHand,
    validateAnnotationLayout: validateAnnotationLayout,
    oneHandRows: oneHandRows,
    annotationRows: annotationRows
  };

  // 画面（ブラウザ）では window に置き、app.js から使う
  if (root) { root.OLLAssistPanel = api; }
  // 試験（node）から require する口
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
})(typeof window !== "undefined" ? window : null);
