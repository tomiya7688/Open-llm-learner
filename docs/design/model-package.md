# モデルパッケージ

> 目的: 学習した成果物を、会話・画像生成・画像説明の役割に結びつけ、チャットアプリやエージェントアプリから一つの入口で使えるようにする。
> 状態: 実装中（U193）
> 最終確認日: 2026-12-09

## 1. 要約

モデルパッケージは、学習した成果物（会話モデル・txt2img・img2txt）を一つの `package.json` にまとめます。利用者が会話モデルを選び、「こんな画像を作って」と頼むと、会話モデルが画像の指示文を書き、その指示文で txt2img モデルが画像を作ります。画像を入力した時は、img2txt モデルが説明文を返します。 配信は起動引数で複数の成果物を受け、`model` の名前で選べます（U475）。

重み（Weight Export）と AI パッケージは別の工程です（[ADR-0003](decisions/0003-separate-weight-and-ai-package-generation.md)）。パッケージは、重みから派生したものとして作ります。重みだけを使う利用者は、パッケージを作らなくてかまいません。

## 2. 役割と種類

| 役割（role） | 成果物の種類 | 使う場面 |
| --- | --- | --- |
| `conversation` | 会話モデル（N-gram または神経の言語モデル） | 文章の返答。画像生成では、画像の指示文も書く |
| `image_gen` | txt2img（`open-llm-learner.txt2img`） | 指示文から画像を作る |
| `image_describe` | img2txt（`open-llm-learner.img2txt`） | 画像から説明文を作る |

実行の種類（kind）は次の三つです。

- `text`: 会話モデルの返答を返します。
- `image_generate`: 会話モデルが「画像の指示: 利用者の文」から指示文を書き、その指示文で `image_gen` が画像を作ります。指示文が空なら、利用者の文をそのまま指示文にします（黙って空の画像を作らないため）。
- `image_describe`: `image_describe` が画像から説明文を返します。

種類は、呼び出し側が明示します。文の内容から画像の依頼かどうかを推測しません。推測を入れると、利用者が意図しない画像を作る恐れがあるためです。

## 3. 形式

`package.json`（形式 `open-llm-learner.package` 版 1）は、役割名と成果物への相対パスを持ちます。パスは `package.json` の場所からの相対パスなので、フォルダごと移せます。

```json
{"format": "open-llm-learner.package", "format_version": "1",
 "roles": {"conversation": "../conv", "image_gen": "../img_gen", "image_describe": "../img_desc"}}
```

## 4. 組み立てと実行

- `package_build`（op）: 役割ごとに成果物の形式を確かめ、`package.json` を書きます。役割と成果物の種類が合わない時は拒否します。画像生成には会話モデルが必要です。
- `package_run`（op）: `package.json` を読み、成果物の形式を確かめ直してから種類に従って実行します。画像生成は `out_path` に PGM を書き、指示文と保存先と大きさを返します。

## 5. 外部アプリからの使い方

- 本リポジトリの op（`package_build`・`package_run`）は、学習 MOD の入口から呼べます。
- 個々の成果物は、既存のループバック HTTP 配信（`serve_caption`・`serve_image`・`serve_main`）で既に使えます。
- パッケージの HTTP 配信（`serve_package.py`）: `start_package` が、ループバック（127.0.0.1）の `POST /package` を立てます。要求の JSON は `kind`・`text`・`pixels`・`max_new_tokens`・`temperature`・`seed`・`model` だけを受け、それ以外（保存先の指定など）は 400 で拒否します。`model` は複数の成果物を配信する時の選択で（§13）、既定は一覧の先頭です。画像生成は一時ファイルに書かせて読み、応答の `pgm` に PGM の文字列として入れます。保存先はクライアントに決めさせません。同時の要求は 429 で返します。
- チャットアプリの画面は、本リポジトリの外にあります。本リポジトリは、アプリが呼ぶ規約（`package.json` と種類）を提供します。

## 6. 限界

- 会話モデルが書く指示文の質は、小さなモデルでは低くなります。指示文の形は、学習データに依存します。
- 画像は小さい（既定 512、8 の倍数）です。生成画像は、濃淡なら PGM（灰色）、色なら PPM（RGB）で返します。高解像度は U734 の分割生成で扱います（下記）。
- 実装状況（U734）: `txt2img.py` の `txt2img_generate_large` が、成果物の大きさ（縦 × 横）を 1 タイルとして、width・height（64〜1024 の 8 の倍数、既定 512）の画像を分割生成します。タイルは左上から行順に作り、各タイルの seed は seed + タイル番号で、同じ指定なら同じ画像になります。上限超え・8 の倍数でない・整数でない指定は `ValueError` です。タイルは互いに独立で、継ぎ目は滑らかにしません。試験は `test_txt2img_large.py` です。実機での速度（1024×1024 のタイル数と時間）と、継ぎ目の見た目は未確認です。
- 画像生成の指示文は、txt2img の上限（64 バイト）に切ってから渡します。会話モデルの続きが長い時は、途中で切れます。
- 外部の画像生成サービスは、この設計の対象外です（別の Runtime として接続します）。
- GPU は必須ではありません。CPU で小さいモデルを学習と実行できます。大きいモデルは時間がかかります。

