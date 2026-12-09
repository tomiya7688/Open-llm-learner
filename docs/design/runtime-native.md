# アプリ純正の言語モデルRuntime

> 目的: 本アプリだけで学習済みの言語モデルを読み込み、生成と評価を行う純正のRuntimeの範囲と試験を定める。
> 状態: ドラフト
> 最終確認日: 2026-12-09
> 関連: [Strata連携Runtime MOD（導入機）](strata-runtime-adapter.md)、[Runtime Capability Contract](runtime-capability-contracts.md)、[学習MODの設計](first-language-model-training.md)

Status: **draft**

## 1. 要約

純正Runtimeは、学習MODが出力する成果物（`config.json`・`tokenizer.json`・`model.pt`）を外部ツールなしで読み込み、生成と評価を行います。外部のStrataや他のランタイムに頼らず、学習から推論までを一つのアプリで閉じるための最後の受け皿です。学習は行わず、推論だけを扱います。

## 2. 目的と範囲

対象範囲:

- 学習MODの成果物を読み込み、学習時と同じ規則で符号化・復号する（BPE の `pre` を含む）。
- Transformer・LSTM・GRU・Llama の各構造で、貪欲法とサンプリングの生成を行う。
- 固定の評価文に対する損失と語数を返す。
- 読み込みの失敗（欠けたファイル・未知の構造・版の違い）は INVALID_INPUT で止める。

対象外:

- 学習、LoRA の再学習、微調整。
- GPU の専用最適化や量子化カーネル（配布段階の GGUF 量子化は別設計）。
- 画像入力や複数の入力種類（[マルチモーダルの設計](multimodal-tasks.md) で扱う）。

## 3. 入出力

| 入力 | 形式 | 内容 |
| --- | --- | --- |
| 成果物のフォルダ | ディレクトリ | `config.json`・`tokenizer.json`・`model.pt` を含む |
| 生成要求 | JSON | `prompt`・`max_new_tokens`（1〜4096）・`temperature`・`seed` |
| 評価要求 | JSON | 評価文（UTF-8） |

| 出力 | 形式 | 内容 |
| --- | --- | --- |
| 生成結果 | JSON | 生成文・使った token 数 |
| 評価結果 | JSON | 損失・語数（学習MODの `evaluate` と同じ意味） |

## 4. 試験の方針

- 学習MODで作った成果物を読み込み、学習MODの `generate` と同じ出力になることを確かめる（同じ seed・同じ貪欲法）。
- 読み込み時の欠損（`model.pt` が無い、構造と重みの形が合わない）が INVALID_INPUT になることを確かめる。
- 古い成果物（`pre_tokenizer` が無い）を `none` として読めることを確かめる。

## 5. 未決定

- 純正Runtimeの呼び出し口（アプリ内のどの画面・どのMODから呼ぶか）。
- 生成の打ち切り条件（終端 token を持つかどうか）の標準: 決定済み（§11）。

## 6. 段階と実装状況

1. 読み込みと貪欲法の生成（Transformer・Llama）。
2. LSTM・GRU を加え、評価を実装する。
3. 呼び出し口を Runtime Capability Contract に合わせる。

実装（2026-12-09）:

- 段階 1・2 は実装済み。学習MODの `runtime_generate`・`runtime_evaluate` が、読込みの前に `verify_manifest` で成果物を照合してから、学習MODの `generate`・`evaluate` と同じ規則で動く。
- 照合: `manifest.json` があれば、形式名・版・記録した各ファイルの sha256 を確かめる。合わない・欠けている・形式が違う時は INVALID_INPUT。manifest の無い古い成果物は照合せずに読める。
- 試験（`test_runtime_native.py`）: 照合の通る成果物の生成・評価が学習MODと一致すること、改ざんした重みと形式違いの manifest の拒否、manifest の無い成果物の読込みを確かめる。
- 段階 3（Runtime Capability Contract への接続）は、宣言の部分を実装済み。`contract.py` が、各 Runtime（native・linear-text・strata・image-gen）の宣言（入出力・ストリーミング・バッチ・中止・決定性）を作り、必須項目と判断の種別との一致を検査する。op は `runtime_contract`。試験は `test_contract.py` の 5 件。
- 段階 3 の実装状況: `runtime_generate_batch`（prompts を順に生成し、照合は一度だけ）と `runtime_determinism`（同じ入力で二度生成して一致を返す）を追加しました。バッチは順次処理で、同時処理（並列）は行いません。
- 逐次生成: `runtime_generate_stream` は、生成と同じ規則で続きを作り、トークンごとの差分を `chunks`（`index` は 1 始まりのトークン番号、`text` は増えた文字列）として返します。連結した `text` は `generate` の `continuation` と一致します。選んだ文字列ごとに `EVENT: {"name":"token","data":{index,text}}` の行を標準出力へ送り、Go の MOD がそれを Core へ逐次届けます（進捗と同じ経路）。最後の `RESULT` は連結した全文です。トークンごとに続き全体を復号するため、計算量はトークン数の二乗に比例します。UTF-8 の途中のバイトは増分の復号器が保留し、確定した時点で出します。試験は `test_runtime_native.py`（5 件。EVENT の逐次送出を含む）と Go の `TestRuntimeDeterminismAndBatchOverGo` です。

