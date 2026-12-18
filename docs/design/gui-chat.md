# 内製チャット画面と GUI の検査

> 目的: 学習したモデルを、このアプリ内のチャット画面から使えるようにし、その画面を自己レビューと評価機で検査する。
> 状態: 設計中
> 最終確認日: 2026-12-11

## 要約

- チャット画面は、このリポジトリに内製する。外部のアプリに頼らない。
- 学習画面は進捗を一行ずつ表示し（U478）、停止ボタンで学習を止めてチェックポイントから再開でき（U482）、成果物の種類と大きさを表示します（U483）。自己レビューで検査済みです（U484）。配信は起動引数で複数の成果物を受ける（U475）。
- 学習画面は、環境の確認・用途の選択・学習の開始を一画面で上から順に通し（U540）、待機中だけ学習する常駐監視を画面から開始・停止して状態を表示し（U541）、失敗の符号ごとの日本語の対処文を出します（U542）。
- 内製チャットに資源の設定欄（U488）を足し、配信の capabilities が `resource_modes`（GET /resources と同じ内容）を返すようにしました（U490）。設定欄の値は送らず、起動時の JSON として表示します。学習画面は、接続が切れた時に学習を一度だけ止めます（U489）。入力検査は node --test で確かめます（U491）。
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
- 認証が要る配信では、画面からの POST は 401 になります。その時は「トークン」の入力欄を出します（U451）。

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

- `tools/gui/evaluate.js` が、画面（URL・ポート番号は `self_review.js` と同じ解釈）を Playwright の Chromium で幅 390px で開き、十三の規則を評価します。
- 標準出力に `{"pass": 真偽, "rules": [{"name","status","reason"}]}` の JSON を一つ出します。`status` は `pass`・`fail`・`unknown` のいずれかです。
- 終了コードは、`pass` が真なら 0、偽なら 1 です。実行そのものが失敗した時は 2 です（`self_review.js` と同じ）。

### 規則の一覧

| name | 規則 | 合格（pass） | 不合格（fail） | 未確認（unknown） |
|---|---|---|---|---|
| `controls_exist` | 入力欄と送信ボタンがある | 両方ある | どちらか無い | なし |
| `round_trip` | 入力して送信すると、応答欄に返答が出る | 返答の文字が出る | 応答はあったが返答が出ない・HTTP 5xx や 401 など | 送れない・応答が無い・`/package` が無い（404・405・501） |
| `contrast_aa` | 文字の色のコントラストが WCAG AA（4.5:1）を満たす | axe-core の `color-contrast` で違反が無い | 違反が一つ以上ある | 背景色を機械的に判定できない文字が残る・検査できる文字が無い |
| `no_horizontal_scroll` | 幅 390px で横スクロールが出ない | 文書の幅が表示幅以内 | 文書の幅が表示幅を超える | なし |
| `history` | 送った発言が、再読込の後も表示される（U453） | 再読込の後に発言が出る | 再読込の後に出ない | 送れない・localStorage が使えない |
| `regenerate` | 返答の後の「再生成」で同じ発言を送り直し、返答が出る（U453） | 2xx の応答と新しい返答 | 返答が出ない・ボタンが無い・HTTP 4xx・5xx など | 返答が無い（試せない）・`/package` が無い（404・405・501） |
| `stop` | 送信中の「停止」で送信が止まり、停止した旨が出る（U453） | 停止した旨が出る | ボタンが無い・送信が止まらない・停止した旨が出ない | 送信中の表示が出ない・押せない・押す前に応答が終わった・応答が失敗した |
| `image_send` | 画像を送ると、画像の説明が返答欄に出る（U453） | 「画像の説明」が返答欄に出る | 出ない・HTTP 4xx・5xx など | 画像の機能が画面に出ていない・応答が無い・`/package` が無い |
| `image_generate` | 「画像を生成」で、指示文と画像が返答欄に出る（U529） | 「画像の指示文」と canvas が返答欄に出る | 出ない・HTTP 4xx・5xx など | 画像生成の機能が画面に出ていない・応答が無い・`/package` が無い |
| `markdown` | Markdown を描画し、HTML をエスケープする（U529） | 見本の文で強調（strong）とコード（code）に変換され、script タグが残らない | 変換されない・script タグが残る | 描画関数 `window.OllMarkdown.render` が無い |
| `clear_history` | 「履歴を消す」で、画面と再読込の後の履歴が空になる（U529） | どちらも 0 件 | ボタンが無い・どちらかに発言が残る | 送れない・消す前に発言が無い |
| `token_prompt` | 401 の時だけ、トークンの入力欄が出る（U529） | 起動時は隠れ、発言の送信が 401 の後に見える | 欄が無い・401 の前から見える・401 の後も出ない | 送れない |
| `model_switch` | モデルが 2 件以上の時だけ選択欄が出て、選んだ model を送る（U529） | 1 件で隠れ、2 件で出て、選んだ model が要求に付く | 欄が無い・出方が違う・model が付かない | 送れない |

評価機の入力欄と送信ボタンは `#form` の中に限ります（トークン欄の送信ボタンを数えないため）。

`image_generate`・`token_prompt`・`model_switch` は、画面を作り直さず、新しいページで `/package` を偽装（capabilities の models・発言の 401）して試します。`clear_history` は画面を空にするため、色と幅を測った後の最後に試します。`history`・`regenerate`・`stop`・`image_send` は、送信の結果に続けて試します。`history` は同じ文脈の別のページを開いて発言を読みます（localStorage を共有するため）。`image_send` は、画像を送るボタンが見えている時だけ 1×1 の PNG を送ります（見えなければ未確認）。`stop` は送信中の「停止」が見えた時だけ押します（応答が速い配信では未確認になります）。

`round_trip` は、送信後に `POST /package` の応答を待ち、応答欄（`.msg.bot`）の文字を読みます。`contrast_aa` と `no_horizontal_scroll` は、送信後の画面で測ります（発言が増えた後の状態も対象にするため）。