## 7. 試験

- `test_serve_package.py`（18 件）: 実サーバーで、会話・画像説明・画像生成（PGM、保存先を返さない）、許されない項目、種類と JSON の誤り、パスの誤りを確かめます。§13 の複数の成果物（一覧・model による選択・未知の名前の 400）も含みます。
- `test_package.py`（10 件。`package_describe` の二つを含む）: 役割の相対パス、役割の種類の拒否、画像生成の役割に会話が無い時の拒否、会話の返答、画像の保存（P2 の形式）、画像説明、誤った入力の拒否、画像説明の役割が無い時の拒否。
- Go: `package_entry_test.go`（`TestPackageRejectsBadInputsOverGo`）。

## 8. エージェントからの使い方（U196）

- `agent_run` の要求に `package_dir` を書くと、道具 `package_text`（会話の返答）と `package_image`（画像生成）が加わります。`image_out_dir` を書いた時だけ `package_image` が使えます。
- 画像は `image_out_dir` の中に `image_1.pgm`・`image_2.pgm` … と連番で書きます。保存先の指定は道具の引数から無視されます。
- 試験: `test_agent_package.py`（5 件）。

## 9. 記述（U197）

- `package_describe`（op）は、役割の一覧と、種類ごとに使えるかを返します。種類の入力と出力の形も書くので、外部アプリは呼ぶ前に使える種類を知れます。

## 10. 外部の画像生成への経路（U198）

`package_run` の `image_generate` で `base_url` を指定すると、画像は `image_gen` の役割ではなく、ループバックの外部画像生成 Runtime（`openai_image`）で作ります。

- 指示文は会話モデルが書きます。外部へ渡す文は上限 1000 字に収めます（txt2img の 64 バイトとは別の上限です）。
- HTTP の `POST /package` でも `base_url`・`width`・`height` を受けます。接続先はループバックの http だけです。
- 試験は `test_package_external.py` の 2 件です。

- Go の入口からの往復（U216）: `package_roundtrip_test.go` の `TestPackageRoundTripOverGo`（会話の役割だけのパッケージで、text が使え image_generate は使えない。実行の結果が返る）。

## 11. 画像説明の色入力（U223）

- `image_describe` の入力 `pixels` は、濃淡（二次元の 0〜255）と色（三次元の RGB、各画素 3 要素）の両方を受け取ります。説明文は img2txt の学習と同じ規則で作ります。
- 試験: `test_package_color.py`（色の画像で説明が返ること、説明の入力の書き方に RGB が書かれていること）。
- 生成画像（txt2img の出力）は、学習データが色なら RGB（PPM・P3）で出せます（U224）。濃淡の学習なら従来どおり PGM です。

## 12. 生成画像の色（U224）

- 学習データの画素が 3 要素（RGB）なら、config.json に `channels: 3` を書き、画素ごとに R・G・B の 3 トークンを並べて学習します。濃淡（channels 1）の経路は変えていません。
- 生成は、画素ごとに R・G・B の順に 3 回選び、結果は `pixels` の各画素が 3 要素になります。保存は P3（ASCII の PPM）です。
- 濃淡と色を一つの学習に混ぜると、INVALID_INPUT（ValueError）になります。
- 試験: `test_txt2img_color.py`（学習・生成・PPM の保存、評価、混在の拒否）。

## 段階応答（U243）

`POST /package` に `"stream": true` を付けると、`kind` が `text` の時だけ、応答を NDJSON で一行ずつ返します。各行は `{"text": "増えた文字列"}`、最後の行は `{"done": true, "pieces": 件数}` です。生成しながら書き出すため、通常の応答と同じ seed なら、行の文字列を連結した結果は通常の応答の `text` と一致します（試験で確かめています）。誤りは応答を始める前に 400 で返します（`stream` が真偽値でない、`text` 以外の種類、空の文）。

対応する会話モデルは、N-gram（`ngram.generate_iter`）と学習 MOD の言語モデル（`trainer.generate_text_iter`）です。画像の種類は段階応答の対象外です。