逐次配信の規約（呼び出し側が守ってよい約束）:
- `EVENT` の名前は `token`（文字列の差分）と `model`・`progress`（学習の進捗）だけです。
- `token` の `index` は 1 から始まり、増える方向に並び、最後の `index` は生成したトークン数（`new_tokens`）と一致します。
- 要求が不正なら、一つも `token` を出さずに INVALID_INPUT で止まります。改ざんの照合に失敗した時も同じです。
- 連結した `token` の `text` は、最後の `RESULT` の `text` と一致します。
- 生成の共通化: `generate` の本体は `_generate_core`（準備）と `_sample_ids`（一つずつ選ぶ規則）に分けました。学習MODの生成と純正 Runtime の生成は同じ規則です。
- 段階 3 の限界: 宣言は Python の表で持つ。ストリーミングは `runtime_generate_stream` で実装済みです（トークンごとの EVENT。上の「逐次生成」を参照）。一度に返す `runtime_generate` と併用できます。呼び出し口（アプリ内のどの画面・MOD から呼ぶか）は未決定のまま。

## 照合を通す判断・説明文の Runtime（実装状況）

- 実装済み: `runtime_judgment_predict`（判断ラベルの予測）と `runtime_caption`（説明文の生成）は、読込み前に `manifest.json` の照合を通します。改ざんした重みや、形式違いの成果物は INVALID_INPUT で拒否します。
- `export_manifest` は、重み（`model.pt`）の無い線形分類の成果物も扱えるようにしました。その場合はファイルの sha256 だけを書きます。
- 試験: `test_runtime_verified.py`（正しい成果物での動作と、重みの改ざんの拒否）。
- 照合の対象: `export_manifest` は n-gram（`ngram.json`）と SSM（`ssm.json`）の成果物も書き出せ、`verify_manifest` は書き換えを拒否します（`test_runtime_verified.py` の `test_manifest_detects_edited_ngram_and_ssm`）。
- manifest の構造名: `config.json` が無い成果物（n-gram など）は、フォルダの JSON の `format`（例 `open-llm-learner.ngram`）を `arch` に記録します（`_artifact_format`）。試験は Go の `TestNgramManifestOverGo`。

- 複数 arch の一致: `test_runtime_arches.py`（1 件）で、transformer・lstm・gru の各成果物について、純正 Runtime の生成が学習MODの生成と、評価が学習MODの評価と一致することを確かめる。

## 7. 配信（実装済み: N-gram の成果物）

- 目的: 利用者の手元で、生成の字を段階的に返す（一度に全文を待たない）。
- 形: ループバック（`127.0.0.1` だけ）の HTTP で `POST /generate`。要求は `model_dir`・`prompt`・`max_new_tokens`（1〜4096）・`seed`（整数）の JSON。
- 応答: `application/x-ndjson`。字ごとに `{"i": 番号, "byte": 値}` の行を書き、最後に `{"done": true, "tokens": 件数}` を書く。値はバイトのまま返す（UTF-8 の途中の字を利用者側で組み立てるため）。
- 再現性: 同じ `seed` と成果物なら、`ngram.generate` と同じバイトの列になる（試験 `test_serve.py`）。
- 誤り: 要求の形・範囲の誤りは 400 と理由の JSON、`POST /generate` 以外は 404。配信の開始は、ループバック以外のアドレスと成果物の誤りを拒否する。
- 試験: `test_serve.py`（4 件）。一時ポートで、NDJSON の行・同じ列の一致・400・404・ループバック以外の拒否を確かめる。
- 実装済み: 神経の成果物（GRU・LSTM・Transformer）の配信は `serve_neural.py` が `runtime_generate_stream` の経路（`_generate_core` の `on_token`）へ接続しています（§8）。停止の文字列（`stop`）も対応しています（§11）。

