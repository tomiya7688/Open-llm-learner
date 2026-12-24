// 補助機能の結果（単純なオブジェクト）から、何が分かったかを短い日本語の行にする純粋な関数。通信・画面の書き換え・副作用はない。
// ブラウザでは globalThis.opSummaryView、Node では module.exports から使える。
(function (root) {
  "use strict";

  // {"責務":{"FALLBACK_LINE":"件数などを一行で表せない時に出す文"},
  //  "補足":"JSON を見てもらうための案内。試験で文言を固定する"}
  var FALLBACK_LINE = "結果: 件数などは表示できません（JSON を見てください）";

  // {"責務":{"isObject":"値が null でない通常のオブジェクト（配列を含まない）かを判定する"},
  //  "処理":["null・非オブジェクト・配列は false にする","それ以外は true にする"],
  //  "引数":{"v":"判定する値"},"戻り値":"真偽値","エラー":"例外は投げない","副作用":"なし",
  //  "補足":"null は typeof が object なので先に外す"}
  function isObject(v) {
    return v !== null && typeof v === "object" && !Array.isArray(v);
  }

  // {"責務":{"pick":"結果から key の値を取る。外側に無ければ result の包みの中を見る"},
  //  "処理":["result に key があればその値を返す","無ければ result.result がオブジェクトなら、その中の key を返す","どちらも無ければ undefined を返す"],
  //  "引数":{"result":"操作の結果（包みの有無のどちらも可）","key":"取り出すキー名"},
  //  "戻り値":"値（無ければ undefined）","エラー":"例外は投げない","副作用":"なし",
  //  "補足":"配線の op は {\"result\": …} で包むことがあるため、両方を見る"}
  function pick(result, key) {
    if (!isObject(result)) { return undefined; }
    if (Object.prototype.hasOwnProperty.call(result, key)) { return result[key]; }
    if (isObject(result.result) && Object.prototype.hasOwnProperty.call(result.result, key)) {
      return result.result[key];
    }
    return undefined;
  }

  // {"責務":{"etaLine":"残り時間の推定（utility_eta_op）を一行にする"},
  //  "処理":["eta_seconds が数なら、四捨五入した秒数を出す","eta_seconds が null なら「不明」の行にする","それ以外は null を返す（呼び出し側で案内の一行に切り替える）"],
  //  "引数":{"result":"操作の結果"},"戻り値":"一行の文字列、または null","エラー":"例外は投げない","副作用":"なし",
  //  "補足":"完了の数が 0 の時は null が入る"}
  function etaLine(result) {
    var v = pick(result, "eta_seconds");
    if (typeof v === "number") { return "残り時間: 約 " + Math.round(v) + " 秒"; }
    if (v === null) { return "残り時間: 不明（完了の数が 0 のため）"; }
    return null;
  }

  // {"責務":{"charSplitLine":"文字の分割・一覧（utility_char_split_op）を一行にする"},
  //  "処理":["chars が配列なら文字数を出す","inventory が配列なら種類の数を出す","どちらも無ければ null を返す"],
  //  "引数":{"result":"操作の結果"},"戻り値":"一行の文字列、または null","エラー":"例外は投げない","副作用":"なし",
  //  "補足":"chars は 1 文字ずつの列、inventory は（文字, 回数）の列"}
  function charSplitLine(result) {
    var chars = pick(result, "chars");
    if (Array.isArray(chars)) { return "文字数: " + chars.length; }
    var inv = pick(result, "inventory");
    if (Array.isArray(inv)) { return "種類: " + inv.length + " 種類"; }
    return null;
  }

  // {"責務":{"dmsLine":"度分秒から十進度への変換（utility_dms_to_decimal_op）を一行にする"},
  //  "処理":["decimal があれば、その値を文字にして十進度の行にする","無ければ null を返す"],
  //  "引数":{"result":"操作の結果"},"戻り値":"一行の文字列、または null","エラー":"例外は投げない","副作用":"なし",
  //  "補足":"Decimal は JSON で文字になることがあるため、String で受ける"}
  function dmsLine(result) {
    var v = pick(result, "decimal");
    if (v === undefined || v === null) { return null; }
    return "十進度: " + String(v);
  }

  // {"責務":{"billDueLines":"支払い・期限の分類（utility_bill_due_op）を、区分ごとの件数の行にする"},
  //  "処理":["summary の四つの区分（overdue・this_week・next_month・later）がすべて配列なら件数を並べる","一つでも欠ければ null を返す"],
  //  "引数":{"result":"操作の結果"},"戻り値":"改行で区切った文字列、または null","エラー":"例外は投げない","副作用":"なし",
  //  "補足":"件数だけを見せ、項目の中身は JSON で確かめてもらう"}
  function billDueLines(result) {
    var s = pick(result, "summary");
    if (!isObject(s)) { return null; }
    var keys = ["overdue", "this_week", "next_month", "later"];
    for (var i = 0; i < keys.length; i++) {
      if (!Array.isArray(s[keys[i]])) { return null; }
    }
    return [
      "期限切れ: " + s.overdue.length + " 件",
      "今週: " + s.this_week.length + " 件",
      "来月: " + s.next_month.length + " 件",
      "それ以降: " + s.later.length + " 件"
    ].join("\n");
  }

  // {"責務":{"csvLines":"列の数の揃い方（utility_csv_column_consistency_op）を、判定・行数・不一致の件数の行にする"},
  //  "処理":["判定と理由が文字列でなければ null を返す","判定・行数・不一致の件数・理由を順の行にする"],
  //  "引数":{"result":"操作の結果"},"戻り値":"改行で区切った文字列、または null","エラー":"例外は投げない","副作用":"なし",
  //  "補足":"不一致の行の中身は JSON で見てもらう"}
  function csvLines(result) {
    var verdict = pick(result, "判定");
    var reason = pick(result, "理由");
    if (typeof verdict !== "string" || typeof reason !== "string") { return null; }
    var rows = pick(result, "行数");
    var mism = pick(result, "不一致");
    var lines = ["判定: " + verdict];
    if (typeof rows === "number") { lines.push("行数: " + rows); }
    if (Array.isArray(mism)) { lines.push("不一致の行: " + mism.length + " 件"); }
    lines.push("理由: " + reason);
    return lines.join("\n");
  }

  // {"責務":{"bracketLines":"括弧の対応の検査（utility_bracket_balance_op）を、判定・位置・理由の行にする"},
  //  "処理":["判定と理由が文字列でなければ null を返す","位置が数なら「N 文字目」の行を足す","判定・位置・理由の順に並べる"],
  //  "引数":{"result":"操作の結果"},"戻り値":"改行で区切った文字列、または null","エラー":"例外は投げない","副作用":"なし",
  //  "補足":"位置は 0 始まりの値なので、表示では 1 を足して何文字目かにする"}
  function bracketLines(result) {
    var verdict = pick(result, "判定");
    var reason = pick(result, "理由");
    if (typeof verdict !== "string" || typeof reason !== "string") { return null; }
    var lines = ["判定: " + verdict];
    var pos = pick(result, "位置");
    if (typeof pos === "number") { lines.push("位置: " + (pos + 1) + " 文字目"); }
    lines.push("理由: " + reason);
    return lines.join("\n");
  }

  // {"責務":{"hfFetchPlanLines":"Hugging Face の取得計画（utility_hf_fetch_plan_op）を、取得先と保存先の二行にする"},
  //  "処理":["plan が通常のオブジェクトでなければ null を返す","repo と filename が文字列なら「取得: repo / filename」の行を作る","dest_dir が文字列なら「保存先: dest_dir」の行を作る","どちらの行も作れなければ null を返す"],
  //  "引数":{"result":"操作の結果"},"戻り値":"改行で区切った文字列、または null","エラー":"例外は投げない","副作用":"なし",
  //  "補足":"結果に許可の項目は無いので、許可の行は出さない。キーが無い部分は省き、推測で埋めない"}
  function hfFetchPlanLines(result) {
    var plan = pick(result, "plan");
    if (!isObject(plan)) { return null; }
    var lines = [];
    var repo = plan.repo;
    var filename = plan.filename;
    if (typeof repo === "string" || typeof filename === "string") {
      var parts = [];
      if (typeof repo === "string") { parts.push(repo); }
      if (typeof filename === "string") { parts.push(filename); }
      lines.push("取得: " + parts.join(" / "));
    }
    if (typeof plan.dest_dir === "string") { lines.push("保存先: " + plan.dest_dir); }
    return lines.length === 0 ? null : lines.join("\n");
  }

  // {"責務":{"lifecycleActionName":"成果物の段階の結果の鍵から、操作の種類（昇格・巻き戻し・整理の計画・整理の実行）を決める"},
  //  "処理":["promoted が配列なら「昇格」を返す","restored が配列なら「巻き戻し」を返す","keep と delete が配列なら「整理の計画」を返す","deleted が配列なら「整理の実行」を返す","どれにも当たらなければ null を返す"],
  //  "引数":{"result":"操作の結果（包みの有無のどちらも可）"},"戻り値":"操作の種類の文字列、または null","エラー":"例外は投げない","副作用":"なし",
  //  "補足":"結果には操作の名前が入らないため、戻り値の鍵で推定する。鍵が無ければ推測せず null にする"}
  function lifecycleActionName(result) {
    if (Array.isArray(pick(result, "promoted"))) { return "昇格"; }
    if (Array.isArray(pick(result, "restored"))) { return "巻き戻し"; }
    if (Array.isArray(pick(result, "keep")) && Array.isArray(pick(result, "delete"))) { return "整理の計画"; }
    if (Array.isArray(pick(result, "deleted"))) { return "整理の実行"; }
    return null;
  }

  // {"責務":{"artifactLifecycleLines":"成果物の段階の操作（utility_artifact_lifecycle_op）を、操作の種類と件数の行にする"},
  //  "処理":["lifecycleActionName で操作の種類を決め、無ければ null を返す","「操作: 種類」の行を作る","件数の鍵（promoted・backed_up・restored・keep・delete・deleted）のうち、配列のものだけ「件数: N 件」の行を足す","行を改行で繋いで返す"],
  //  "引数":{"result":"操作の結果"},"戻り値":"改行で区切った文字列、または null","エラー":"例外は投げない","副作用":"なし",
  //  "補足":"件数の無い鍵は省く。protected などは表示しない"}
  function artifactLifecycleLines(result) {
    var action = lifecycleActionName(result);
    if (action === null) { return null; }
    var lines = ["操作: " + action];
    var counts = [
      ["promoted", "昇格した件数"],
      ["backed_up", "退避した件数"],
      ["restored", "復元した件数"],
      ["keep", "残す件数"],
      ["delete", "削除候補の件数"],
      ["deleted", "削除した件数"]
    ];
    for (var i = 0; i < counts.length; i++) {
      var v = pick(result, counts[i][0]);
      if (Array.isArray(v)) { lines.push(counts[i][1] + ": " + v.length + " 件"); }
    }
    return lines.join("\n");
  }

  // {"責務":{"datasetMappingLines":"Dataset Mapping の操作（utility_dataset_mapping）を、操作の種類と最初の誤りの行にする"},
  //  "処理":["鍵の形から操作の種類（検証・推薦・対応付け）を決め、どれにも当たらなければ null を返す","「操作: 種類」の行を作る","check.errors の最初の項目が文字列なら「最初の誤り: 文字列」の行を足す","行を改行で繋いで返す"],
  //  "引数":{"result":"操作の結果"},"戻り値":"改行で区切った文字列、または null","エラー":"例外は投げない","副作用":"なし",
  //  "補足":"検証は name と input_kind、推薦は presets、対応付けは missing か check で判定する。誤りが無ければ誤りの行は出さない"}
  function datasetMappingLines(result) {
    var action = null;
    if (typeof pick(result, "name") === "string" && pick(result, "input_kind") !== undefined) {
      action = "検証";
    } else if (Array.isArray(pick(result, "presets"))) {
      action = "推薦";
    } else if (Array.isArray(pick(result, "missing")) || isObject(pick(result, "check"))) {
      action = "対応付け";
    }
    if (action === null) { return null; }
    var lines = ["操作: " + action];
    var check = pick(result, "check");
    if (isObject(check) && Array.isArray(check.errors) && typeof check.errors[0] === "string") {
      lines.push("最初の誤り: " + check.errors[0]);
    }
    return lines.join("\n");
  }

  // {"責務":{"userPresetLines":"利用者の Preset の操作（utility_user_preset_op）を、操作の種類と件数・名前の行にする"},
  //  "処理":["action が list・save・load のどれでもなければ null を返す","list なら names が配列の時「保存済みの Preset: N 件」の行を作る","save なら path が文字列の時「保存先: path」の行を足す","load なら name が文字列の時「Preset 名: name」の行を足す","行を改行で繋いで返す"],
  //  "引数":{"result":"操作の結果（包みの有無のどちらも可）"},"戻り値":"改行で区切った文字列、または null","エラー":"例外は投げない","副作用":"なし",
  //  "補足":"config の中身は表示しない（JSON で確かめてもらう）。鍵が無い行は省き、推測で埋めない"}
  function userPresetLines(result) {
    var action = pick(result, "action");
    var lines;
    if (action === "list") {
      lines = ["操作: 一覧"];
      var names = pick(result, "names");
      if (Array.isArray(names)) { lines.push("保存済みの Preset: " + names.length + " 件"); }
    } else if (action === "save") {
      lines = ["操作: 保存"];
      var path = pick(result, "path");
      if (typeof path === "string") { lines.push("保存先: " + path); }
    } else if (action === "load") {
      lines = ["操作: 読込"];
      var presetName = pick(result, "name");
      if (typeof presetName === "string") { lines.push("Preset 名: " + presetName); }
    } else {
      return null;
    }
    return lines.join("\n");
  }

  // {"責務":{"configResolveLines":"設定の解決（utility_config_resolve_op）を、既定値から変えた項目の件数と名前の行にする"},
  //  "処理":["changed_keys が配列でなければ null を返す","「変えた項目: N 件」の行を作る","文字列の項目が一つ以上あれば「項目: a、b」の行を足す","行を改行で繋いで返す"],
  //  "引数":{"result":"操作の結果（包みの有無のどちらも可）"},"戻り値":"改行で区切った文字列、または null","エラー":"例外は投げない","副作用":"なし",
  //  "補足":"解決後の値（resolved）は表示しない。件数は changed_keys の長さをそのまま使う"}
  function configResolveLines(result) {
    var changed = pick(result, "changed_keys");
    if (!Array.isArray(changed)) { return null; }
    var keys = changed.filter(function (k) { return typeof k === "string"; });
    var lines = ["変えた項目: " + changed.length + " 件"];
    if (keys.length > 0) { lines.push("項目: " + keys.join("、")); }
    return lines.join("\n");
  }

  // {"責務":{"vramRecordLines":"VRAM の退避記録（utility_vram_record_op）を、確認（summarize）なら件数の行、記録（plan）なら追加の行にする"},
  //  "処理":["action が summarize なら、count と shortage_count が数の時「記録の件数」「足りなかった件数」の行を作る","action が plan なら「操作: 退避の計画を記録」の行を作り、record がオブジェクトなら「記録: 追加しました」を足す","どちらでもなければ null を返す"],
  //  "引数":{"result":"操作の結果（包みの有無のどちらも可）"},"戻り値":"改行で区切った文字列、または null","エラー":"例外は投げない","副作用":"なし",
  //  "補足":"末尾の記録（last）の中身は表示しない。足りなかった件数が 0 でも、その行は 0 件として出す"}
  function vramRecordLines(result) {
    var action = pick(result, "action");
    if (action === "summarize") {
      var count = pick(result, "count");
      var shortage = pick(result, "shortage_count");
      if (typeof count !== "number" || typeof shortage !== "number") { return null; }
      return ["操作: 記録の確認", "記録の件数: " + count + " 件", "足りなかった件数: " + shortage + " 件"].join("\n");
    }
    if (action === "plan") {
      var lines = ["操作: 退避の計画を記録"];
      if (isObject(pick(result, "record"))) { lines.push("記録: 追加しました"); }
      return lines.join("\n");
    }
    return null;
  }

  // {"責務":{"SUMMARIES":"op の名前から、その結果を一行か数行にする関数の対応表"},
  //  "補足":"ここに無い op は FALLBACK_LINE を出す。各関数は対応できない形なら null を返す"}
  var SUMMARIES = {
    utility_eta_op: etaLine,
    utility_char_split_op: charSplitLine,
    utility_dms_to_decimal_op: dmsLine,
    utility_bill_due_op: billDueLines,
    utility_csv_column_consistency_op: csvLines,
    utility_bracket_balance_op: bracketLines,
    utility_hf_fetch_plan_op: hfFetchPlanLines,
    utility_artifact_lifecycle_op: artifactLifecycleLines,
    utility_dataset_mapping: datasetMappingLines,
    utility_user_preset_op: userPresetLines,
    utility_config_resolve_op: configResolveLines,
    utility_vram_record_op: vramRecordLines
  };

  // {"責務":{"opSummaryText":"補助機能の結果を、何が分かったかの日本語の行にする"},
  //  "処理":["op が対応表に無ければ FALLBACK_LINE を返す","対応する関数で作る。作れなければ（null）FALLBACK_LINE を返す"],
  //  "引数":{"opName":"補助機能の op の名前","result":"操作の結果（オブジェクト。null や配列も可）"},
  //  "戻り値":"表示用の文字列（改行を含むことがある）",
  //  "エラー":"例外は投げない。どの入力でも文字列を返す",
  //  "副作用":"なし",
  //  "補足":"対応表に無い op は件数を出せないので、JSON を見る案内の一行にする"}
  function opSummaryText(opName, result) {
    if (!Object.prototype.hasOwnProperty.call(SUMMARIES, opName)) { return FALLBACK_LINE; }
    var text = SUMMARIES[opName](result);
    return text === null ? FALLBACK_LINE : text;
  }

  var api = { opSummaryText: opSummaryText, FALLBACK_LINE: FALLBACK_LINE };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  root.opSummaryView = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
