// チャット画面の注釈の描画（U2904）。U2803 の配置結果を、枠と文字の描画の命令の列（純粋な関数）に変え、canvas へ描く。
// 命令の作成は通信や DOM に触れない純粋な関数で行い、canvas への描画は drawAnnotations だけが行う。
// 画面（app.js）と試験（tools/gui/test_annotation_draw.js）の両方から使う。
(function (root) {
  "use strict";

  var TEXT_PAD = 4; // 枠の左端から文字までの余白（px）
  var LINE_WIDTH = 1; // 枠の線の太さ（px）

  // {"責務":"値が有限の数かを確かめる（真偽値や文字列は数としない）","引数":{"x":"検査する値"},"戻り値":"真偽"}
  function isFiniteNumber(x) {
    return typeof x === "number" && isFinite(x);
  }

  // {"責務":"値が有限の正の数かを確かめる","引数":{"x":"検査する値"},"戻り値":"真偽"}
  function isPositiveNumber(x) {
    return isFiniteNumber(x) && x > 0;
  }

  // {"責務":"配置結果の一件の形（id・x・y・placed）を検査する。形が違えば Error を投げる","処理":["辞書であることを確かめる","id は空でない文字列、x・y は有限の数、placed は真偽値であることを確かめる"],"引数":{"p":"配置結果の一件","no":"何番目か（エラーの文言に使う）"},"戻り値":"なし","副作用":"なし","エラー":"形が違う時は Error"}
  function checkPlacement(p, no) {
    if (!p || typeof p !== "object" || Array.isArray(p)) {
      throw new Error("配置結果の " + no + " 番目は id・x・y・placed を持つ辞書にしてください");
    }
    if (typeof p.id !== "string" || p.id.trim() === "") {
      throw new Error("配置結果の " + no + " 番目の id は空でない文字列にしてください");
    }
    if (!isFiniteNumber(p.x) || !isFiniteNumber(p.y)) {
      throw new Error("配置結果の " + no + " 番目の x と y は有限の数にしてください");
    }
    if (typeof p.placed !== "boolean") {
      throw new Error("配置結果の " + no + " 番目の placed は真偽値にしてください");
    }
  }

  // {"責務":"一つの注釈の文字と枠の大きさ（w・h・text）を検査して取り出す。placed の注釈にだけ使う","処理":["labels に id の欄があることを確かめる","w・h が有限の正の数、text が文字列であることを確かめる"],"引数":{"labels":"id から {w, h, text} への辞書","id":"注釈の id"},"戻り値":"{w, h, text}","副作用":"なし","エラー":"欄が無い・形が違う時は Error"}
  function labelOf(labels, id) {
    if (!Object.prototype.hasOwnProperty.call(labels, id)) {
      throw new Error("注釈 " + id + " の文字と枠の大きさがありません");
    }
    var l = labels[id];
    if (!l || typeof l !== "object" || !isPositiveNumber(l.w) || !isPositiveNumber(l.h) || typeof l.text !== "string") {
      throw new Error("注釈 " + id + " の w・h は正の有限の数、text は文字列にしてください");
    }
    return l;
  }

  // {"責務":"U2803 の配置結果から描画の命令の列を作る。placed が true の注釈だけ枠と文字を描く","処理":["画像の幅と高さが正の有限の数かを確かめる","placements が列で、一件ずつ形を検査する","placed が true の注釈は枠（rect）と文字（text）の命令を作る。文字は枠の内側に置く","placed が false の注釈は描かず、unplaced の列に id を入れる"],"引数":{"width":"画像の幅（正の数）","height":"画像の高さ（正の数）","placements":"配置結果の列 [{id, x, y, placed}]","labels":"id から {w, h, text} への辞書（placed の注釈の枠の大きさと文字）"},"戻り値":"{commands: 命令の列 [{op:\"rect\",x,y,w,h} または {op:\"text\",x,y,text}], unplaced: 配置できなかった id の列}","副作用":"なし","エラー":"幅・高さが正でない、placements が列でない、配置結果の形が違う、labels に欠けがある時は Error"}
  function annotationCommands(width, height, placements, labels) {
    if (!isPositiveNumber(width) || !isPositiveNumber(height)) {
      throw new Error("画像の幅と高さは正の有限の数にしてください");
    }
    if (!Array.isArray(placements)) {
      throw new Error("配置結果は列で渡してください");
    }
    var dict = labels && typeof labels === "object" ? labels : {};
    var commands = [];
    var unplaced = [];
    for (var i = 0; i < placements.length; i++) {
      var p = placements[i];
      checkPlacement(p, i + 1);
      // 配置できなかった注釈は描かず、一覧用に id だけ返す
      if (!p.placed) { unplaced.push(p.id); continue; }
      var l = labelOf(dict, p.id);
      commands.push({ op: "rect", x: p.x, y: p.y, w: l.w, h: l.h });
      // 文字は枠の内側の左寄り、縦の中央に置く（drawAnnotations で baseline を middle にする）
      commands.push({ op: "text", x: p.x + TEXT_PAD, y: p.y + l.h / 2, text: l.text });
    }
    return { commands: commands, unplaced: unplaced };
  }

  // {"責務":"描画の命令の列を canvas の context に描く（枠は 1 px の線、文字は枠の内側）","処理":["context と命令の列の形を確かめる","線の太さと文字の基準線を設定する","rect は strokeRect、text は fillText で描く","知らない op は Error"],"引数":{"ctx":"canvas の 2D context","commands":"annotationCommands が返した命令の列"},"戻り値":"なし","副作用":"canvas に描く（context の lineWidth・textBaseline を変える）","エラー":"context が無い、命令の列が列でない、知らない op の時は Error"}
  function drawAnnotations(ctx, commands) {
    if (!ctx || typeof ctx.strokeRect !== "function" || typeof ctx.fillText !== "function") {
      throw new Error("描画先の canvas の 2D context が必要です");
    }
    if (!Array.isArray(commands)) {
      throw new Error("描画の命令は列で渡してください");
    }
    ctx.lineWidth = LINE_WIDTH;
    ctx.textBaseline = "middle";
    commands.forEach(function (c) {
      if (c.op === "rect") {
        ctx.strokeRect(c.x, c.y, c.w, c.h);
      } else if (c.op === "text") {
        ctx.fillText(c.text, c.x, c.y);
      } else {
        throw new Error("知らない描画の命令です: " + String(c && c.op));
      }
    });
  }

  var api = {
    annotationCommands: annotationCommands,
    drawAnnotations: drawAnnotations
  };

  // 画面（ブラウザ）では window に置き、app.js から使う
  if (root) { root.OLLAnnotationDraw = api; }
  // 試験（node）から require する口
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
})(typeof window !== "undefined" ? window : null);