## 8. 神経の成果物の配信（実装済み）

- 実装: `serve_neural.py`。N-gram の配信（§7）と同じ要求・応答の形で、transformer・lstm・gru の成果物を配信します。生成は学習MODの `_generate_core` を使い、字の差分は `runtime_generate_stream` と同じ復号（UTF-8 の増分復号）で作ります。
- 起動時に `verify_manifest` で照合します。照合に失敗した成果物は配信しません。
- 応答: 最初の字が出るまでヘッダを送らないため、要求の誤りは 400 で返せます。途中の誤りは `{"error": ...}` の行で返します。
- 試験: `test_serve_neural.py`（2 件）。gru の小さな成果物で、差分を連結すると `generate` の続きと一致すること、`max_new_tokens` の誤りが 400 になること、ループバック以外を拒否することを確かめます。

## 9. 配信の起動口（実装済み）

- 実装: `serve_main.py`。`--kind ngram|neural`・`--model-dir`・`--port`（0 で空き）を読み、ループバック（127.0.0.1 に固定）で配信します。ホストは引数で変えられません。
- 起動すると、URL を一行の JSON（`{"url": ...}`）で標準出力に書き、待ち受けます。
- 誤り: 成果物・ポートの誤りは終了コード 2 と理由を標準エラーへ書きます。未知の種類は引数の段階で拒否します。
- 試験: `test_serve_main.py`（4 件）。誤った引数の終了コード、未知の種類、ホストを指定できないこと、N-gram の配信の応答を確かめます。

## 10. 配信の堅牢化（U152・実装済み）

- 実装: `serve_common.py`。生成の枠（プロセス内のロック）を、配信のすべての入口（N-gram・神経・画像・説明文）で共有します。枠が使用中の要求は、待たずに 429 を返します。枠は処理の後で必ず返します。
- 要求の本文の上限（64 KiB）は共通の定義に従います。`length_ok` で Content-Length の境界（1 以上・上限以下の整数）を確かめます。
- 試験: `test_serve_common.py`（2 件）。枠が使用中の要求が 429 になり、解放後は通ること、Content-Length の境界を確かめます。

## 11. 生成の打ち切り条件（stop）

- 決めたこと: 生成の終わりは `max_new_tokens` で決まります。加えて、利用者が `stop`（停止の文字列の一覧）を渡せます。出力に停止の文字列が現れたら、その手前までを返して止めます。
- 理由: 成果物（バイト単位の言語モデル）には終端の記号が無いため、標準の終端を作らず、利用者の指定で止める形にします。サンプリングの規則は変えないので、同じ seed の結果は停止の有無で前半が一致します。
- 上限: 停止の文字列は 8 件まで、各 32 文字以内、空の文字列は不可です。
- 対応: `ngram_generate`・`generate`・`runtime_generate_stream`（応答に `stopped` を返し、`generate` と `runtime_generate_stream` は停止で生成を途中で止める）と、n-gram の配信（`POST /generate` の要求に `stop`。バイトの並びとして照合し、完了の行に `stopped` を返す）と、神経の配信（同じく `stop` と `stopped`）です。
- 実装: `stopping.py`（`check_stops`・`cut_at_stop`・`StreamStopper`）。試験は `test_stopping.py`（部品・字の流れ・n-gram・GRU の配信）。

## 12. パッケージの配信（U204・実装済み）

起動口に `--kind package` を足しました。`--model-dir` にパッケージのフォルダ（`package.json` がある所）を渡すと、会話・画像生成・画像説明をまとめて `POST /package` で配ります。

- 起動した URL は `…/package` です（ngram・neural は `…/generate`）。
- 画像は PGM の文字列で返します（`serve_package.py` の規則のまま）。保存先は指定させません。
- 試験は `test_serve_main.py` の `test_package_kind_serves_package_path` です。

