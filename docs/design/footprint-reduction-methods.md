# 容量軽量化の手法と投入段階

> 目的: 学習・保存・配布・実行の各段階で使える容量軽量化の手法を一覧し、どの段階に入れるかを定める。
> 状態: ドラフト
> 最終確認日: 2026-12-04
> 関連: [学習段階](training-stages.md)、[Model Size / Resource Budget](model-size-and-budget.md)、[Evaluation](evaluation.md)、[ADR-0009](decisions/0009-footprint-reduction-as-standard-stage.md)

Status: **draft**

## 1. 目的と原則

本プロジェクトは、モデルの容量（ディスク・RAM・VRAM）を減らす手法を、学習と配布の標準段階に入れます。軽量化は後付けの作業にしません。

原則:

1. **計測してから採用する**。圧縮前後で、同じ[Evaluation Contract](evaluation.md)による品質、サイズ、RAM/VRAM、速度を記録する。
2. **一つずつ適用する**。複数の手法を同時に入れると、品質低下の原因が分からなくなる。
3. **保証範囲を明記する**。試験済みの組み合わせと、設計上可能なだけの組み合わせを分ける（[ADR-0004](decisions/0004-no-architecture-size-limit.md)）。
4. **Strataを前提にしない**。手法は本プロジェクトの標準として定義し、特定の実行環境に依存しない。

## 2. 手法一覧

| 手法 | 減らすもの | 投入段階 | 関連設計 |
| --- | --- | --- | --- |
| LoRA / Adapter学習 | 学習時のVRAMと保存容量（差分だけ保存） | 学習 | [学習方式](training-methods.md) |
| 4bit基底＋LoRA（QLoRA型） | 学習時のVRAM | 学習 | [学習方式](training-methods.md) |
| 蒸留（小型Studentへ） | モデル全体のParameter数 | 学習 | [Teacher / Distillation](distillation-and-teacher.md) |
| 剪定と再学習 | Parameter数（構造ごと削る） | 学習 | [反復Prune / Retrain](iterative-prune-retrain.md) |
| 容量の再配分 | 同じ予算の中で、役立つ容量へ配分 | 学習 | [Capacity Recycling](capacity-recycling.md) |
| Tokenizer・語彙の縮小 | Embeddingの容量 | 学習（Tokenizer設計時） | [Tokenizer](tokenizer-and-text-representation.md) |
| 量子化（学習後） | 保存容量とRAM/VRAM | 配布（Weight Export / Runtime Export） | [GGUF量子化の配布設定](gguf-quantization-distribution.md) |
| KV Cacheの量子化 | 推論時のメモリ（学習器の生成部は U531 で `_sample_ids` の `kv_dtype="int8"` に対応。既定は float のまま） | 実行（Runtime設定） | [Runtime Capability Contract](runtime-capability-contracts.md) |
| MoE Expert の入れ替え・mmap読み込み | RAM/VRAMに常駐させる量 | 実行（Runtime） | [低メモリ・ストリーミング](../low-memory-streaming-runtime.md) |
| レイヤー単位のストリーミング | 同時に読み込む層の量 | 実行（Runtime） | [低メモリ・ストリーミング](../low-memory-streaming-runtime.md) |
| 文脈の絞り込み | 入力の長さ | 入力 | [Contextと構造化Input](context-and-structured-input.md) |

## 3. 投入段階

| 段階 | 入れる手法 | 入る場所 |
| --- | --- | --- |
| 学習 | LoRA、蒸留、剪定、容量再配分、語彙の縮小 | [Training Stage Pipeline](training-stages.md) の一段として定義する |
| 配布 | 量子化、形式の変換 | Weight Export / Runtime Export の設定として選ぶ |
| 実行 | KV量子化、Expert入れ替え、レイヤー・ストリーミング | Runtime MODの設定として選ぶ |

学習段階では、Model Recipeが軽量化の段を持ちます。配布段階では、利用者が量子化の水準を選び、サイズと品質を並べて確認します。

## 4. 採用の判断

手法の採用は、次の表で判断します。

| 観点 | 確認すること |
| --- | --- |
| 品質 | Evaluation Contractの結果が、基準を満たすか |
| 容量 | ディスク、RAM、VRAMの実測値 |
| 速度 | 生成速度と初回応答時間 |
| 再現性 | 同じ設定で同じ結果になるか |
| 保証範囲 | 試験済みか、設計上可能なだけか |

## 5. 決めたこと・未解決事項

決めたこと（2026-12-04）:

- **量子化の形式**: 第一版は、配布段階の量子化をGGUFに限る。GGUFは[GGUF量子化の配布設定](gguf-quantization-distribution.md)と合わせる。他の形式は、需要が出た時に追加する。
- **手法の組み合わせの順序**: 剪定と再学習を先に行い、量子化は配布段階の最後に行う。量子化の後に重みを変えると、品質の確認をやり直す必要があるため。
- **低ランク分解（SVDなど）**: 第一版の手法には入れない。効果と品質の確認方法が、まだ決まっていないため。

未解決事項:

- 組み合わせの順序を、実際の測定（品質と容量）で確かめる方法。

## 語彙の縮小の実装（U532）

`core/cmd/mods/train/vocab_shrink.py` の `vocab_shrink` は、BPE の成果物から使われない統合を落とした派生を別のフォルダに作ります。

- 評価文を符号化し、使われた語彙の番号を数えます。使われた統合と、その材料になる統合、およびバイト語彙（256）だけを残し、番号を振り直します。
- `tok.weight`・`head.weight`・`head.bias` の行を残した番号だけに選び直し、`config.json`（`vocab_merges`・`vocab_size`）と `tokenizer.json` を書き換えます。記録は `vocab_shrink.json` です。
- 保存は原子的で、正本は変えません。出力先が正本と同じ時は拒否します。バイト語彙の成果物は縮められません。
- 評価文に無い語彙は落ちるため、評価文は使う場面を代表させます。落とした分の品質は、評価で確かめます。
- 試験は `test_vocab_shrink.py` です。
