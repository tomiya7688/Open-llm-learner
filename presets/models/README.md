# 基底モデルのプリセット

> 目的: 外部ランタイム（Strata等）で読み込む基底モデルのプリセットと、そのライセンスを一覧する。
> 状態: 採用
> 最終確認日: 2026-12-04

本プロジェクトは基底モデルを再配布しない。各プリセットの `base_model.source`（取得元）から、利用者がインストール補助で取得する。ライセンスは、利用者が従うものとして表示する。

## 一覧

| プリセット | 基底モデル | 取得元 | ライセンス | 確認 |
| --- | --- | --- | --- | --- |
| `qwen3.6-35b-a3b-gguf-q8.model-preset.json` | Qwen3.6-35B-A3B（unsloth GGUF、Q8_0） | huggingface.co/unsloth/Qwen3.6-35B-A3B-GGUF | Apache-2.0 | 公開APIのタグ |
| `ornith-1.5-35b-a3b-gguf-q8.model-preset.json` | Ornith-1.5-35B-A3B（ornith-ai GGUF、Q8_0） | huggingface.co/ornith-ai/Ornith-1.5-35B-A3B-GGUF | MIT | 公開APIのタグ |
| `qwen3.8-flash-next-gguf-q8.model-preset.json` | Qwen3.8-Flash-Next（unsloth GGUF、Q8_0、6ファイル） | huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF | qwen-community-1.0（独自ライセンス） | 公開APIのタグ |

## 取得元が複数ファイルの場合

`base_model.source` はURLの配列にできます。配列の順に取得し、すべて保存できた時だけ完了とします。既存のファイルがあれば、取得の前に止まります。

## 注意

- `recipe` は `runtime-reference`（学習を含まない参照用）。このレシピは、まだ `model-recipes` に定義していない。
- Q8_0は大きいファイルです。Qwen3.8-Flash-Nextの125BモデルのQ8_0は、特に大きいです（取得前に保存容量を確認してください）。

## 検査

プリセットは、対応するJSON Schemaで検査します。

```text
python3 tools/validate_presets.py
```

CIでも同じ検査を行います。接尾辞 `.model-preset.json` は `schemas/model-preset.schema.json`、`.agent-preset.json` は `schemas/agent-preset.schema.json` を使います。

## 取得サイズ（2026-12-04に確認）

取得の前に、ディスクの空き容量を確かめてください。取得元のHTTPヘッダーから読んだ大きさです。

| プリセット | 取得する大きさ |
| --- | --- |
| Ornith-1.5-35B-A3B（Q8_0） | 約37GB（1ファイル） |
| Qwen3.6-35B-A3B（Q8_0） | 約36GB（1ファイル） |
| Qwen3.8-Flash-Next（Q8_0） | 約190GB（6分割。1分割あたり約34〜54GB） |

Qwen3.8-Flash-Next は、取得の大きさが大きいため、大きな空き容量のある環境で行ってください。
