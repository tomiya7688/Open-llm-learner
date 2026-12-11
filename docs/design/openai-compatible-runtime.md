# OpenAI 互換ローカルランタイムの読込（設計）

## 1. 要約

この文書は、利用者が手元で起動した OpenAI 互換のサーバー（`/v1/chat/completions`）へ接続し、文を送って本文を受け取る通信部分の設計です。接続先はこの機器のループバックだけに限り、外部へは通信しません。実装は `core/cmd/mods/train/openai_client.py`（標準ライブラリのみ）です。学習MODの op `openai_compat_generate`（`openai_compat.py`）から使います。

## 2. 目的と範囲

- 目的: Strata 以外の言語モデルランタイムを、同じ形で評価・比較できるようにする。
- 範囲: 一つの文を送り、本文を一つ受け取る（非ストリーミング）。モデルの配布や起動は範囲外です（利用者が起動します）。
- 範囲外: ストリーミング、ツール呼び出し、画像入力、学習。

## 3. 入出力

| 項目 | 内容 |
| --- | --- |
| 接続先 | `http` かつループバック（127.0.0.1・localhost・::1）だけ。それ以外は ValueError |
| 送る本文 | `model`・`messages`（user の一件）・`max_tokens`（1〜4096）・`temperature` 0・`seed`・`stream` false |
| 受け取る本文 | `choices[0].message.content` が文字列であること |
| 失敗 | 接続できない → RuntimeUnavailable、HTTP の誤り・形の違い・応答が大きすぎる → RuntimeFault |

## 4. 試験の方針

- 偽サーバーをループバックの一時ポートで立て、成功・形の違う応答・HTTP の誤り・接続拒否を確かめる（`test_openai_client.py`、9 件）。op の本文・外部接続先・prompt の欠けを `openai_compat_op_test.py`（3 件）で確かめます。
- 接続先の拒否（https・外部ホスト・空・形の誤り）と、本文の検査（温度 0 と seed の固定を含む）を確かめる。
- 実際のサーバーとの接続は、この環境では行わない（外部のモデルを必要とするため）。

## 5. 未決定

- 実際のローカルサーバー（例: llama.cpp の server）との接続の確認は、利用者の環境で行う。
- 応答の `usage` や終了理由（`finish_reason`）は、現時点では読まない。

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