### 未確認（unknown）の扱い

- **判定できない時は unknown にします（U453）。** 送信の往復が無い・画像の機能が無い・返答が無い・送信中の表示が出ない、といった時は、不合格にせず `unknown` にします。ただし、ボタンが画面に無いのは欠けているので `fail` です。
- **未確認は合格ではありません。** 全規則が `pass` の時だけ `pass` が真になります。`fail` が一つでもあれば偽です。`unknown` が一つでもあれば偽です（未確認を合格扱いにしません）。規則が一つも無い時も偽です。
- **サーバーが無い環境では不合格にしません。** `/package` の応答が無い時や、404・405・501 の時は、`round_trip` を `unknown` にして理由に「応答なし」または「サーバーに /package が無い」と書きます。この時、他の規則が通っていても全体は偽で、終了コードは 1 になります。サーバーを起動して見直すと、`unknown` が `pass` に変わります。
- **理由は必ず書きます。** 各規則の `reason` に、合否の根拠（件数・HTTP の状態など）を日本語で入れます。

### 判定と実行の分離

規則の判定は、DOM 相当の値（入力欄の有無、HTTP の状態、返答の文字、axe のノード数、幅の測定値、履歴・停止・再生成・画像の観測値）を受け取る関数として切り出しています（`ruleControlsExist`・`ruleRoundTrip`・`ruleContrast`・`ruleNoHorizontalScroll`・`ruleHistory`・`ruleStop`・`ruleRegenerate`・`ruleImageSend`・`summarize`）。ブラウザを使わずに判定を試験できます。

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
| 再読込の後に発言が出れば pass、保存できなければ unknown | 規則 (e) の試験（`ruleHistory`） |
| 停止した旨が出れば pass、停止ボタンが無ければ fail、判定できなければ unknown | 規則 (f) の試験（`ruleStop`） |
| 返答が無ければ unknown、新しい返答で pass | 規則 (g) の試験（`ruleRegenerate`） |
| 画像の説明が出れば pass、機能が無ければ unknown | 規則 (h) の試験（`ruleImageSend`） |
| 再生成・履歴は API ありで pass、画像と停止は API なしで unknown | 評価の試験（API あり・サーバー無し） |

## 残っていること

- 評価機（U392）・デザインの改善（U393）・チャットの機能（U394）・画像（U395）は実装済み。自己レビューと評価機の試験は、CI の `gui` ジョブ（`.github/workflows/ci.yml`。Node 20・axe-core・Playwright の Chromium を入れ、`tools/gui` の `node --test test_*.js` を実行）で走ります（U535）。サーバー経由の配信（`/static/` の取得）での検査は U733 で足しました。

実装状況（U733）: `core/cmd/mods/train/test_serve_static.py`（9 件）が、ループバックの一時サーバーで `/static/` の応答を確かめます。拡張子ごとの `Content-Type`（css・js・html）、本文がファイルと一致し `Content-Length` が合うこと、クエリ・フラグメントの無視、存在しないパスの 404（JSON）、`..`・符号化した `..`・区切り・バックスラッシュ・隠しファイル・NUL・他の画面（`/learn`・`/agent`）経由の脱出の 404、画面の外を指すシンボリックリンクの拒否です。ヘッダは `X-Content-Type-Options: nosniff` を常に付け、Cookie・認証要求・長期のキャッシュ指示（`max-age`・`immutable`）を出さないことを確かめます。`Cache-Control` は付けていません。配信の実装（`gui_file`・`with_gui`）は変えていません。

## デザインの改善（U393）

色・余白・文字・角を、`gui/chat/style.css` の先頭の CSS 変数（トークン）にまとめました。個々の規則は値を直接書かず、トークンを参照します。

- **色**: `--color-bg`・`--color-surface`・`--color-text`・`--color-muted`・`--color-line`・`--color-user`・`--color-accent`・`--color-code-bg`・`--color-focus`。文字と背景の組は WCAG AA（4.5:1）以上です（本文は約 15:1、補助の文字は約 7:1、主ボタンの白文字は約 6:1）。
- **余白・角・文字**: `--space-1`〜`--space-4`（4・8・12・16px）、`--radius`・`--radius-sm`、`--font-body`・`--font-mono`、`--font-size`・`--font-size-sm`・`--font-size-title`、`--line-height`。
- **幅 390px**: 入力の行とボタンの列は折り返し（`flex-wrap`）、長い語は `overflow-wrap: anywhere`、コードは `pre` の中だけ横にスクロールします。資源の表示は、右下に固定せず本文の下に置きます（画面に重ならないため）。
- **操作**: キーボードのフォーカスは太い輪郭（`:focus-visible`）で見せます。副ボタン（`.secondary`）は枠だけのボタンで、主ボタン（送信）と区別します。
- **評価**: 評価機の四規則と自己レビュー（axe・コンソール）が、幅 390px と 1280px で通ることを確かめます。

## チャットの機能（U394）

`gui/chat/app.js` に、チャットで普通に使う機能を足しました。外部のライブラリは使わず、通信は同じ origin の `/package`（と `/resources`）だけです。

