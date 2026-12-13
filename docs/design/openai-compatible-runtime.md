# OpenAI 互換ローカルランタイムの読込（設計）

## 1. 要約

この文書は、利用者が手元で起動した OpenAI 互換のサーバー（`/v1/chat/completions`）へ接続し、文を送って本文を受け取る通信部分の設計です。接続先はこの機器のループバックだけに限り、外部へは通信しません。実装は `core/cmd/mods/train/openai_client.py`（標準ライブラリのみ）です。学習MODの op `openai_compat_generate`（`openai_compat.py`）から使います。

要約（U473）: 応答の `usage`（入力と出力のトークン数）と終了の理由 `finish_reason` を結果に含めます。停止語 `stop`（既定は空行）を送り、停止語は本文に含めません。`stream=true` の SSE を一行ずつ読み、途中で切れた応答は `finish_reason` を `incomplete` にして、ここまでの本文を返します。接続先の制限（ループバックの http だけ）は変えません。

## 2. 目的と範囲

- 目的: Strata 以外の言語モデルランタイムを、同じ形で評価・比較できるようにする。
- 範囲: 一つの文を送り、本文を一つ受け取る。非ストリーミングに加え、SSE（`stream=true`）を逐次読みます（U473）。モデルの配布や起動は範囲外です（利用者が起動します）。
- 範囲外: ツール呼び出し、画像入力（画像生成は 7 節）、学習。

## 3. 入出力

| 項目 | 内容 |
| --- | --- |
| 接続先 | `http` かつループバック（127.0.0.1・localhost・::1）だけ。それ以外は ValueError |
| 送る本文 | `model`・`messages`（user の一件）・`max_tokens`（1〜4096）・`temperature` 0・`seed`・`stream`（既定 false）・`stop`（既定は `["\n\n"]`。1〜4 件・各 1〜64 字） |
| 受け取る本文 | `choices[0].message.content` が文字列であること。`finish_reason` と `usage` は読み、無ければ None |
| 失敗 | 接続できない → RuntimeUnavailable、HTTP の誤り・形の違い・応答が大きすぎる → RuntimeFault |

## 4. 試験の方針

- 偽サーバーをループバックの一時ポートで立て、成功・形の違う応答・HTTP の誤り・接続拒否を確かめる（`test_openai_client.py`、9 件）。op の本文・外部接続先・prompt の欠けを `openai_compat_op_test.py`（3 件）で確かめます。
- 接続先の拒否（https・外部ホスト・空・形の誤り）と、本文の検査（温度 0 と seed の固定を含む）を確かめる。
- 実際のサーバーとの接続は、この環境では行わない（外部のモデルを必要とするため）。

## 5. 未決定

- 実際のローカルサーバー（例: llama.cpp の server）との接続の確認は、利用者の環境で行う。
- `usage` と `finish_reason` の読取りは U473 で実装しました（10 節）。サーバーの実装ごとに、これらを返すかは利用者の環境で確認します。

## 6. 段階と実装状況

- 実装済み: 接続先の検査、本文の作成、応答の読み取り、ループバックの偽サーバーでの試験。
- 実装済み: 学習MODの op `openai_compat_generate`（生成）。
- 実装済み（U145）: 一致の確認 `openai_compat_check`。困惑度は、ループバックの応答だけからは作れません（確率が返らないため）。代わりに、期待する本文を持つ文（最大 50 件）を送り、本文が完全に一致した件数を `passed`・`total`・不一致の番号 `failed` で返します。温度 0 と固定の seed で送るため、同じ実行環境では再現します。
- 限界: 一致は文字列の完全一致です。意味の近さや困惑度は見ません。評価表（`eval_table`）へは載せません（困惑度を測れないため）。代わりに、完全一致の率で比較します（下の 8 節）。
- 試験: `openai_compat_op_test.py` の `OpenAICompatCheckTest`（6 件）。不一致の一覧は先頭 20 件で打ち切り、`max_tokens`（1〜4096 の整数）と `seed`（整数）の型の誤りは ValueError で拒否します。

## 7. 外部の画像生成（U195）

`openai_image.py` は、ループバックの OpenAI 互換の `POST /v1/images/generations` へ文と大きさを送り、返った `b64_json` を PNG として保存します。

- 要求: `prompt`（1〜1000 字）、`size` は `WxH`（各 64〜2048）、`response_format` は `b64_json`。
- 応答: PNG の署名で確かめ、違えば RuntimeFault。
- 接続先は `openai_client.check_base_url` と同じく、ループバックの http だけに限ります。
- op は `openai_image_generate`（`out_path` の親フォルダが必要）。
- 試験は `test_openai_image.py` の 7 件（偽サーバー）。実際の外部サービスは、この環境からは到達できません（プロキシが拒否）。

## 8. 完全一致による比較（U199）

外部のランタイムは、困惑度（確率）を返さないことが多いため、`eval_table` には載せません。代わりに次の二つを使います。

