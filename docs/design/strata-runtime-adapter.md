# Strata連携Runtime MOD（導入機）

> 目的: 外部のローカル推論エンジンStrataを、本プロジェクトのRuntime MODとして連携する方法を定める。Strataは同梱しない。
> 要約: 導入機は、Strataのローカル APIへ要求を送ります。判断ラベル（`strata_judge`）は、応答にかかった秒数（`seconds`）を返します（U480）。接続できない・時間切れの時は秒数を測れなかったもの（未測定）として返し、成功扱いにしません。
> 状態: ドラフト
> 最終確認日: 2026-12-04
> 関連: [Runtime Capability Contract](runtime-capability-contracts.md)、[Runtime Export草案](../runtime-export-v1-draft.md)、[ADR-0008](decisions/0008-strata-as-external-runtime-mod.md)

Status: **draft**

## 1. 目的と範囲

本プロジェクトは、Strataで動かせる形のモデルを作り、Strataから利用できる状態にすることを目指します。そのために、Strataへ接続する本プロジェクト所有のRuntime MOD（以下「導入機」）を作ります。

対象範囲:

- 導入機が、利用者の環境にあるStrataを検出し、起動状態と接続先を確認する。
- 導入機が、Strataのローカル APIへ推論要求を送り、結果をFlowへ返す。
- 導入機が、利用者がStrataへ指定したモデルファイルを参照する。

対象外:

- Strataのバイナリ、ソース、モデルファイルを本プロジェクトに同梱・再配布すること。
- Strataの内部実装（内部関数、内部形式）へ依存すること。
- Strataの改変や、Strataのライセンス条件の変更。

## 2. 基本方針

| 項目 | 方針 |
| --- | --- |
| 同梱 | しない。導入機はStrataの公式手順を案内し、利用者が導入する。 |
| 接続方法 | `127.0.0.1` 上のローカルHTTP APIのみ。内部実装へは依存しない。公式ドキュメントで確認済みの既定値は `http://127.0.0.1:8080`。 |
| 導入機のライセンス | 本プロジェクトのライセンス（Apache License 2.0）。導入機のコードは本プロジェクトが持つ。 |
| Strataのライセンス | 本プロジェクトは同梱・再配布しないため、関与しない。利用者とStrataの間の話になる。 |
| モデルのライセンス | 利用者がモデルごとのライセンスに従う。導入機はライセンスの確認を求めない。 |
| 公式QA | 導入機の接続部分は、Strataを使わないモックサーバーで試験する。実機の動作は利用者環境で確認する。 |

## 3. 導入機の能力

導入機は、次のCapabilityを提供します。 一覧はコード（`strata_client.py` の `CAPABILITIES`）にもあり、`python3 tools/strata_adapter/cli.py capabilities` で表示できます。

| Capability | 意味 | Strataの接続先（公開情報に基づく。実装前に確認する） |
| --- | --- | --- |
| `model.text.generate` | テキストを生成する | `POST /v1/chat/completions`（OpenAI互換。`model` は `"strata"`。公式ドキュメントで確認済み） |
| `runtime.health` | 起動状態を返す | `GET /health`（公式ドキュメントで確認済み） |
| `runtime.models` | 利用可能なモデル一覧を返す | `GET /v1/models`（公式ドキュメントで確認済み） |

Strataが提供するAnthropic互換の `POST /v1/messages` は、第一版では使いません。接続先を一つに絞り、試験の範囲を小さくするためです。