- **会話履歴**: 発言を `localStorage`（キー `oll.chat.history.v1`）に保存し、再読込で再表示します。保存は最新の 50 件まで（古いものから捨てる）、一つの発言は 8000 文字までです。壊れた値や `localStorage` が使えない時は、空の履歴で続けます。「履歴を消す」で全部消えます。
- **会話の名前（W34）**: 「会話の名前」欄で名前を変えられます。前後の空白を除き、空や 60 文字を超える名前は拒否して保存しません。名前は履歴と分け、キー `oll.chat.title.v1` に保存します（履歴の形を変えないため）。試験は `tools/gui/test_chat_title.js` です。
- **モデルの切り替え**: 起動時に `POST /package` へ `{"kind":"capabilities"}` を送り、応答の `models` が 2 件以上の時だけ選択欄を出します。持たない時は欄ごと隠します（現在の配信は成果物を一つだけ持つため、通常は出ません）。選んだ時は、送る要求（text・画像）すべてに `model` を足します（U452）。
- **停止と再生成**: 送信中は「停止」が出て、`AbortController` で `fetch` を中止します（クライアントの切断を配信側が見つけると、配信側の生成も止めます（U530。`serve_common.client_gone`）。`/ops/stop` は学習の停止で、挙動は変えません）。「再生成」は最後の返答を外し、最後の利用者の発言を送り直します。
- **Markdown とコード**: `gui/chat/markdown.js`（外部のライブラリなし）が、返答を安全な HTML にします。対応は見出し（`#`〜`###`）・箇条書き・番号つき・コードブロック・インラインコード・太字・斜体・段落です。本文は先にすべてエスケープし、許可したタグ（h3〜h5・p・br・ul・ol・li・pre・code・strong・em）だけを足します。リンクと画像の記法は解釈しません。コードブロックの言語名は英数字と `+`・`-`・`_` だけを `class` に使います。利用者の発言は `textContent` で入れます。
- **配信側の追加**: `serve_package.py` に `kind: "capabilities"` を足しました（`capabilities` 関数）。画像生成・画像説明が使えるか、画像説明の `channels`、パッチの大きさ、モデルの一覧を返します。

| 仕様 | 試験 |
|---|---|
| HTML はエスケープされる | `test_markdown.js` の「HTML はエスケープされ…」・「属性の引用符も…」 |
| コード・見出し・リスト・強調の変換 | `test_markdown.js` の「コードブロックの中身も…」・「見出し・箇条書き…」 |
| 閉じていないコードブロック・リンクの非解釈 | `test_markdown.js` の該当の試験 |
| capabilities が画像の機能を返す・無い時は false | `test_serve_package.py` の `test_capabilities_lists_image_roles`・`test_capabilities_hides_missing_roles` |
| 履歴の保存・再読込・停止・再生成・消去 | ブラウザでの手動確認（下記の残り） |

## チャットの画像（U395）

- **画像の送信**: 「画像を送る」で画像ファイル（10 MB 以下）を選ぶと、32×32 に縮小し（透明部分は白）、`channels` が 3 なら RGB の三次元、1 なら濃淡の二次元の画素にして、`POST /package` に `{"kind":"image_describe","pixels":...}` を送ります。送った画像は、利用者の発言の下に `img`（ファイルの blob URL）で表示します。大きさは `.msg img` の CSS（`max-width: 100%`）で画面幅に収めます。応答の `text` を「画像の説明: …」として表示します。既定の 32×32 は、パッチ（4）の倍数で、本文の上限（64 KiB）に収まる大きさです。成果物に `image_size` があれば、その大きさに縮小します（U454）。
- **画像の生成**: 入力欄の文を「画像を生成」で送ります。`{"kind":"image_generate","text":...}` で、会話モデルが指示文を書き、その文で txt2img の経路が画像を作ります（既存の `image_generate`）。応答の `prompt` を「画像の指示文: …」で表示し、`pgm`（P2・P3 の文字列）を `canvas` に描きます。保存先は画面から指定しません。
- **使えない時**: capabilities で使えない機能のボタンは隠し、理由を一行出します（例: 「画像の機能は使えません: モデルのパッケージに画像の役割がありません。」）。capabilities が取れない配信（N-gram・神経の配信など）も同じです。
- **履歴と再生成**: 画像の発言は文だけを履歴に保存します（画像そのものは保存しないため、再読込の後は送った画像の表示は消え、文だけが残ります）。画像の生成は再読込の後も再生成できます。画像の送信の再生成は、そのページで送った画素が残っている間だけです。
- **評価**: 画像の機能が使える配信と使えない配信の両方で、評価機の四規則と自己レビューが通ることを確かめました。

## 未確定の点（U393〜U395）

- 複数の成果物を切り替える配信（`models` が 2 件以上）は、サーバー側が U452 で対応しました（`POST /package` が `model` を受け、一覧の名前で選びます。詳細は `model-package.md` の §13）。起動の引数（`serve_main`）は U475 で複数に対応し、`--model-dir` を繰り返せます（`--kind package` のみ）。
- 履歴・停止・再生成・画像の画面操作は、`tools/gui/test_chat_flow.js`（U909、5 件）で自動に確かめます。送信と履歴の復元・消去、停止ボタン、再生成、画像の送信（説明の表示）、画像の生成（canvas の表示）を、実際のボタン操作で試験します。画像の送信では、「（画像を送りました: ファイル名）」の発言の下に送った画像を `img` で表示し、続けて説明の文が出ます（U910）。評価機の規則に足す案は残っています。
- 画像の送信の大きさは、成果物に `image_size` があればそれに合わせ、無ければ 32×32 のままです（U454）。img2txt は U476 から、学習の画像が同じ大きさの正方形の時に `image_size` を書きます。書かれていない従来の成果物では 32×32 のままです。
- 認証付きの配信では、トークンを入れるまで画面の POST（capabilities を含む）は 401 になり、画像とモデルの機能は隠れます（U451）。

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

実装(U555): 成果物の `tokenizer.json` で数える関数 `chat_tokens.count_tokens`（`core/cmd/mods/train/chat_tokens.py`）を足しました。数えられた時は `token_source` が `tokenizer`、読めない・符号化できない時は UTF-8 のバイト数の概算にして `fallback` を返します。画面（`gui/chat/app.js`）は応答の `tokens` を状態欄に出し、`token_source` が `tokenizer` でない時（従来の応答を含む）は「（概算・トークナイザー未使用）」と付けます。試験は `test_chat_tokens.py`（`test_real_count_with_merges`・`test_fallback_without_file`・`test_fallback_on_broken_json_and_unknown_char`）と `tools/gui/test_chat_tokens.js` です。

