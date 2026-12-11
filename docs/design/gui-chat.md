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

## GUI の評価機（U392）

画面が仕様を満たすかを、規則ごとの合否で JSON に出す評価機です。自己レビュー（U391）が「画面の欠陥」を探すのに対し、評価機は「決めた規則を満たすか」を確かめます。

- `tools/gui/evaluate.js` が、画面（URL・ポート番号は `self_review.js` と同じ解釈）を Playwright の Chromium で幅 390px で開き、四つの規則を評価します。
- 標準出力に `{"pass": 真偽, "rules": [{"name","status","reason"}]}` の JSON を一つ出します。`status` は `pass`・`fail`・`unknown` のいずれかです。
- 終了コードは、`pass` が真なら 0、偽なら 1 です。実行そのものが失敗した時は 2 です（`self_review.js` と同じ）。

### 規則の一覧

| name | 規則 | 合格（pass） | 不合格（fail） | 未確認（unknown） |
|---|---|---|---|---|
| `controls_exist` | 入力欄と送信ボタンがある | 両方ある | どちらか無い | なし |
| `round_trip` | 入力して送信すると、応答欄に返答が出る | 返答の文字が出る | 応答はあったが返答が出ない・HTTP 5xx や 401 など | 送れない・応答が無い・`/package` が無い（404・405・501） |
| `contrast_aa` | 文字の色のコントラストが WCAG AA（4.5:1）を満たす | axe-core の `color-contrast` で違反が無い | 違反が一つ以上ある | 背景色を機械的に判定できない文字が残る・検査できる文字が無い |
| `no_horizontal_scroll` | 幅 390px で横スクロールが出ない | 文書の幅が表示幅以内 | 文書の幅が表示幅を超える | なし |

`round_trip` は、送信後に `POST /package` の応答を待ち、応答欄（`.msg.bot`）の文字を読みます。`contrast_aa` と `no_horizontal_scroll` は、送信後の画面で測ります（発言が増えた後の状態も対象にするため）。

### 未確認（unknown）の扱い

- **未確認は合格ではありません。** 全規則が `pass` の時だけ `pass` が真になります。`fail` が一つでもあれば偽です。`unknown` が一つでもあれば偽です（未確認を合格扱いにしません）。規則が一つも無い時も偽です。
- **サーバーが無い環境では不合格にしません。** `/package` の応答が無い時や、404・405・501 の時は、`round_trip` を `unknown` にして理由に「応答なし」または「サーバーに /package が無い」と書きます。この時、他の規則が通っていても全体は偽で、終了コードは 1 になります。サーバーを起動して見直すと、`unknown` が `pass` に変わります。
- **理由は必ず書きます。** 各規則の `reason` に、合否の根拠（件数・HTTP の状態など）を日本語で入れます。

### 判定と実行の分離

規則の判定は、DOM 相当の値（入力欄の有無、HTTP の状態、返答の文字、axe のノード数、幅の測定値）を受け取る関数として切り出しています（`ruleControlsExist`・`ruleRoundTrip`・`ruleContrast`・`ruleNoHorizontalScroll`・`summarize`）。ブラウザを使わずに判定を試験できます。

### 仕様と試験の対応

試験は `cd tools/gui && node --test test_evaluate.js` で動かします。ブラウザを使う試験は、`test_self_review.js` と同じく一時的な静的サーバーで `gui/chat` を配って行います（`/package` の代わりの応答も一時サーバーで作ります）。

| 仕様 | 試験 |
|---|---|
| 入力欄と送信ボタンの有無で合否が決まる | 規則 (a) の試験 |
| 送れない・応答が無い・`/package` が無い時は未確認 | 規則 (b) の試験（未確認） |
| 返答が出れば pass、出なければ fail | 規則 (b) の試験（合否） |
| 違反は fail、判定できない文字は unknown | 規則 (c) の試験 |
| 幅を超える文書は fail | 規則 (d) の試験 |
| 全規則 pass の時だけ合格 | `summarize` の試験 |
| サーバーが無い時は往復が未確認で、終了コードは 1 | 評価の試験（サーバー無し） |
| `/package` が応答すれば往復は pass | 評価の試験（API あり） |
| 薄い文字と横に広い画面は fail | 評価の試験（壊れた画面） |

## 残っていること

- 評価機（U392）は実装済み。デザインの改善（U393）は、作業表に登録済みで未実装。自己レビューは、サーバー経由の配信（`/static/` の取得）での検査を CI に組み込むところが未実装。
- 認証付きの配信で使うトークンの入力欄は未実装。

## 資源の表示（U401）

チャット画面に、応答の速さと、この PC の空き資源（RAM・VRAM）を表示します。足りない時は、小さいモデルへの切り替えを利用者が選べます。自動では切り替えません。

- **応答の速さ**: `POST /package` の `text` の応答に、既存のキーを変えずに `elapsed_seconds`（生成の秒数）、`tokens`、`tokens_per_second` を足します。語彙がバイトのため、`tokens` は返答の UTF-8 のバイト数（概算）です。画面は応答のたびに表示します。
- **資源の取得**: `GET /resources` が `hardware.detect()` の結果を返します。キーは `ram_free_bytes`・`vram_free_bytes`・`cores`・`alternatives`（`id` と `purpose`）です。取れない値（GPU なしを含む）は `null` で、画面は「不明」と出します。
- **認証**: `POST` の認証は変えません。`GET /resources` は画面の表示用なので認証なしで、接続元がループバックの時だけ答えます（それ以外は 403）。
- **切り替えの案内**: 空き RAM か空き VRAM が 2 GiB 未満の時、`hardware.alternatives` の候補をボタンで出します。押すと、モデルの欄に候補の id を入れるだけです。

| 仕様 | 試験 |
|---|---|
| GET /resources が JSON と必須のキーを返す | `test_resources_returns_json_with_keys` |
| 資源が取れない時は null | `test_resources_null_when_unavailable` |
| 検出が失敗しても null で返す | `test_resources_null_when_detect_fails` |
| 少ない時も候補の形を保つ | `test_resources_lists_small_alternatives_when_low` |
| text の応答に tokens_per_second がある | `test_package_text_has_tokens_per_second` |
| POST は従来の認証のまま | `test_post_still_needs_token`（`test_serve_resources.py`） |

残り: トークン数はバイト数の概算で、実トークナイザーの数ではありません。

## 要件（追加）

- **学習の GUI**: 学習・評価・成果物の管理を GUI からも行えること。CLI と同じ操作を持ち、結果は同じ形式で保存する。
- **チャットの機能**: 会話履歴、モデルの切り替え、応答の停止と再生成、Markdown と コードの表示、画像の送信と画像の生成（txt2img の経路）。
- **資源の設定**: 応答を待つ間は CPU を専有しない（優先度を下げる）、または使い切って速く応答する、を選べる。他の作業が GPU を使う時は、VRAM と RAM から一時退避する。これらを設定で選べる。
