# エージェントの実行器（Model + Tools + Flow）

> 目的: 言語モデル（Model）に、許可された道具（Tools）を選ばせ、結果を見て次の行動を決める手順（Flow）を、学習MODの中で小さく実行できるようにする。

## 1. 位置づけ

[code-models.md](code-models.md) の定義どおり、Code Model や言語モデル単体は Model Capability です。エージェントは Model + Tools + Flow の組です。本設計は、この組を学習MODの op（`agent_run`）として実行する最小の器を定めます。

## 2. 三つの部品

| 部品 | 役割 | 本設計での範囲 |
| --- | --- | --- |
| Model | 文字列を受け取り、次の行を返す生成器 | 呼び出し側から渡す関数。`agent_run` では N-gram の成果物（`ngram_generate`）を使う |
| Tools | 名前・必要な引数・実行関数の組の一覧（許可リスト） | 副作用のない `txt2img_request` と `judgment_check` に、実行ごとの `ngram_generate`（その成果物の生成）を加える |
| Flow | 目標を入れ、行動と観察を繰り返す手順 | 最大ステップ数（1〜8、既定 4）まで。`FINAL:` か上限で終わる |

## 3. 行動の書式

モデルの出力のうち、最初に `ACTION: ` または `FINAL: ` で始まる行を行動とします。

- `ACTION: {"tool": "名前", "args": {...}}`: 道具を一つ呼ぶ。`args` は省略可（既定は空）。
- `FINAL: 文`: 答えを返して終わる。

どちらでもない出力は「行動が無い」という観察を追記して、次のステップへ進みます（その回の出力は捨てます）。

## 4. 観察と安全

- 道具の結果は、文字列にして 500 字までに切り詰めて次の入力へ追記する。
- 道具の失敗（未知の道具、引数の誤り、検査の拒否）は例外で止めず、`ERROR: ...` の観察として返す。道具の内部の失敗（ファイルの読込みなど、ValueError 以外の例外）も同じく観察にし、型の名前だけを返す（U246）。
- 道具は許可リストにあるものだけを呼ぶ。許可リストに無い名前は観察のエラーになる。
- 道具はファイル・ネットワーク・プロセスに触れない。副作用のある道具は本設計の範囲外。

## 5. 入出力（op: agent_run）