接続(U580): 配信（`serve_package.py` の `_add_speed`）が `chat_tokens.count_tokens` を呼び、text の応答に `token_source` を足します。会話モデルの成果物に `tokenizer.json` があれば `tokens` は実測（`tokenizer`）で、画面は「概算」を出しません。無い成果物（バイト語彙）は従来どおりバイト数の概算（`fallback`）で、「概算」と出ます。試験は `test_serve_package_ids_stream.py` の `test_plain_response_tokens_are_measured` です。

## 要件（追加）

- **学習の GUI**: 学習・評価・成果物の管理を GUI からも行えること。CLI と同じ操作を持ち、結果は同じ形式で保存する。
- **チャットの機能**: 会話履歴、モデルの切り替え、応答の停止と再生成、Markdown と コードの表示、画像の送信と画像の生成（txt2img の経路）。
- **資源の設定**: 応答を待つ間は CPU を専有しない（優先度を下げる）、または使い切って速く応答する、を選べる。他の作業が GPU を使う時は、VRAM と RAM から一時退避する。これらを設定で選べる。

## 認証付き配信のトークン入力欄（U451）

認証が要る配信（`OLL_SERVE_TOKEN` を設定した配信）で、画面からの POST が 401 を返した時に、「トークン」の入力欄を出します。

- **出す時**: `POST /package` が 401 を返した時だけ出します（起動時の capabilities が 401 の時も含みます）。認証が要らない配信では出ません。
- **保存しない**: トークンは `gui/chat/app.js` の変数（メモリ）だけに置きます。`localStorage`・`sessionStorage`・Cookie には入れず、入力欄の値も送ったら空にします。ページを再読込すると消えるため、再読込の後は入力欄がまた出ます。
- **使い方**: 入力して「使う」を押すと、そのタブの中で `Authorization: Bearer <トークン>` を付けて送ります。機能の取得（capabilities）をやり直すので、モデルの切り替えと画像の機能も使えるようになります。
- **表示**: 入力欄は `type="password"` で、「保存されません。ページを閉じると消えます。」と書きます。

| 仕様 | 試験 |
|---|---|
| 401 の時に入力欄が出る | `tools/gui/test_chat_app.js` の「U451: 401 の時にトークンの入力欄が出て…」 |
| 入れた後の要求は Bearer で送られ、入力欄は空になる | 同上 |
| トークンは localStorage に入らず、再読込で入力欄がまた出る | 同上 |
| 401 でない時は入力欄が出ない | 「U451: 401 でないなら入力欄は出ない」 |

## 画像の大きさを学習時に合わせる（U454）

`POST /package` の `capabilities` は、画像説明の成果物の `config.json` に `image_size`（一辺の画素数の整数）があれば、それを `image_size` として返します。無い時は省きます。

- **検査**: 整数で、0 より大きく 256 以下、`image_patch` の倍数の時だけ使います（`serve_package._image_size`）。それ以外は省いたものとして扱います。
- **画面**: `image_size` が上の条件を満たす時はその一辺に縮小し、無い時と不正な時は既定の 32×32 のままです（`sideOf`）。
- **書込み（U476）**: img2txt の学習は、画像がすべて同じ大きさの正方形の時に `image_size` を書きます（揃わない時は書きません）。書かれていない従来の成果物では省かれ、画面は 32×32 のままです。

| 仕様 | 試験 |
|---|---|
| image_size が無ければ capabilities に出さない | `test_serve_package.py` の `test_capabilities_omits_image_size_without_value` |
| 学習が書いた image_size を返す | `test_capabilities_returns_trained_image_size`、`test_img2txt_image_size.py` |
| 成果物の image_size を返す | `test_capabilities_returns_artifact_image_size` |
| 整数・範囲・patch の倍数だけを使う | `test_image_size_accepts_only_valid_values` |
| 送る画素の一辺が image_size に合う（無い時と不正な時は 32） | `tools/gui/test_chat_app.js` の「U454」の三件 |

## 画像の生成の再生成（U455）

画像の生成の指示文（利用者が入力欄に書いた文）は、`kind: "gen"` の利用者の発言として履歴（`localStorage`）に残ります。再読込の後も「再生成」は、その指示文で `image_generate` を送り直します。画像そのものは履歴に保存しません。

| 仕様 | 試験 |
|---|---|
| 指示文が履歴に kind:gen で残る | `tools/gui/test_chat_app.js` の「U455: 画像の生成の指示文が履歴に残り…」 |
| 再読込の後の再生成が同じ指示文を送る | 同上 |

## 学習画面（U397）

学習・評価・成果物の管理を GUI から行います。CLI と同じ op（`trainer.OPS`）を呼ぶため、操作も保存形式（`out_dir` の成果物）も同じです。

### 配信と入口

- `gui/learn/`（`index.html`・`app.js`・`style.css`、外部ライブラリなし）を、`serve_main.py` の `gui_file` が GET `/learn/` と GET `/learn/static/<file>` で配ります。chat と同じく直下の通常ファイルだけで、`..`・サブフォルダは 404 です。
- 薄い入口として `with_ops` が POST `/ops/<名前>` を足します。呼べるのは許可リスト `LEARN_OPS`（`train`・`evaluate`・`package_describe`）だけで、他は 404 です。本文は 1 MiB 以下の JSON の辞書で、違えば 400 です。
- 応答は `{"result": op の戻り値, "events": 標準出力の EVENT 行}` です（`stream` を付けない時。従来どおり）。入力の誤り（`InputError`）は 400、その他の失敗は 500 と理由を返します。認証は既存の `with_auth` が外側で行い、トークンを設定した配信では Bearer が要ります（画面は 401 でトークン欄を出し、値はメモリだけに置いて保存しません）。

### 操作の範囲

- 学習（`train`）: dataset・out_dir・arch・steps・batch_size・lr・seed・valid_fraction・d_model・n_layer・n_head・context・device・precision。それ以外の設定は `trainer.DEFAULTS` のままです。
- 評価（`evaluate`）: model_dir・dataset・device。
- 成果物の一覧: このブラウザで学習した `out_dir` の文字列だけを localStorage に覚え、「評価に使う」「一覧から外す」ができます（ファイルは消しません）。