併せて、学習 MOD の言語モデルの成果物（形式 `open-llm-learner.language-model`）を、会話の役割として受け付けるようにしました。これまで神経の会話モデルはパッケージに入れられませんでした。

## 13. 複数の成果物の配信（U452・U475）

`serve_package.start_package` は、成果物のフォルダを一つの文字列でも、フォルダの一覧でも受けます。一覧の時は、フォルダ名（末尾の名前）で成果物を選びます。

- **一覧の作り方**: 名前はフォルダ名です。同じ名前が二つあれば拒否します（`model` で選べないため）。空の一覧も拒否します。
- **選び方**: 要求の `model` で選びます。`model` が無い時は一覧の先頭です（成果物が一つの時と同じ動きです）。`model` が文字列でない時と、一覧にない名前の時は 400 で拒否します。`capabilities` の要求も、未知の `model` は 400 です。
- **一覧の返し方**: `capabilities` の `models` は、読み込んだ成果物の名前を一覧の順に並べます（`[{"id": "名前"}, ...]`）。
- **機能の返し方**: 画像の機能（`image_generate`・`image_describe`・`image_channels`・`image_size`）は、トップの値が `capabilities` の要求の `model` の成果物（無ければ一覧の先頭）の分です。併せて `per_model`（名前から機能の辞書）が、全ての成果物の機能を一度に返します（U501）。`model` を指定しても `per_model` の他の成果物の値は変わらず、未知の `model` は 400 です。`model` で別の成果物を選んだ時に、その成果物に画像の役割が無ければ、その要求は既存の誤りとして 400 で返ります。
- **読込み**: 起動時に、一覧の成果物を一つずつ読みます（誤りは起動の時に分かります）。
- **起動引数（U475）**: `serve_main` の `--model-dir` は繰り返せます（`--kind package` のときだけ。例: `--model-dir ./a --model-dir ./b`）。名前はフォルダ名で、同じ名前は起動時にエラー（終了コード 2）、`model` を省くと先頭です。`build_server` も一覧を受けます。`ngram`・`neural` で二つ以上を渡すと拒否します。`--model-dir` が一つだけの起動は従来と同じ動きです。
- **入れ替え（U502）**: 配信を止めずに一覧を入れ替えられます。ハンドラの `reload_packages(新しい一覧)`（`build_server` の戻り値では `server.reload_packages`）が、新しい一覧の全成果物を読み、全部読めた時だけ差し替えます。一つでも読めない・重複・空の時は ValueError で、古い一覧のまま残ります。引数なしは同じフォルダの読み直しです。`--kind package` の起動では SIGHUP を受けると `--model-dir` を読み直します（失敗は標準エラーに書き、古い一覧のまま）。要求は開始時に一覧を一度だけ取り出すので、入れ替えの途中の一覧は見えません。

| 仕様 | 試験 |
|---|---|
| 一覧の成果物の名前が `models` に出る | `test_serve_package.py` の `test_capabilities_lists_all_models` |
| `model` で成果物を選ぶ | `test_model_selects_the_package` |
| `model` が無い時は先頭の成果物で返る | `test_no_model_uses_first_package` |
| 未知の名前と文字列でない `model` は 400 | `test_unknown_or_non_string_model_is_400` |
| 単一の成果物でも名前で選べ、未知の名前は 400 | `test_single_package_accepts_its_name_and_refuses_unknown` |
| 同じ名前と空の一覧は拒否 | `test_duplicate_or_empty_list_is_refused` |
| 成果物ごとの機能が `per_model` で返る・`model` で他が変わらない・未知の名前は 400 | `test_serve_package_capabilities.py` |
| 入れ替え・失敗で古い一覧が残る | `test_serve_model_reload.py` |
| 起動引数の複数指定・先頭が既定・model で選択 | `test_serve_multi.py` の `test_model_selects_and_default_is_first`・`test_parser_collects_repeated_model_dir` |
| 起動時の同名の拒否（終了コード 2）・ngram の複数拒否 | `test_duplicate_names_fail_at_startup`・`test_non_package_kind_rejects_multiple` |

## 14. 大きさの境界の試験（U496）

`/ops/package_describe` の `size_bytes`（配信側の `dir_size_bytes`）の境界を `test_package_size.py` で確かめます。空のフォルダ・空のファイル・存在しない場所・文字列でない入力は 0、深い入れ子の大きなファイルは正確に合計し、読めない項目（行き先の無いリンク・大きさを取れないファイル）は数えず、フォルダへのリンクの先へは下りません。
