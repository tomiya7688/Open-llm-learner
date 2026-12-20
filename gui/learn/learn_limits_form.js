// 学習画面の資源の欄（G10）の検査と要求への入れ方を決める純粋な関数。CPU 占有（cpu_percent）と優先度（priority）を扱う。
// 通信・DOM・ファイルには触れない。画面（app.js の validateTrain）と試験（tools/gui/test_learn_limits_form.js）の両方から使う。
// 規則は core/cmd/mods/train/cpu_thread_budget.py（占有は 1 から 100 の整数）と priority_nice.py（低・標準・高）に合わせる。
(function (root) {
  "use strict";

  // 優先度の欄で受け付ける値。空（指定しない）は要求に入れない
  var PRIORITY_LEVELS = ["低", "標準", "高"];

  // 占有率の下限と上限（cpu_thread_budget.thread_count の規則と同じ）
  var CPU_PERCENT_MIN = 1;
  var CPU_PERCENT_MAX = 100;

  // {"責務":"文字列が整数を表すか調べて数にする（安全な整数の範囲だけ。app.js の toInt と同じ規則）","処理":["整数の書式（符号と数字だけ）でなければ null","Number.isSafeInteger でなければ null"],"引数":{"s":"入力の文字列"},"戻り値":"整数。整数でなければ null"}
  function toSafeInt(s) {
    var t = String(s).trim();
    if (!/^-?\d+$/.test(t)) { return null; }
    var n = Number(t);
    return Number.isSafeInteger(n) ? n : null;
  }

  // {"責務":"欄の値が空（未入力・空白だけ）かを調べる","引数":{"v":"欄の値（未定義・文字列・その他）"},"戻り値":"未定義か、空白だけの文字列なら真"}
  function isBlank(v) {
    return v === undefined || v === null || String(v).trim() === "";
  }

  // {"責務":"CPU 占有の欄を検査し、要求に入れる値を決める（空は指定なし・1 から 100 の整数だけ通す）",
  //  "処理":["空なら何も入れない","整数でなければ誤りを返す（小数・文字・bool 相当の文字は拒否）","1 から 100 の範囲外は誤り","範囲内なら cpu_percent として要求に入れる"],
  //  "引数":{"v":"欄の値（cpu_percent）"},
  //  "戻り値":{"errors":"誤りの文言（無ければ空）","req":"cpu_percent を入れた辞書（指定が無ければ空）"}}
  function checkCpuPercent(v) {
    var out = { errors: {}, req: {} };
    if (isBlank(v)) { return out; }
    var n = toSafeInt(v);
    if (n === null || n < CPU_PERCENT_MIN || n > CPU_PERCENT_MAX) {
      out.errors.cpu_percent = "CPU 占有は 1 から 100 の整数で指定してください（空は指定なし）";
    } else {
      out.req.cpu_percent = n;
    }
    return out;
  }

  // {"責務":"優先度の欄を検査し、要求に入れる値を決める（空は指定なし・低・標準・高のどれか）",
  //  "処理":["空なら何も入れない","低・標準・高のどれかでなければ誤りを返す","どれかなら priority として要求に入れる"],
  //  "引数":{"v":"欄の値（priority）"},
  //  "戻り値":{"errors":"誤りの文言（無ければ空）","req":"priority を入れた辞書（指定が無ければ空）"}}
  function checkPriority(v) {
    var out = { errors: {}, req: {} };
    if (isBlank(v)) { return out; }
    var s = String(v).trim();
    if (PRIORITY_LEVELS.indexOf(s) < 0) {
      out.errors.priority = "優先度は 低・標準・高 のどれかにしてください（空は指定なし）";
    } else {
      out.req.priority = s;
    }
    return out;
  }

  // {"責務":"資源の欄（CPU 占有・優先度）をまとめて検査し、学習の要求へ足す項目を決める（G10）",
  //  "処理":["checkCpuPercent で占有率を検査する","checkPriority で優先度を検査する","誤りは errors に、正しい値は req に集める（誤りがあっても両方を調べる）"],
  //  "引数":{"v":"画面の欄の値の辞書（cpu_percent・priority を読む。無い項目は指定なしとして扱う）"},
  //  "戻り値":{"errors":"項目名から誤りの文言への辞書（誤りが無ければ空）","req":"要求に足す項目の辞書（指定が無い項目は含めない）"},
  //  "副作用":"なし（v は変更しない）",
  //  "補足":"保持上限（件数・容量）と再開は validateTrain の既存の検査を使うため、ここでは扱わない"}
  function validateLimitsForm(v) {
    var input = v || {};
    var cpu = checkCpuPercent(input.cpu_percent);
    var pri = checkPriority(input.priority);
    return {
      errors: Object.assign({}, cpu.errors, pri.errors),
      req: Object.assign({}, cpu.req, pri.req)
    };
  }

  var api = {
    PRIORITY_LEVELS: PRIORITY_LEVELS,
    CPU_PERCENT_MIN: CPU_PERCENT_MIN,
    CPU_PERCENT_MAX: CPU_PERCENT_MAX,
    checkCpuPercent: checkCpuPercent,
    checkPriority: checkPriority,
    validateLimitsForm: validateLimitsForm
  };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OllLearnLimitsForm = api; }
})(typeof window !== "undefined" ? window : (typeof self !== "undefined" ? self : undefined));