### 学習の進捗の逐次表示（U478）

- 本文に `"stream": true` を付けると、`/ops/<名前>` は NDJSON（`application/x-ndjson`）で返します。標準出力の `EVENT: ` 行を一つずつ `{"event": {...}}` の行で流し、最後に `{"done": true, "result": ...}` の行を書きます。`stream` は op には渡しません。`stream` が真偽値でなければ 400 です。
- 最初の EVENT か完了まで見出しを送らないため、入力の誤りは従来どおり 400（通常の JSON）です。流し始めた後の失敗は `{"error": "..."}` の行で知らせます。接続が切れても学習は続けます（中断は次の「学習の中断」の停止要求で行います）。
- 画面は学習のときだけ `stream: true` を送り、進捗の欄（`#train-progress`）に一行ずつ足します（評価は従来のまとめて返す応答）。認証・許可リスト（`train`・`evaluate`・`package_describe`）は従来どおりです。
- 実装: `serve_main.py` の `LineSink`・`parse_event_line`・`_ops_stream`、`app.js` の `readStream`。

### 学習の中断（U482）

- 停止ボタン（`#train-stop`）は学習中だけ使えます。押すと `POST /ops/stop`（本文 `{"out_dir": "..."}`）を送り、応答は `{"accepted": true|false}` です。認証は他の `/ops/` と同じです。
- `trainer.train` は実行中の `out_dir`（絶対パス）を登録簿 `ACTIVE_RUNS` に入れ、毎反復の終わりに停止の印を確かめます。印があれば（最終反復を除く）直近のチェックポイントを保存し、`{"stopped": true, "stopped_at_step": N, "checkpoint": ...}` を返して正常に終えます。成果物（`model.pt`）は作りません。
- 停止要求が効くのは、その `out_dir` で実行中の学習だけです。実行中でなければ `accepted: false` で何も残さず、次の学習へ持ち越しません。同じ `out_dir` の学習を二重に起動すると入力の誤りになります。
- 再開は「チェックポイントから再開」を選んで同じ設定で開始します（`resume: true`）。試験で、step 3 で止めて再開した重みが一括学習と一致することを確かめます。
- 停止要求を受けるため、配信は `ThreadingHTTPServer` にしました。`/ops/` 以外の POST（生成など）は錠で一件ずつに保ち、従来の直列の動きを変えません。停止した学習は成果物の一覧に入れません。

- 並行の試験（U495）: `test_stop_threads.py` で、実際のスレッドを使い、学習を進捗の通知で止めておく間に、同じ `out_dir` の二重起動が入力の誤りで拒否されること、複数スレッドからの `/ops/stop` が全て受け付けられて学習が一度だけ止まること、止まった後・開始前の停止が受け付けられず、次の学習へ持ち越されないことを確かめます。

### 成果物の種類と大きさ（U483）

成果物の一覧の「種類と大きさ」で `package_describe` を呼び、使える種類（`kinds` の `available`）と大きさ（`/ops/package_describe` の結果へ配信側が足す `size_bytes`。`package_dir` 以下のファイルの合計）を一行で表示します。パッケージでない成果物（`package.json` が無い）は理由を出します。

### 自己レビュー（U484）

`tools/gui/self_review.js` を実際の配信（`/learn/`）に対して 390 幅と 1280 幅で実行し、axe の違反 0・コンソールエラー 0 を確かめました。検査対象は新しい停止ボタン・再開のチェック欄・成果物の行を含みます。見つけて直した点は、再開のチェック欄が入力欄の幅いっぱいに伸びて中央に寄っていたこと（幅を自動にして左寄せ）です。長い保存先を入れた状態で、横スクロールが出ない（`scrollWidth` が画面幅と同じ）ことも別に確かめました。ラベルは全入力欄に `label` があり、コントラストの違反はありません。

### 不正な値を送らない

`app.js` の `validateTrain`・`validateEval` が、`trainer.settings` と同じ範囲（steps は 1 から 1000000、context は 1024 以下、lr は 0 より大きく 1 未満、valid_fraction は 0 以上 0.5 未満、seed は 0 から 4294967295、d_model は n_head で割り切れる等）を送信前に確かめます。誤りがあれば該当の欄に `aria-invalid` と理由を出し、通信しません。最終の検査はサーバー側（`settings`）が行います。

### 試験

- `node --test tools/gui/test_learn_app.js`: 要素の存在、不正な値を送らないこと、train と evaluate の送信内容、トークンを保存しないこと、U482 の停止ボタン、U483 の種類と大きさ。
- `test_stop_train.py`: 停止して再開した重みが一括学習と一致すること、実行中でない学習への停止の無視、`/ops/stop` の認証・本文検査・実行中の印、`package_describe` の `size_bytes`。
- `test_serve_gui.py`: `/learn/` の配信、`/ops/` の認証・許可リスト・400。
- `test_serve_multi.py`: `/ops/train` の段階応答（途中で届く・stream を op に渡さない・まとめて返す従来の応答・誤りの扱い）。`node --test` の U478 の二件: 進捗の欄への表示と error の行。

### 未対応

成果物のフォルダ探索・削除と LoRA・チェックポイントの詳細設定は U553・U554 で対応済みです（下の「実装状況（U553・U554）」）。（接続が切れた時の学習の停止は U489 で対応済みです。）

### 実装状況（U553・U554）