- `openai_compat_eval`: `openai_compat_check` と同じ数え方で一致の件数を数え、`{label, kind: external, passed, total}` の一行にします。`label` は省略時に `model` を使います。
- `evaltable.build_match_table`: 一致の率（passed / total）の高い順に並べ、最も高い `label` を返します。困惑度の表とは別の表です。

試験は `test_openai_compat_eval.py` の 5 件です。

- Go の入口からの往復（U215）: `openai_compat_roundtrip_test.go` の `TestOpenAICompatCheckOverGo`（偽のランタイムで一致の件数・失敗の番号・比較表の行が正しい）。

## 接続の試験の拡充（U249）

時間切れは「接続できない」（RuntimeUnavailable）、JSON でない応答と `choices` が空の応答は「応答の誤り」（RuntimeFault）として止まります。試験は `TestChatClientEdgeCases`（3 件）です。

## 評価表への接続（U347）

`evaltable.openai_compat_eval(base_url, model, prompt, expect, label=None, seed=0, max_tokens=64, timeout=30.0)` は、ループバックの接続先へ一文を送り、応答と期待の続き `expect` の一致（前後の空白を除く完全一致）を一行で返します。

- 戻り値: `{label, kind: external, prompt, expect, got, match, passed, total: 1}`。`build_match_table` にそのまま渡せます。
- ループバック以外・https は `ChatClient` が ValueError で拒否します（通信は起きません）。
- 試験は `test_openai_compat_eval.py` の `EvaltableOpenAIEvalTest`（一致・不一致・非ループバックの拒否・expect の誤り、偽サーバー）です。

## 10. usage・終了の理由・停止語・SSE（U473）

- 戻り値: `chat_full` は `{text, finish_reason, usage}` を返します。`usage` は `{prompt_tokens, completion_tokens}` で、取れない・負・真偽値の時は None です。`chat` は従来どおり本文だけを返します。
- 停止語: 既定は `["\n\n"]` です。`stop` を省略しても送ります。サーバーが停止語を本文に含めても、停止語より前だけを残し、その時の `finish_reason` は `stop` にします。複数の停止語が現れたら、最も前の位置で切ります。
- 終了の理由: サーバーの `finish_reason`（`stop`・`length` など）を、そのまま返します。無い・null の時は `incomplete` にします。
- SSE（`stream=true`）: `data:` の行の `choices[0].delta.content` を連結し、`finish_reason` と `usage` は最後に受け取った値を採ります。`[DONE]` で止まります。
- 途中で切れた応答: 終了の理由（`finish_reason`）を受け取る前に接続が切れた・時間切れになった時は、ここまでの本文と `finish_reason: incomplete` を返します（例外にしません）。`[DONE]` だけで終了の理由が無い時も `incomplete` です。
- 誤り: SSE の一行が JSON でない・`error` を含む時は RuntimeFault です。総量が 4 MiB を超えた時も RuntimeFault です。
- 接続先: 従来どおり、ループバックの http だけです。違う接続先は、通信の前に ValueError で拒否します。
- op: `openai_compat_generate` は `stream`（真偽値・既定 false）と `stop` を受け取り、`finish_reason` と `usage` を結果に含めます。`openai_compat_check` は停止語を送るため、同じ既定を使います。
- 試験: `test_openai_compat_usage.py`（偽のサーバーをループバックの一時ポートで立てます。usage と終了の理由・停止語の既定と指定・SSE の連結・途中で切れた応答・誤りの SSE・ループバック以外の拒否を確かめます）。

## 11. 評価表の行と比較（U485・U486）

- `benchtable.openai_bench_row(req)`: 各文頭を seed 固定・温度 0 で二回送り、同じ本文なら再現として数えます。`expected` があれば一回目の本文との不一致率を `loss` にします。戻り値は `runtime`・`label`・`measured`・`loss`・`loss_kind`・`reproducible_rate`・`expected_match_rate`・`seconds`・`cases`・`error` です。
- 設計との違い（損失の意味）: 外部ランタイムは確率を返さないため、バイトの交差エントロピーは測れません。そこで `loss` は不一致率とし、`loss_kind: mismatch_rate` で区別します（モデルの損失とは直接比べません）。再現率は `generation_agreement` と同じ規則です。
- 接続できない・応答の誤りは、例外にせず `measured: false` で値がすべて None の行にします。入力の形の誤りだけが ValueError です。
- `benchcompare.compare_runtimes(req)`: `openai` と `strata`（どちらか一方でも可）を測り、同じ列（`loss`・`reproducible_rate`・`expected_match_rate`・`seconds`）の表に並べます。None・非数・未測定の行の値は文字列「未測定」にし、値を作りません。損失が数値の行を昇順に、未測定の行を後ろに置きます。
- 試験: `test_benchtable_openai.py`（損失・再現率の行、再現しない応答、接続失敗、入力の誤り）と `test_benchcompare_runtimes.py`（同じ表への並び、未測定、接続失敗で表が壊れない、入力の誤り）。偽サーバーのみを使います。

