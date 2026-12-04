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
   python3 tools/strata_adapter/cli.py chat "こんにちは" --max-tokens 64
   ```

## 確認した内容（2026-12-04、CPU環境）

- Strata（`strata serve`、Inkling-2-Mini SQ-10、CPU）を起動し、`status` で `状態: ok` を確認しました。
- `chat "こんにちは…" --max-tokens 64` で応答を受け取りました（速度は確認対象外）。
- 注意: `status` の `モデル:` は `qwen3.8-flash-next` と表示されました。実際に読み込んだのは Inkling-2-Mini です。表示名の出所は未確認です。
- 注意: Inkling の起動には、トークナイザの `vocab.json` が必要です。`tokenizer.json` と `chat_template.jinja` から `vocab.json` を作る変換は、Strataの変換処理を使って作りました。

## 確認していないこと

- 他のモデル（GGUF系のプリセット）での起動と生成。
- 利用者の環境（GPU、別OS）での動作。
- 手順が合わない時は、表示された文言と、Strataのバージョンを控えて報告してください。

## 試験（開発者向け）

Strataを使わず、模擬サーバーで接続部分を確かめます。

```text
python3 -m unittest discover -s tools/strata_adapter -v
```
