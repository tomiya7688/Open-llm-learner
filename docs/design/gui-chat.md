# 内製チャット画面と GUI の検査

> 目的: 学習したモデルを、このアプリ内のチャット画面から使えるようにし、その画面を自己レビューと評価機で検査する。
> 状態: 設計中
> 最終確認日: 2026-12-11

## 要約

- チャット画面は、このリポジトリに内製する。外部のアプリに頼らない。
- 画面は、ループバックの HTTP で配信し、会話モデルのパッケージ（POST /package の text）を呼んで返答を表示する。
- GUI の検査は二段で行う。自己レビュー（スクリーンショット・a11y・コンソールエラー）と、規則による評価機（合否を JSON で出す）。
- デザインは、色・余白・文字をトークンにまとめ、評価機の規則を満たす形にする。

## 実装の要点（U390）

### 配信の範囲

- `serve_main.py` の `with_gui` が、GET `/`（`gui/chat/index.html`）と GET `/static/<file>` を足します。`build_server` が常に包むため、ループバックでも外部バインドでも同じです。
- 配信するのは `gui/chat/` の直下の通常ファイルだけです。`/` や `..`・NUL・先頭が `.` の名前を含むパスは 404 にします（`gui_file`）。実パスが `gui/chat/` の直下でない場合も 404 です。
- Content-Type は拡張子で付けます（html・js・css）。画面の配信に認証は要りません。POST は従来どおり `OLL_SERVE_TOKEN` の Bearer が必要です。

### 画面の構成

- `gui/chat/index.html`・`app.js`・`style.css` の三つで、外部のライブラリは使いません。
- 入力欄、送信ボタン、会話の表示、モデルの場所の入力（既定は空）があります。モデルの場所は表示用で、配信するパッケージは起動時の `--model-dir` で決まるため、要求には含めません。

### API の呼び出し

- 送信すると `POST /package` に `{"kind":"text","text":"入力"}` を送り、応答の `text` を会話に表示します。発言は `textContent` で入れ、HTML として解釈しません。
- 認証が要る配信では、画面からの POST は 401 になります（トークンの入力欄は未実装）。

### 自己レビュー（U391）

- `tools/gui/self_review.js` が、画面の URL（ポート番号だけ渡すと `http://127.0.0.1:<port>/`）を Playwright の Chromium で開き、幅 390px と 1280px で検査します。
- スクリーンショットは `deviceScaleFactor` を 1 にして `tools/gui/out/` に保存します（自己確認用で、Git には入れません）。
- axe-core（`tools/gui/package.json` で導入）で a11y を検査し、`console` のエラーと `pageerror` も集めます。
- 標準出力に `viewports`・`axe_violations`（id・impact・nodes）・`console_errors`・`screenshots` の JSON を出し、違反かエラーがあれば終了コード 1、無ければ 0 です。
- 試験は `node --test tools/gui/test_self_review.js` で動かします。

### 仕様と試験の対応

| 仕様 | 試験 |
|---|---|
| GET / が HTML を返す | `test_root_returns_html` |
| CSS・JS を正しい型で返す | `test_static_css_and_js` |
| パスの脱出は 404 | `test_path_escape_is_404` |
| 存在しないファイルは 404 | `test_missing_file_is_404` |
| POST は従来の認証のまま | `test_post_still_needs_token` |
| 自己レビューの終了コードと JSON の形 | `test_self_review.js` の「終了コードと JSON の形」 |
| ラベルの無い input を axe が検出する | `test_self_review.js` の「ラベルの無い input を axe が検出する」 |

## 残っていること

- 評価機（U392）、デザインの改善（U393）は、作業表に登録済みで未実装。自己レビューは、サーバー経由の配信（`/static/` の取得）での検査を CI に組み込むところが未実装。
- 認証付きの配信で使うトークンの入力欄は未実装。

## 要件（追加）

- **学習の GUI**: 学習・評価・成果物の管理を GUI からも行えること。CLI と同じ操作を持ち、結果は同じ形式で保存する。
- **チャットの機能**: 会話履歴、モデルの切り替え、応答の停止と再生成、Markdown と コードの表示、画像の送信と画像の生成（txt2img の経路）。
- **資源の設定**: 応答を待つ間は CPU を専有しない（優先度を下げる）、または使い切って速く応答する、を選べる。他の作業が GPU を使う時は、VRAM と RAM から一時退避する。これらを設定で選べる。
