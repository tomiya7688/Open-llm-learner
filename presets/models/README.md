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

## 見送ったもの

- **Qwen3.8-Flash-Next（unsloth GGUF）**: ライセンスは独自（qwen-community-1.0）。本体のファイルはシャード（分割ファイル）で、`preset-install` は1ファイルのURLだけを扱うため、今は取得できない。分割ファイルに対応したら追加する。

## 注意

- `recipe` は `runtime-reference`（学習を含まない参照用）。このレシピは、まだ `model-recipes` に定義していない。
- Q8_0は大きいファイルです。取得前に保存容量を確認してください。