例外として、送る前の入力トークン数の確認にだけ `POST /v1/messages/count_tokens` を使います。これは生成を行わず、Strataのトークナイザで入力のトークン数を数えるだけです（[コンテキスト超過の拒否](#5-権限と安全)）。2026-12-04の実機確認で、日本語3000字が3015トークンと数えられ、上限超過が送信前に拒否されることを確かめました。

## 4. 導入と起動の流れ

1. 導入機が、設定されたStrataの接続先（既定は `http://127.0.0.1:8080`）へ `GET /health` を送る。
2. 応答がない場合、導入機は「Strataが未起動、または未導入」と表示する。導入機はStrataを自動で取得・インストールしない。
3. 利用者が公式手順でStrataを導入し、起動する。
4. 導入機は `GET /v1/models` で利用可能なモデルを取得し、Projectの設定に登録する。
5. モデルを登録する。`register-model <モデルid> --registry <ファイル>` で、Strata が公開しているモデルの id を登録簿（JSON）に加える。公開されていないモデルは登録しない。登録簿に APIキーは書かない。モデルのライセンスには、利用者が従う。

## 5. 権限と安全

- 導入機は、ローカルの `127.0.0.1` への通信だけを求める。外部の通信先は求めない。
- 導入機は、接続先を `127.0.0.1` 以外に設定しようとした時、警告を表示する。外部公開は、利用者がStrataの `--host` と `api_key` を設定した場合だけ許す。
- APIキーは秘密情報として扱い、Projectファイルへ平文で保存しない（[権限モデル](../architecture-distribution-and-protocol.md)の秘密情報の扱いに従う）。
- 同時実行は既定で1件とする（Strataの既定は、並列数の指定が無い時に1件ずつ処理する仕様であることを、Strataのソースで確認）。
- コンテキスト超過の要求は、導入機が送る前に拒否する（実装済み）。入力のトークン数は `POST /v1/messages/count_tokens` でStrataに数えさせ、入力と出力の上限の合計が `GET /health` の `max_context` を超えれば送らずに止める。数えるAPIが無い古いStrataでは、この確認を飛ばしてStrataの判断に任せる。

## 6. 試験

通信部分の実装は `tools/strata_adapter/strata_client.py`、試験は `tools/strata_adapter/test_strata_client.py` にあります。実行は `python3 -m unittest discover -s tools/strata_adapter -v` です。

利用者の入口は `tools/strata_adapter/cli.py` です。次のサブコマンドがあります。

- `status`: Strataの起動確認とモデル一覧。
- `chat`: 質問を送り、生成結果を表示。
- `preset-install`: プリセットの基底モデルの計画とライセンスを表示。`--download` を付けた時だけ取得。

APIキーは環境変数 `STRATA_API_KEY` から読み、ファイルには保存しません。

| 試験 | 方法 | Strataが必要か |
| --- | --- | --- |
| 接続と応答の形式 | モックサーバーで `/health`、`/v1/models`、`/v1/chat/completions` を再現する | 不要 |
| 接続失敗時の表示 | 接続先を閉じた状態で要求する | 不要 |
| 権限の確認 | `127.0.0.1` 以外の設定で警告が出ることを確認する | 不要 |
| モデルの登録 | 公開されているモデルは登録簿に入り、未公開のモデルは拒否される。登録簿にキーが無いことを確かめる（`test_register_model_writes_registry_without_secrets`・`test_register_unknown_model_is_refused`） | 不要 |
| 能力の一覧 | `capabilities` の表示と、設計の表（名前・接続先）との一致を確かめる（`test_cli.py`・`test_strata_client.py`） | 不要 |
| 同時実行の1件 | 送信の間、ロックが保持されていることを確かめる（`test_chat_holds_the_lock_while_requesting`） | 不要 |
| 上限超過の拒否 | 模擬サーバーで入力のトークン数を大きく返し、送られないことを確認する。数えるAPIが無い時は送ることも確認する | 不要 |
| 実モデルでの生成 | 利用者環境でStrataを起動し、生成結果を確認する | 必要 |

2026-12-04に、CPU環境でStrata（Inkling-2-Mini SQ-10）を起動し、`status` と `chat` が応答することを確認しました。速度と他モデルでの動作は未確認です。`モデル:` の表示は、Strataの実行設定 `model_name` で決まるため、Inkling では `inkling-2-mini` を設定しました（既定名のままだと表示が実際のモデルと食い違います）。

## 7. 未解決事項

- 決めたこと（2026-12-04）: 導入機はStrataの版を取得しない。`/health` と `/v1/models` に版の情報が無いため。版は利用者が `strata --version` で確認し、不具合の報告に添える。動作を確かめた版は 0.2.25（build 0.1.73）のみ。
- `.strata` 形式のモデルを、導入機の対象にするかどうか。導入機は接続先のStrataが読み込んだモデルを使うだけなので、形式は問わない。2026-12-04の確認では Inkling-2-Mini（`.strata`）で接続できた。
- GGUFモデルをStrataで動かすこと（2026-12-04に確認）: Strataのソースには、Linux向けGGUF実行ファイル `strata` のCPU用ビルド定義がない。GGUF用の `strata` は、macOS（Metal）とIntel（SYCL）のCMakeにあり、Linux向けのCUDA・HIPは配布スクリプトで作る。そのため、この環境でStrataを使ってGGUFを動かすことはできなかった。Ornithの確認は llama.cpp（CPU）で行った。
- 画像入力（任意機能）は、第二版として対象にした（下の 9 節）。
- 公開情報の一部は抽出要約に基づく。Strataの最新の仕様は、実装前に公式文書で確認する。

## 8. 判断ラベルの決定（実装状況）

- 実装済み: `strata_judge` は、候補のラベル（2〜50 件）の中から一つを Strata に選ばせます。指示文に候補を並べ、答えを候補と照らします。前後の空白・句読点・大小文字は無視します。
- 候補に一致しない答え、二つ以上一致する答え、接続できない時は INVALID_INPUT で拒否します（自由な文章を判断ラベルにしません）。
- 評価: `strata_evaluate` はラベル付きデータ（ラベル<TAB>文）で正解率を返します。候補に一致しない答えは誤答として数え、件数（`unparsed`）を返します。接続の失敗は評価を止めます。
- 限界: 判断の正しさは Strata のモデルに依ります。接続先は導入機と同じ既定（`http://127.0.0.1:8080`）で、本物の Strata の起動は環境に依ります。試験は接続の失敗と照合を確かめます。
- 試験: `test_strata_judge.py`。
- 応答時間（U480）: 下の 10 節。

## 9. 画像入力（U205・実装済み、実機未確認）

`core/cmd/mods/train/strata_image.py` は、画像と文を OpenAI 互換の chat（`messages[].content` の `image_url` 部品、data URL）で、ループバックの Strata の `POST /v1/chat/completions` へ送り、本文を返します。op は `strata_image_describe` です。

- 画像は PNG・JPEG・GIF・WebP の先頭で形式を確かめます。1〜4 枚、合計 16 MiB 以下です。
- 注意: Strata の公式 API ページ（stratallm.org）は、この環境から到達できず確認できませんでした。画像の形は、公開の解説（OpenAI 互換の `image_url`）に基づきます。実機で、形式と対応モデルを確かめてください。
- 試験は `test_strata_image.py` の 6 件です（偽サーバー）。

- Go の入口からの往復（U212）: `strata_img2txt_roundtrip_test.go` の `TestStrataDescribeOverGo`（偽の Strata に data URL の画像が届き、本文が返る）と `TestImg2txtRoundTripOverGo`（img2txt の学習・生成・評価）。

## 画像入力の境界の試験（U250）

画像は上限の 4 枚まで通り、5 枚は拒否します。`max_tokens` は 1 と 512 を通し、0 と 513 は拒否します。試験は `StrataImageBoundaryTest`（2 件）です。

## 10. 判断の応答時間（U480・実装済み）

- 目的: 判断ラベルの応答にかかった秒数を、評価表（benchtable 系）に載せる値として扱えるようにします。実機は使わず、偽のサーバーで確かめます。
- `strata_judge(req)` の戻り値に `seconds`（float・小数第 3 位まで）を追加しました。測るのは、導入機の `chat` の呼び出し全体の時間です。`chat` の中で行う健康確認（`GET /health`）と入力のトークン数の確認（`count_tokens`）も含みます（導入機の内部を変えずに測るため。この分は未確定で、生成だけの時間は測っていません）。
- 接続できない・時間切れ（応答が得られない）時は、`StrataNoReply`（ValueError の一種）を送出します。従来どおり、`strata_evaluate` はこれで評価を止めます。
- `strata_judge_timed(req)` は、同じ判断を辞書で必ず返します。キーは `label`・`reply`・`seconds`・`measured`・`error` です。
  - 成功: `measured` は true、`error` は None、`seconds` は秒数です。
  - 接続できない・時間切れ: `measured` は false、`seconds` と `label` と `reply` は None です（成功扱いにしません）。
  - 応答はあったが候補に一致しない: `measured` は true、`seconds` は残し、`label` は None、`error` に理由を入れます。
- 入力の誤り（ラベル・文・timeout の形）は、測る前に ValueError で止めます。
- 試験: `test_strata_timing.py`（偽の Strata をループバックの一時ポートで立てます。秒数の型と遅延との整合、未測定の扱い、時間切れ、答えの不一致と秒数の併存、`strata_evaluate` の従来の動作を確かめます）。
- 評価表への接続（U485・実装済み）: `benchtable.strata_bench_row(req)` が、`strata_judge_timed` を各文で二回呼び、損失（期待ラベルとの不一致率）・再現率・平均秒数の行にします。一件も測れなければ値はすべて None の未測定の行です。比較は `benchcompare.compare_runtimes`（U486）で行い、OpenAI 互換と同じ列に並べます。

### 他の arch のラベルでの試験とスタブの応答時間（U720・実装済み、実 Strata は未確認）

`test_strata_archs.py` が、gru・ssm・transformer 由来のラベル集合で `strata_judge` を呼び、スタブ（ループバックの偽サーバー）が受けた要求（全ラベルと文を含む `messages`、`max_tokens` が 16）と、答えの照合（一致は label、不一致は None）を確かめます。スタブでの応答時間を 5 回測り、遅延以上・上限以内で小数第 3 位に丸まることも確かめます。この環境では実 Strata に届かないため、実 Strata の応答速度と、実機での他 arch の成果物との組み合わせは未確認です。