- **成果物フォルダの探索・削除（U553）**: 学習画面に「成果物フォルダの探索と削除」の欄を足しました。成果物の置き場（例 `./models`）を指定すると、直下のフォルダを名前順に、種類（package・model・checkpoint・folder）・大きさ・チェックポイントの有無つきで一覧します。削除は行ごとの「削除」ボタンで、`window.confirm` で名前を示して了承された時だけ送ります。取り消しなら何も送りません。
- **サーバー側**: 新規の `core/cmd/mods/train/learn_files.py`（純粋な処理）に `list_artifacts`・`delete_artifact` を置き、`serve_main.py` が `artifact_list`・`artifact_delete` を `LEARN_OPS` に足して `trainer.OPS` へ登録します（`auto_tune` と同じ `setdefault` の形。`trainer.py` は変えません）。入力の誤りは `trainer.InputError`（400）になります。
- **削除の安全策**: `confirm` が真偽値の `true` でなければ拒否します（確認なしでは消しません）。`name` は置き場の直下のフォルダ名だけを受け、空・`.`・`..`・区切り文字・絶対パス・`:`・NUL は拒否します。対象はシンボリックリンクでない実フォルダで、実パスの親が置き場と一致する場合だけ消します（外を指すリンクはたどらず、一覧にも出しません）。置き場自体は消せません。画面側（`validateFilesDelete`）も同じ名前の検査をし、確認が取れていなければ要求を作りません。
- **LoRA・チェックポイントの詳細設定（U554）**: 学習の入力に、既定で折りたたまれた「LoRA・チェックポイントの詳細設定」を足しました。項目は `lora_rank`（0〜`d_model`）・`lora_target`（`head` か `all`。`all` は transformer だけ）・`checkpoint_every`（0 以上）・`checkpoint_keep_last`（1 以上）で、`trainer.settings` の検査に合わせます。誤りは入力欄の `aria-invalid` と状態欄の日本語で示し、要求（JSON）には入れません。誤りがある時は折りたたみを自動で開きます。既定と同じ値（0・head・0・3）は要求に入れないため、従来の学習の要求は変わりません。自動調整（`auto_tune`）には送りません。

| 確かめること | 試験 |
| --- | --- |
| 一覧の種類・大きさ・名前順・ファイルの除外・root の誤りの拒否 | `core/cmd/mods/train/test_learn_files.py`（`LearnFilesPureTest`） |
| 確認なしの削除の拒否（`true` 以外の値を含む）・実際の削除 | `test_learn_files.py`（`test_delete_without_confirm_never_deletes`・`test_delete_inside_root`） |
| 空の名前・`..`・絶対パス・入れ子・外を指すリンクの拒否（外のファイルが残る） | `test_learn_files.py`（`test_empty_name_is_rejected`・`test_escaping_names_are_rejected`・`test_symlink_out_of_root_is_not_followed`） |
| `/ops/artifact_*` の許可と 400 の拒否 | `test_learn_files.py`（`LearnFilesEndpointTest`） |
| 一覧の表示・確認の取り消しで送らない・了承後だけ `confirm: true` で削除 | `tools/gui/test_learn_files.js`（U553 の三件） |
| 詳細設定が既定で折りたたみ・誤りは `aria-invalid` で JSON に入れない・設定値は送る | `tools/gui/test_learn_files.js`（U554 の三件） |

## 資源の設定欄と capabilities の資源（U488・U490）

要約: 内製チャットの設定欄に、資源の設定（serve_mode・on_busy・on_idle・poll_gpu）を出しました。既定の値は U396 の `resource_modes.DEFAULTS` と同じです。配信の capabilities は、GET /resources と同じ内容の `resource_modes` を返し、取れない時は省きます。設定欄の値は送らず、検査を通った値だけを起動時の JSON として表示します。

- 設定欄: `index.html` の `#settings`（`<details>`）。項目は serve_mode（`limited` か `full`）、busy_nice・busy_threads（応答中）、idle_nice・idle_threads（待機中）、yield_when_gpu_busy・gpu_busy_min_mb（GPU の使用中の退避）です。範囲と既定は、U396 の表と `user-profiles.md` の「資源の設定欄と配信の資源（U488・U490）」に従います。
- 検査: 誤った値は欄に `aria-invalid` を付け、JSON に入れません。表示は直前の正しい値です。
- 表示の切り替え: capabilities に `resource_modes` が無い時（従来の配信）は、設定欄を隠します。あれば、「この機の目安」として空き RAM と空き VRAM を出します。
- 送らない: `POST /package` の本文には資源の設定を入れません。配信の許す項目（`ALLOWED`）を増やさないためです。起動時は環境変数 `OLL_SERVE_RESOURCE_MODES`（U450）に JSON を入れます。

| 仕様 | 試験 |
|---|---|
| capabilities が resource_modes を返す | `test_capabilities_returns_resource_modes`（`test_serve_package.py`） |
| 取れない時は resource_modes を省く | `test_capabilities_omits_resource_modes_when_unavailable` |
| 画面の既定は resource_modes.DEFAULTS と同じ | `test_chat_defaults_match_resource_modes` |
| 設定欄の表示・誤った値を入れない・送信の本文に含めない | ブラウザで確認済み（リポジトリの試験には未追加。`test_chat_app.js` は変更範囲外） |

実装状況（U712・走行中の切替）: 設定欄に「いま走っている配信に反映する」ボタンを足しました。検査を通った全項目を `POST /ops/resource_set` に送り、配信側は `resource_modes.ResourceModes.update` で設定を差し替えて、応答中なら `on_busy`、待機中なら `on_idle` をすぐ呼びます。誤りの値・未知の項目は 400 で、設定は変わりません。退避（`yield_when_gpu_busy`）を切った時は、自分が立てた pause_file の印だけを外します。起動時に資源の設定（`OLL_SERVE_RESOURCE_MODES`）が無い配信は 404 を返し、画面は「走行中は変えられません」と案内します。欄の名前は、CPU を譲る（`idle_threads`・`busy_threads`）、優先度（`*_nice`）、VRAM（`yield_when_gpu_busy`・`gpu_busy_min_mb`）です。RAM からの退避先は `ResourceModes` の項目ではないため、この設定欄では変えられません（学習画面の詳細設定で指定します）。試験は `test_resource_modes.py`（`UpdateTest`）、`test_serve_busy_hooks.py`（`ResourceSetEndpointTest`）、`tools/gui/test_chat_app.js` です。

## 学習の接続が切れた時の停止（U489）