## 12. 配信口の実装状況（U715）

`serve_main.py` の配信（ngram・neural・package のどれでも）は、`core/cmd/mods/train/serve_openai.py` により `GET /v1/models`（成果物のフォルダ名を OpenAI の list 形式で返す）と `POST /v1/chat/completions`（非ストリーム。`choices[0].message.role` は `assistant`）を受け付けます。生成は既存の `ngram.ngram_generate`・`trainer.generate`・`package.package_run` を呼び、新しい生成器は持ちません。トークン認証（`user_tokens`・`OLL_SERVE_TOKEN` 系）は `/v1/` の GET と POST の両方に適用し、認証なしは 401 です。不正な JSON・不正な `messages`・`stream: true` は 400、未知の `model` は 404 です（`stream` は未対応のため明示的に拒否します）。試験は `test_serve_openai.py`（7 件）です。外部の OpenAI 互換クライアントとの実機の接続は未確認です。

## 13. 配信側のストリーム応答（U947）

### 13.1 要約

`serve_openai.py` の `POST /v1/chat/completions` は、`stream: true` の時に Server-Sent Events（SSE）で応答を返します。12 節で「非ストリームのみ」としていた部分を、この節で補います。非ストリームの応答と、`stream` が無い・`false` の時の応答は、今と同じです。

### 13.2 目的と範囲

- 目的: OpenAI 互換のクライアントが `stream: true` で送った時に、同じ形の SSE を受け取れるようにします。
- 範囲: 配信側（`serve_openai.py`）の SSE だけです。認証（`with_auth`）・token の扱い・接続先の制限は変えません。
- 範囲外: 逐次の生成（トークンが生成されるたびに送ること）、`usage` の送信、画像生成の配信、実際の外部クライアントとの接続の確認（この環境では行いません）。

### 13.3 送る形（決定済みの規則）

| 項目 | 内容 |
| --- | --- |
| 形式 | `Content-Type: text/event-stream`。各行は `data: ` で始まり、空行で区切ります |
| 行の形 | `chat.completion.chunk`。`choices[0].delta.content` は必ず文字列です |
| 並び | 1 行目は `role: assistant` と空の `content`。次に文字ごとの行。最後に `finish_reason`（`stop` または `length`）を持つ行。最後に `data: [DONE]` |
| 途中の失敗 | 文字の並びの途中で例外が起きたら、`data:` の行で `{"error": {"message", "type": "server_error"}}` を一つ返し、`data: [DONE]` で終えます。`finish_reason` の行は作りません |
| 生成の失敗 | 生成そのものが失敗した時は、ストリームを始める前に従来どおり JSON の 400 または 500 で返します |
| 切断 | 相手が接続を閉じた時は、残りを書かずに止めます |

### 13.4 処理の方法

- 既存の生成（`ngram_generate`・`trainer.generate`・`package_run`）は、完成した応答を一度に返します。そのため、ストリームは完成した応答を一文字ずつ分けて送ります（`stream_pieces`）。最初の行が出るまでの時間は、生成の全体の時間と同じです。
- 生成は、従来と同じく `serve_common.slot` の枠の中で行います。枠は生成の後に返し、SSE の送信は枠の外で行います。
- `stream` は真偽値だけを受け付けます。真偽値でない値（例: 文字列の `"yes"`）は 400 です。
- 関数: `sse_lines`（行の並びを作る。途中の例外を error の行にする）、`chunk_doc`（chunk の形）、`sse_data`（一行の SSE）、`stream_pieces`（一文字ずつ分ける）、`_oai_stream`（HTTP の応答として書く）。

### 13.5 試験

- `test_openai_stream.py`（8 件）: stream の無い・false の時の形、stream: true の SSE と `[DONE]`、連結した content が非ストリームの本文と同じこと（seed 固定）、各行が JSON の chunk であること、boolean 以外の 400、途中の例外の error 行と `[DONE]`、正常終了の行、行の形（`data: ` と空行）。`test_openai_stream_edges.py`（5 件）は、stream を省いた時の既定が従来の JSON（chat.completion）であること、stream: true の最後の data 行が `[DONE]` で、その前が finish_reason の行であること、`[DONE]` が一度だけであることを固定します（U964）。
- `test_serve_openai.py` の `test_stream_and_bad_messages_are_400` の stream 部分は、U947 で `stream: true` が有効になったため、真偽値でない値の 400 に変えました。

### 13.6 未決定と限界

- `usage` は SSE では返しません（非ストリームの `usage` は従来どおりです）。
- 送り単位は文字です。トークン単位の逐次送信は、逐次の生成器を作る別の作業として扱います。
- 外部の OpenAI 互換クライアントとの実機の接続は、この環境では確認していません。