- 入力: `goal`（1〜500 字の文字列）、`model_dir`（N-gram の成果物）、`max_steps`（1〜8、既定 4）、`max_new_tokens`（1〜256、既定 64）、`seed`（整数、既定 0）。
- 出力: `status`（`final`・`max_steps`・`budget`・`interrupted` のどれか）、`answer`（`final` の時の文、他は null）、`steps`（各ステップの種類・行動・観察）。`budget` は `max_seconds` の超過（[予算](#予算u292)）、`interrupted` は中断の要求（[中断](#中断w41)）で止まった時です。
- 不正な入力は INVALID_INPUT。

## 6. 試験

- `test_agent.py`: 固定の応答を返す Model で、道具の呼出し・観察の追記・`FINAL` での終了・上限での終了・未知の道具と不正な引数の扱い・道具の出力の切り詰めを確かめる。
- `test_agent_edges.py`: `max_steps` の 1 と 8 を通し、0・9・bool を拒否する。ACTION が配列や文字列なら観察に誤りを返す。`args` を省くと空の辞書で呼ぶ。道具の戻り値は文字列にする。目標の字数の上限ちょうどを通す。
- `test_agent.py` の end-to-end: N-gram の成果物を Model にして `agent_run` を動かし、構造（status と steps）が正しいことを確かめる。答えの質は問わない。
- Go の `agent_test.go`: `agent_run` を Go の入口から呼び、結果の形と不正入力の拒否を確かめる。

## 7. 制限

- Model の出力の質は保証しない。小さな N-gram では道具を正しく選べないことが普通である。
- 道具は固定の二つと、`ngram_generate` の計三つだけ。道具の追加は、許可リストへの登録と試験の追加で行う。
- 会話の記憶は、同じ実行の中の transcript だけ。実行をまたぐ記憶は対象外。

- 道具 `dataset_check`: 要求の `datasets` に書いたファイルだけを `datacheck.dataset_check` で検査する（それ以外のパスは観察に ERROR を返す）。`test_agent_dataset_tool.py`（4 件）で、許可の内と外、`datasets` の形の誤り、ACTION からの呼出しを確かめる。
- 道具 `eval_table`: 要求の `model_dirs`（n-gram の成果物だけ）と `datasets` の中のものだけを `evaltable.evaluate_all` で比べる。神経の成果物と許可の外のデータは ERROR の観察にする。試験は `test_agent_dataset_tool.py` の `TestAgentEvalTool`（3 件）。

## 学習しない検索の道具（rule_run・bm25_search）

- 実装済み: 要求に `model_dirs` が書かれた時だけ、`rule_run`（キーワード・正規表現・テンプレート）と `bm25_search`（BM25 の検索）を道具に加えます。使えるのは要求の `model_dirs` に書いた成果物だけです。
- 外のフォルダ、空の一覧、文字列でない値は ValueError になり、観察の `ERROR:` として返ります。
- 試験: `test_agent_rule_tools.py`（許された成果物で結果を返すこと、外のフォルダの拒否、一覧の形の誤り）。

## 組み立てと周辺スクリプト（U264）

- 設定ファイル: `core/cmd/mods/train/agent_config.py`。JSON の鍵は goal・model_dir・max_steps・max_new_tokens・seed・tools・datasets・model_dirs・package_dir・image_out_dir・tools_declaration だけです。未知の鍵、空の目標、道具の数の超過は拒否します。tools_declaration は宣言ファイルのパスで、相対パスは設定ファイルの場所を基にします（U466）。
- 道具の絞り込み: `tools` を指定すると、その名前の道具だけを使えます。この要求で使えない名前（存在しない道具や、指定の無い道具）は拒否します。
- 行動の記録: `log` を指定すると、1 行 1 件の JSONL で書きます。行動（`kind: step`）は番号・行動の種類・行動の内容・観察を含み、最後の行（`kind: summary`）に最終の状態と答えを残します。
- op: `agent_config_run`（config と任意の log）。
- 制限: 道具は既存の固定の一覧に限ります。利用者が任意の道具を登録する仕組みはまだありません。

## 周辺スクリプト（U285）

- 実行: `python3 tools/cloud/agent_run.py 設定.json [--log 記録.jsonl]` です。設定ファイルから道具と目標を読んで実行し、状態・行動の数・答えを表示します。
- 終了コード: 0 は完了、1 は実行の失敗（種類だけを表示）、2 は設定の誤りです。
- 設定の例（N-gram の成果物を使う）:

```json
{
  "goal": "答えを出す",
  "model_dir": "out/ngram",
  "max_steps": 3,
  "tools": ["txt2img_request"]
}
```

- 制限: 道具は既存の固定の一覧に限ります。実行は一度に一つの設定だけです。

## 予算（U292）

- 要求の `max_seconds`（0 より大きく 600 以下）を付けると、時間の予算を超えた時点で止まり、状態は `budget` になります。手数の上限（`max_steps`）と合わせて、どちらかを超えたら止まります。
- 制限: 実装済み（U640）。一回の生成の途中でも、字（トークン）の間で予算を確かめ、超えたら止めて `budget` にします。生成関数が `deadline` 引数を受け取る時だけ期限を渡し（`call_generate`）、`ngram_generate` は `deadline` を超えると `GenerateTimeout`（`BudgetExceeded`）を送出します。`max_seconds` が無い時は従来どおりです。道具としての `ngram_generate` や他の道具の実行の途中では止まりません。試験は `test_agent_budget_mid_generation.py`。

## 中断（W41）

- 実装済み: 実行の名前（`run_id`）を付けた `agent_run` は、サーバーの op `agent_interrupt`（要求 `{run_id}`）で中断できます。`agent_interrupt` は `{accepted}` を返し、動いていない実行や登録前の名前には `accepted: false` を返します。
- 仕組み: `run_flow` は各段の前と道具の実行の前に中断の確認（`interrupted` の関数）を行います。中断なら生成や道具を呼ばず、`status` を `interrupted` にして、`steps` の末尾に `kind: interrupted`（観察は「中断」）を一つ残します。道具の実行の途中は止めず、次の段の前で止まります。
- 登録簿: `RUN_INTERRUPTS`（`run_id` から旗への対応）を `RUN_LOCK` で守り、実行の終わりに必ず外します。`run_id` の形が不正なら `INVALID_INPUT` です。
- 画面: `gui/agent/app.js` の停止ボタンは `agent_interrupt` を呼び、「中断を受け付けました（次の段で止まります）」と出します。結果の状態が `interrupted` なら「中断（N ステップ）」と表示します。
- 試験: `core/cmd/mods/train/test_agent.py`（旗を最初から立てた時の停止、道具の実行の後の停止）、`tools/gui/test_agent_stop.js`（停止ボタンの送信と表示）。

## 宣言による道具の登録（U345）

- 実装済み: 道具を JSON の宣言で登録できます。`load_tool_declarations(path)` が読み、`merge_declared_tools(tools, declarations)` が検査して既存の道具へ合流させた新しい辞書を返します。`register_tool_declarations(path)` は全件が通った時だけ `TOOLS` に追加します。
- 書式: `{"tools": [{"name": "echo_text", "description": "文をそのまま返す", "handler": "judgment_check", "inputs": [{"name": "runtime", "type": "string", "default": "ngram"}]}]}`。`inputs` の各項目は `name`・`type`・省略可の `default` です。既定値の無い項目は必須です。
- 検査: 名前は英小文字・数字・アンダースコアだけ。型は `string`・`integer`・`number`・`boolean`（bool は整数・数に含めない）。`handler` は合流前の `TOOLS` にある名前だけ。同名（既存・宣言どうし）は拒否。一件でも誤れば全体を拒否します。
- 既存の `txt2img_request` と `judgment_check` の挙動は変えません。試験は `test_agent_tools_declared.py`。

### 設定からの宣言の利用（U466）

- 設定の `tools_declaration`（宣言ファイルのパス）を指定すると、`agent_run` は `load_tool_declarations` で読み、`merge_declared_tools(TOOLS, 宣言)` で合流させた辞書を、その実行の許可の基にします。宣言の道具は `tools` の名前に書いた時だけ使えます。
- 周辺スクリプト `tools/cloud/agent_run.py` は設定を `run_config` へ渡すので、設定ファイルに鍵を足すだけで使えます。
- 拒否: 未知の handler（TOOLS にも OPS にも無い名前）、組み込みと同名の道具、読めない・JSON でない・形の違う宣言は、実行の前に `ValueError` で拒否します。空や文字列以外の `tools_declaration` も拒否します。
- 試験は `test_agent_config_declared.py`。
- 永続登録（U516）: 設定に `register_declarations: true`（`tools_declaration` が必須）を足すと、`load_config` が `register_tool_declarations` で `TOOLS` へ登録し、実行時の合流は行いません。既定（鍵なし・偽）は従来どおり実行ごとの合流です。同じ宣言ファイルの再読込は何もしません。誤りは `TOOLS` を変えずに `ValueError` です。試験は `test_agent_config_declarations.py`。

## エージェントの画面（U719）

- 実装状況: `gui/agent/`（`index.html`・`app.js`・`style.css`）に、目標・N-gram の成果物・最大の手数（1〜8）・最大の秒数（0 より大きく 600 以下、空なら送らない）・許可する道具のチェックボックス（既定は `ngram_generate` だけ。`judgment_check`・`txt2img_request` は任意）を置きました。`POST /ops/agent_run` を呼び、結果の `steps` を順に表示します。目標が空・500 字超、上限の範囲外は送りません。`tools` は選んだ名前を必ず送ります（省略すると既定の道具が全部使えるため）。トークンは `gui/learn` と同じくメモリだけで保存しません。試験は `tools/gui/test_agent_app.js`（8 件）です。`agent_config_run` の呼出しは未接続です。

実装状況（U730）: 配信（`serve_main.py` の `gui_file`・`with_gui`）が `GET /agent`・`/agent/` で `gui/agent/index.html` を、`/agent/static/<file>` で `gui/agent` 直下のファイルを返します。`gui/learn` と同じ扱いで、認証は要らず、サブフォルダ・`..`・隠しファイルは 404 です。画面には `datasets`・`model_dirs` の入力欄（一行に一つのパス）と、道具 `dataset_check`・`eval_table`・`rule_run`・`bm25_search` のチェックボックスを足しました。空でない一覧だけを `datasets`・`model_dirs` の鍵で送り、選んだ道具が要る一覧が空なら送りません。試験は `test_serve_gui.py`（`test_agent_screen_is_served`）と `tools/gui/test_agent_app.js`（10 件）です。