要約: 学習の途中（NDJSON の読み取り中）で接続が切れたら、その学習を `POST /ops/stop` で一度だけ止めます。停止の入口は U482 と同じです。

- 切れたとみなすのは、送信の段階で通信が失敗した時、読み取りの途中で失敗した時、done の行が無いまま終わった時の三つです。サーバーが返した `error` の行は接続の切れではないので、止めません。
- 停止の宛先は、実行中の学習の保存先（`out_dir`）だけです。本文は `{"out_dir": "..."}` です。
- 同じ実行の中で停止を送るのは一回だけです。停止ボタンで送った後に切れても、二度目は送りません（`stopSentFor`）。
- 結果（受け付けた・実行中の学習が無い・送れなかった）は、学習の状態欄に出します。止められなくても、画面は動かなくなりません。
- 注意: 切れたのは画面との接続だけで、学習は続いている場合があります。止める要求は次の反復の終わりに効きます。

| 仕様 | 試験 |
|---|---|
| 切れた時に一度だけ /ops/stop を送る | `test_learn_app.js`（U489 の一件目） |
| 停止の後に切れても二度送らない | `test_learn_app.js`（U489 の二件目） |
| サーバーの error の行では止めない | `test_learn_app.js`（U489 の三件目） |

## 入力検査の試験（U491）

要約: 学習と評価の入力検査（`validateTrain`・`validateEval`）を、実際の学習画面で呼んで確かめます。試験は `tools/gui/test_learn_validation.js` で、通信はしません。

- 確かめること: dataset・out_dir の空・空白だけ・文字列でない時は拒否する。前後の空白は除き、中の空白と相対パス・絶対パスは書き換えずに送る。steps・context・batch_size・n_layer・d_model の上限と下限、seed・lr・valid_fraction の範囲、d_model と n_head の割り切れ、arch・device・precision の語、resume の真偽。
- 見つかった不具合: `toInt` は桁の多い整数を `Infinity` に丸め、上限の無い項目（batch_size など）では `null` として JSON に送っていました。安全な整数（`Number.isSafeInteger`）だけを通すように直しました。
- 「長さ」の扱い: 数の上限（steps・context など）と、桁数の多すぎる整数として扱いました。パスの文字数の上限は設計に無いので検査を足していません（未確定）。
- 相対パスは、配信プロセスの作業フォルダを基準に扱われます（既存の動作のまま。学習の側で解決する）。

| 仕様 | 試験 |
|---|---|
| 空・空白・非文字列の dataset・out_dir を拒否し、req に入れない | `test_learn_validation.js`（U491 の一件目） |
| 前後の空白を除く・相対パスと絶対パスを書き換えない | 同（二件目・三件目） |
| 評価の model_dir・dataset の空を拒否する | 同（四件目） |
| 上限と下限・桁が多すぎる整数を拒否する | 同（五件目・六件目） |
| seed・lr・valid_fraction・d_model と n_head・語・resume | 同（七件目から九件目） |

## 一画面の導入・常駐監視・失敗の対処文（U540〜U542）

要約: 学習画面を「環境の確認 → 用途の選択 → データと保存先 → 学習の開始・停止」の順に並べ、一般の人（類型 B・C・F）が迷わず進められるようにしました。値の詳細は折りたたみの「詳細設定」に入れます。待機中だけ学習する常駐監視は、画面から開始・停止でき、状態（停止中・待機中・動作中・一時停止）を表示します。学習が失敗した時は、符号に応じて「何が足りないか」と「次に何をするか」の日本語を 1〜2 文で出します。利用者の資源の値（トークンなど）は保存しません。根拠は「利用者の類型」の「優先順位（一般の人 → 企業 → 逸般人）」「夜間・アイドル時と余った資源（U411）」「退避先（U410）」です。

### 一画面の流れ（U540）

- 1 環境の確認: 画面を開くと、`GET /resources`（空きメモリ・GPU・コア数・機器に入る小さい用途の候補）と、op `profile_defaults`（`intent: none`。類型と既定の資源の使い方）を読み、一文に要約します。取れなくても進められます（既定の小さい値を使います）。
- 2 用途を選ぶ: op `preset_list` の用途をラジオで出します。この画面の学習が受ける構造（transformer・lstm）の用途だけを並べ、機器の候補（`alternatives`）を先頭に「この機器のおすすめ」と添えて既定で選びます。候補が無い時は `size-small` を選びます。選ぶと arch・steps・batch_size・d_model・n_layer・n_head・context の入力欄に設定が入ります。
- 3 データを指定して開始: 学習データと保存先だけを本画面に出し、他の設定（構造・steps・lr など）は `details#advanced` に入れて既定で閉じます。入力検査と送信は従来（U397・U491）のままです。
- 許可リスト `LEARN_OPS` に `profile_defaults` と `preset_list` を足しました（読み取りだけの op です）。

### 常駐監視（U541）

- 既定は停止です。`POST /ops/idle_start` で `idle_daemon.IdleMonitor` を作り直して開始し、`POST /ops/idle_stop` で止めます。応答は `idle_daemon.status()` の状態です。pause_file は使わず、状態の表示だけを行います（学習の一時停止への接続は別の作業です）。
- 画面の開始は、一般の人の既定（類型 B・C・F）で送ります。`os_readers: true`・最終入力が 300 秒ない・他の処理の CPU 使用率が 20% 以下・周期 30 秒です。サーバー側で数と下限を検査し（周期は 1 秒以上）、誤りは 400 です。
- 状態の表示は `idleLabel`: 動いていなければ「停止中」、動いて最初の判定がまだなら「待機中」、判定が走ってよいなら「動作中」、走ってはいけないなら「一時停止」と理由（操作を検知・CPU が忙しい・時間帯の外など）です。動いている間は 5 秒ごとに `GET /resources` の `idle_monitor` を読み直します。
- 監視の要求に利用者の値や認証情報は載せず、localStorage にも書きません。

### 失敗の対処文（U542）

