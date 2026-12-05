# Strata導入機の使い方（利用者向けの手順）

> 目的: 利用者が、Strataへの接続とプリセットのインストールを、自分の環境で確かめる手順を示す。
> 状態: ドラフト
> 最終確認日: 2026-12-04
> 関連: [Strata連携Runtime MOD（導入機）](../../docs/design/strata-runtime-adapter.md)

この導入機は、Strataを同梱しません。先にStrataを公式手順で導入してください。Strataの導入先と手順は、Strataの公式ドキュメントに従います。

## 手順

1. **Strataを導入し、起動する。** 既定の接続先は `http://127.0.0.1:8080` です。
2. **Strataの起動を確かめる。**

   ```text
   python3 tools/strata_adapter/cli.py status
   ```

   `状態:` と `モデル:` が表示されれば、接続できています。「接続できません」と出る場合は、Strataが起動しているか、接続先が合っているかを確かめてください。
3. **APIキーを使う場合**（Strataの外部公開を設定した時だけ）は、環境変数で渡します。ファイルには保存しません。

   ```text
   export STRATA_API_KEY=（あなたのキー）
   ```

4. **プリセットのモデルを確かめる。** 取得はしません。取得先とライセンスを表示します。

   ```text
   python3 tools/strata_adapter/cli.py preset-install presets/models/ornith-1.5-35b-a3b-gguf-q8.model-preset.json --dest ./models
   ```

5. **問題がなければ取得する。** `--download` を付けると、取得して保存します。既存のファイルは上書きしません。大きなファイルがあるので、先に保存容量を確認してください。

   ```text
   python3 tools/strata_adapter/cli.py preset-install presets/models/ornith-1.5-35b-a3b-gguf-q8.model-preset.json --dest ./models --download
   ```

6. **生成を試す。**

   ```text
   python3 tools/strata_adapter/cli.py chat "こんにちは" --max-tokens 512
   ```

## 確認した内容（2026-12-04、CPU環境）

- Strata（`strata serve`、Inkling-2-Mini SQ-10、CPU）を起動し、`status` で `状態: ok` と `モデル: inkling-2-mini` を確認しました。
- `chat "一言で挨拶してください。" --max-tokens 512` で「こんにちは。」の応答を受け取りました。
- `--max-tokens` が小さいと、Inkling は思考に上限を使い切って本文が空になります。その時は Strata が上限を上げるよう案内します（512で確認）。
- 入力と出力の合計が、Strataのコンテキスト上限を超える時は、送る前に止めて「送信していません」と表示します。
- 応答が時間内に返らない時は、「時間内に返りませんでした」と表示します。CPU実行は生成に時間がかかるため、`--timeout`（既定600秒）で長さを変えられます。
- Inkling の起動には、トークナイザの `vocab.json` が必要です。`tokenizer.json` と `chat_template.jinja` から変換して作りました（手順は未整理）。
- `モデル:` の名前は、Strataの実行設定 `model_name` で決まります。未指定だと既定名 `qwen3.8-flash-next` になるため、Inkling では `inkling-2-mini` を設定しました。

## 別のランタイムでの確認（2026-12-04、llama.cpp、CPU）

- Strataのこの環境には、GGUFを配信するサーバのビルド定義がないため、Ornith-1.5-35B-A3B（Q8_0、約37GB）は llama.cpp の `llama-server`（CPU）で動かしました。Strataでの確認ではありません。
- `preset-install --download` で、プリセットの取得（約37GB）を最後まで行い、`.part` からの改名まで確かめました。
- `status` は `状態: ok` を返しました。`chat` は、推論モデルの思考で本文が空になる例があり、導入機は「上限を大きくして再試行してください」と案内するようにしました（1024で本文「こんにちは！」を確認）。
- 数えるAPI（`/v1/messages/count_tokens`）の有無にかかわらず、送信の前確認は成り立ちます。

## 確認の状況（2026-12-04時点）

| 対象 | 実行環境 | 状況 |
| --- | --- | --- |
| Inkling-2-Mini（SQ-10）の `status` と `chat` | Strata、CPU | 確認済み |
| Ornith-1.5-35B-A3B（Q8_0）の取得、`status`、`chat` | llama.cpp（`llama-server`）、CPU | 確認済み（Strataではない） |
| Qwen3.6-35B-A3B（Q8_0）の取得（SHA-256照合）と `llama-server` での応答 | llama.cpp（`llama-server`）、CPU | 確認済み（Strataではない）。取得ファイルはpresetのSHA-256と一致し、日本語の短い応答を確認 |
| GGUFモデルをStrataで動かす | Strata、Linux CPU | 未対応（調査済み）。Strataのソースのビルド定義（`engine/CMakeLists.txt`）を確認した結果、GGUFを配信する実行ファイルは無い。`strata-gguf`（読み取りの検査）・`strata-dequant`・`strata-plan` は配信しない。GGUFのエンジン `strata-hy4` は CUDA または HIP（GPU）向けで、既定では無効。CPUで配信するには、エンジンの実装が必要 |
| Qwen3.8-Flash-Next（Q8_0） | - | 未確認。取得サイズが約190GBあり、この環境には入らない |
| GPU（CUDA・HIP）での動作 | - | 未確認 |

手順が合わない時は、表示された文言と、Strataのバージョン（`strata --version`）を控えて報告してください。

## 試験（開発者向け）

Strataを使わず、模擬サーバーで接続部分を確かめます。

```text
python3 -m unittest discover -s tools/strata_adapter -v
```
