// チャット画面の画像生成の寸法の検査（W19）。core/cmd/mods/train/image_size_check.py の check_image_size と同じ規則と文言で、
// 幅と高さが 1 以上・最大辺以下・倍数かを確かめ、問題の説明文の一覧を返す。
// 通信や DOM に触れない純粋な関数だけを持つ。画面（app.js）と試験（tools/gui/test_chat_image_size.js）の両方から使う。
(function (root) {
  "use strict";

  var DEFAULT_MAX_SIDE = 2048; // 最大辺の既定（Python の check_image_size の既定と同じ）
  var DEFAULT_MULTIPLE_OF = 8; // 倍数の既定（Python の check_image_size の既定と同じ）

  // {"責務":"値が整数（真偽値・小数・文字列を除く）かを確かめる","処理":["数の型で、整数（Number.isInteger）かを見る","真偽値は数として扱わないので、typeof が number かで先に確かめる"],
  //  "引数":{"value":"検査する値","name":"エラー文に出す引数名"},"戻り値":"なし","副作用":"なし","エラー":"整数でない時は Error を投げる"}
  function checkInt(value, name) {
    if (typeof value !== "number" || !Number.isInteger(value)) {
      throw new Error(name + " は整数で指定してください: " + String(value));
    }
  }

  // {"責務":"一つの辺（幅または高さ）について、問題の説明文を並べる","処理":["1 未満なら 1 以上の説明だけを返して終える（他の検査は省く）","最大辺を超えていれば最大辺の説明を加える","倍数でなければ倍数の説明を加える"],
  //  "引数":{"label":"「幅」または「高さ」","size":"検査する辺の長さ","maxSide":"最大辺","multipleOf":"倍数の基準"},
  //  "戻り値":"問題の説明文の配列（問題が無ければ空）","副作用":"なし","エラー":"なし"}
  function dimensionIssues(label, size, maxSide, multipleOf) {
    if (size < 1) { return [label + "は 1 以上にしてください"]; }
    var issues = [];
    if (size > maxSide) { issues.push(label + "は " + maxSide + " 以下にしてください"); }
    if (size % multipleOf !== 0) { issues.push(label + "は " + multipleOf + " の倍数にしてください"); }
    return issues;
  }

  // {"責務":"画像の幅と高さを規則に照らして検査し、問題のある項目の日本語の説明文を返す（幅、高さの順）","処理":["幅・高さ・最大辺・倍数が整数かを確かめる","倍数と最大辺が 1 以上かを確かめる","幅、高さの順に辺ごとの説明文を集める"],
  //  "引数":{"width":"画像の幅（画素）","height":"画像の高さ（画素）","maxSide":"最大辺（省けば 2048）","multipleOf":"倍数（省けば 8）"},
  //  "戻り値":"問題の説明文の配列。問題が無ければ空の配列","副作用":"なし","エラー":"整数でない引数、または倍数・最大辺が 1 未満の時は Error を投げる（Python の TypeError・ValueError に当たる）"}
  function checkImageSize(width, height, maxSide, multipleOf) {
    var maxS = maxSide === undefined ? DEFAULT_MAX_SIDE : maxSide;
    var mult = multipleOf === undefined ? DEFAULT_MULTIPLE_OF : multipleOf;
    checkInt(width, "width");
    checkInt(height, "height");
    checkInt(maxS, "max_side");
    checkInt(mult, "multiple_of");
    // 検査の基準が 1 未満だと判定が成り立たないので、先に拒否する
    if (mult < 1) { throw new Error("multiple_of は 1 以上で指定してください: " + mult); }
    if (maxS < 1) { throw new Error("max_side は 1 以上で指定してください: " + maxS); }
    return dimensionIssues("幅", width, maxS, mult).concat(dimensionIssues("高さ", height, maxS, mult));
  }

  var api = {
    checkImageSize: checkImageSize,
    DEFAULT_MAX_SIDE: DEFAULT_MAX_SIDE,
    DEFAULT_MULTIPLE_OF: DEFAULT_MULTIPLE_OF
  };

  // 画面（ブラウザ）では window に置き、app.js から使う
  if (root) { root.OLLImageSizeCheck = api; }
  // 試験（node）から require する口
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
})(typeof window !== "undefined" ? window : null);