- 文言は固定の表（符号 → 文）で、`core/cmd/mods/train/learn_hints.py` の `HINTS` に置きます。符号は MOD の符号表（`TestStderrToCodeTable` の INVALID_INPUT・PYTHON_UNAVAILABLE・TRAIN_FAILED）と同じ名前に、配信側で TRAIN_FAILED をさらに分けた OUT_OF_MEMORY・DISK_FULL を足したものです（Go 側の符号表は変えません）。
- `/ops/<名前>` の失敗の応答（400・500・NDJSON の error の行）に `code` と `hint` を足します。分類 `classify` は、入力の誤りなら INVALID_INPUT、「out of memory」などなら OUT_OF_MEMORY、「No space left」などなら DISK_FULL、「No module named 'torch'」なら PYTHON_UNAVAILABLE、他は TRAIN_FAILED です。
- メモリ不足は「小さい用途を選ぶか、退避先を指定する」、容量不足は「空きのある保存先か退避先を指定する」を案内します。画面は `hint` を学習の状態の下（`#train-hint`）に出し、次の開始で消します。
- チャット画面（U950）: `POST /package` の記憶・容量・書込みの失敗を 500 にして、`code` と `hint`（`user_hints.error_fields`）を付けます。チャットは欄 `#chat-hint` に出し、次の送信で消します。表に無い符号は `user_hints.display_hint` の一般的な案内（「もう一度試してください」）にします。

実装状況（U710・U711）: 常駐監視の開始・停止・状態は、CLI の op `idle_start`・`idle_stop`・`idle_status`（`trainer.OPS`）と `/ops/idle_*` が同じ `idle_daemon` の関数を呼びます。既定は停止で、学習画面のボタンを押した時だけ動き、開始に失敗した時は理由と対処文を詳細欄に出します（`test_idle_ops.py`・`tools/gui/test_learn_flow.js`）。対処文の表は `core/cmd/mods/train/user_hints.py` で、`learn_hints.py` の符号に `OUT_OF_VRAM`（GPU の記憶の不足）・`GPU_UNAVAILABLE`（GPU が使えない）・`PERMISSION_DENIED`（書き込めない）を足し、符号ごとに「何が起きたか」と「何をすればよいか」を持ちます。配信（`serve_main.py`）の失敗の応答は `user_hints.error_fields` を使い、学習画面は学習・評価の失敗で対処文を出します（評価の欄 `#eval-hint` を追加）。試験は `test_user_hints.py` です。

### 試験

| 内容 | 試験 |
| --- | --- |
| 環境の要約・おすすめの用途の既定選択・用途の設定が入力欄へ入る・gru の用途は出さない | `tools/gui/test_learn_flow.js`（U540 の一件目） |
| 画面の順序・詳細設定が既定で閉じている・選んだ用途の値で train を送る | `test_learn_flow.js`（U540 の二件目） |
| 環境が取れなくても進められる | `test_learn_flow.js`（U540 の三件目） |
| 常駐監視の既定は停止・開始の既定値・状態の表示・停止 | `test_learn_flow.js`（U541 の一件目） |
| 資源の値を保存しない | `test_learn_flow.js`（U541 の二件目） |
| メモリ不足・容量不足の対処文を出し、次の開始で消える | `test_learn_flow.js`（U542 の一件目） |
| NDJSON の error の行でも対処文を出す・符号が無ければ出さない | `test_learn_flow.js`（U542 の二件目） |
| 符号の分類・全符号の対処文・応答の code と hint | `core/cmd/mods/train/test_learn_hints.py` |
| 常駐監視の開始・停止の入口（既定は停止・値の誤りは 400） | `test_learn_hints.py`（`LearnEndpointTest`） |

## 学習結果の試し打ち（U562）

要約: 学習の後に、学習画面の「試し打ち」の欄で、成果物に短い文を入れて続きを数トークン作れます。新しい生成の仕組みは作らず、既存の `package_run`（`POST /ops/package_run`）を学習画面の許可リスト `LEARN_OPS` に足して使います。根拠は「学習画面（U397）」と、利用者の類型の一般の人の「学習結果の確認」です。

- 成果物の選択: 「成果物の一覧」（このブラウザで学習した保存先）から選びます。無い時は「試せる成果物がまだありません」の案内だけを出し、入力欄は隠します。
- 送る要求: `{package_dir, kind: "text", text, max_new_tokens}`。画像の種類はファイルを書くため、この入口では拒否します（`kind` は text だけ）。
- 上限: 続きの長さ（`max_new_tokens`）は 1〜64、入力は 500 文字までです。画面（`validateTrial`）とサーバー（`serve_main.trial_limit_error`）の両方で同じ値を検査し、超えた時は「続きの長さが上限を超えています」「入力する文が長すぎます」のように日本語で拒否します。モデル自身の文脈の長さの超過は、`package_run` の拒否の理由をそのまま表示します。
- 保存しない: 入力した文・結果・トークンは保存しません（保存するのは従来どおり成果物の保存先の文字列だけです）。
- 評価機: `tools/gui/evaluate.js` に規則 `learn_trial`（学習画面の試し打ちの部品と、上限の文言があるかを静的に確かめる）を足し、規則は 14 件になりました。

| 確かめること | 試験 |
| --- | --- |
| 成果物が無い時は案内を出し入力欄を隠す | `tools/gui/test_learn_trial.js`（一件目） |
| 一覧から選び、`package_run` へ text 指定で送り、続きを出す・何も保存しない | `test_learn_trial.js`（二件目） |
| 長さ・文脈の上限超え・空の入力を送らず日本語で拒否する | `test_learn_trial.js`（三件目） |
| サーバーの拒否の理由を日本語のまま出す | `test_learn_trial.js`（四件目） |
| 評価機の規則 `learn_trial` の合否 | `test_learn_trial.js`（五件目）・`test_evaluate.js`（規則の数 14） |
| `package_run` の許可・上限・日本語の拒否・画像の種類の拒否 | `core/cmd/mods/train/test_learn_trial.py` |
