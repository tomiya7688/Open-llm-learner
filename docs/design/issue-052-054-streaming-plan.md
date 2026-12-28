# 層の逐次読込・専門家の入れ替え・LoRA 学習の計画（Issue #52・#53・#54）

> 状態: 実装済み（計画の純粋関数と試験）。重みの読込・GPU の利用・学習は未対応です。

## 要約

本書は、Issue #52（層の逐次読込）・#53（MoE の専門家の入れ替え）・#54（LoRA 学習の計画）を、標準ライブラリだけで作る純粋な計画関数として定めます。

- 層の逐次読込は、実行順の層の名前と先読みの窓の大きさから、step ごとの `load`・`run`・`evict` の列を作ります。
- 専門家の入れ替えは、アクセス列と容量から LRU（最近最も使われていないもの）キャッシュの挙動（ヒット数・ミス数・常駐の鍵）を求めます。
- LoRA 学習の計画は、対象モジュールと rank と step 数から、学習可能パラメータ数を求めます。
- 三つとも、重みを読まず、モデルを読み込まず、学習もしません。結果は辞書と数値だけです。
- 実装は `core/cmd/mods/train/streaming_plan.py`、op の入口は `core/cmd/mods/train/assist_ops_issue_be.py` です。試験は二つのテストモジュールにあります。

## 目的

Open LLM Learner は、VRAM に収まらない大きなモデルを、層単位や専門家単位で少しずつ載せ替えて実行したいと考えています（Issue #52・#53）。その前段として、次の三つを「いつ何を読み、いつ何を捨てるか」の計画として先に確定します。

1. 層を実行順に読み、先読みの窓の分だけ常駐させる計画
2. MoE でルーティングされた専門家を、容量つきの LRU で再利用する挙動
3. LoRA の追加パラメータ数と学習 step 数の見積もり（#54）

計画を先に純粋関数で固定すると、後続の実装（実際の読込や GPU の確保）は、この計画と同じ列を実行するかどうかを試験で確かめられます。

## 対象（Issue #52・#53・#54）

### Issue #52: 層の逐次読込（Layer Streaming）

Issue #52 の「やること」のうち、本書の対象は次の部分です。

- current layer だけを載せ、forward の後に不要になった層を捨てる順序を決める
- optional prefetch（先読み）の窓の大きさを、計画として表す

対象外は、checkpoint の index/split、prepared shard cache、Reference Artifact への束ね、cancel/error 処理です。これらは計画の後に、実行部分として別に扱います。

### Issue #53: 専門家の入れ替え（MoE expert streaming）

Issue #53 の「やること」のうち、本書の対象は次の部分です。

- expert slot/cache の挙動を、LRU の容量つきキャッシュとして表す
- expert evict/reuse（捨てる・再利用する）の回数を数える

対象外は、architecture ごとの expert address/index、router の実行、unsupported checkpoint の fallback、expert 単位の prefetch です。

### Issue #54: LoRA 学習の計画

#54 の対象は、LoRA の学習可能パラメータ数と step 数の見積もりです。学習の実行、optimizer の状態、データの読込は対象外です。

## 仕様（式）

### 層の逐次読込（plan_layer_stream）

入力は、実行順の層の名前の列 `layers`（n 個、名前は空でない文字列で重複なし）と、常駐してよい層の数 `window`（1 以上の整数、現在の層と先読みを含む）です。

step i（0 以上 n 未満）の常駐集合は次のとおりです。

- 常駐(i) = layers[i : i + window]（窓の末尾は n で切り詰める）

各 step の出力は次のとおりです。

- `step` = i
- `run` = layers[i]
- `load`
  - i = 0 のとき: layers[0 : min(window, n)] の全部
  - i ≥ 1 のとき: 窓の末尾に新しく入る層 layers[i + window - 1]。その番号が n 以上なら空
- `evict`
  - i = 0 のとき: 空
  - i ≥ 1 のとき: 窓の後ろに出る層 [layers[i - 1]]

この定義では、どの step でも常駐数は window を超えません（load の直後、evict の直前は window + 1 になり得ますが、evict の後は window 以下です）。各層は一度だけ load され、run の順は入力の順と同じです。

window = 1 のときは先読みがなく、1 層ずつ読んで直前の層を捨てます。window ≥ n のときは、最初の step で全層を load し、以後は load を空にして、通過した層を順に evict します。

### 専門家の LRU キャッシュ（lru_cache）

入力は、アクセス列 `accesses`（文字列の list）と容量 `capacity`（1 以上の整数）です。

- 鍵 k が常駐していれば、hits を 1 増やし、k を最近使った側（末尾）へ移します。
- 常駐していなければ、misses を 1 増やし、k を末尾に入れます。常駐数が capacity を超えたら、先頭（最も古い鍵）を捨てます。

出力は `{"hits": 整数, "misses": 整数, "resident": [鍵]}` です。resident は古い順に並びます。

hits + misses は、accesses の件数と等しくなります。capacity 以上の異なる鍵が連続すると、すべてミスになります。

例として、accesses = [a, b, a, c, b]、capacity = 2 の場合は次のとおりです。

| アクセス | 結果 | キャッシュ（古い順） |
|---|---|---|
| a | ミス | [a] |
| b | ミス | [a, b] |
| a | ヒット | [b, a] |
| c | ミス（b を捨てる） | [a, c] |
| b | ミス（a を捨てる） | [c, b] |

結果は hits = 1、misses = 4、resident = [c, b] です。

### LoRA の計画（plan_lora_steps）

入力は、対象モジュールの list `modules`（各項目は name・in・out を持つ）、rank（1 以上の整数）、steps（1 以上の整数）です。in と out は 1 以上の整数です。

学習可能パラメータ数は次の式です。

- trainable_params = Σ(モジュール m について) rank × (in_m + out_m)

LoRA の A（in × rank）と B（rank × out）の要素数の合計に当たります。

出力は次のとおりです。

- `trainable_params` = 上の式の値
- `per_step_params` = trainable_params（1 step で更新される LoRA パラメータ数）
- `steps` = 入力の steps

例として、モジュール q（in 4、out 8）と v（in 4、out 2）、rank 2、steps 5 の場合は、trainable_params = 2 × (12 + 6) = 36 です。

### 共通の検査

- 整数の項目には真偽値（True・False）を使いません。真偽値は整数として扱わず、ValueError にします。
- 型や値の誤りは、日本語の ValueError にします。
- op の入口（assist_ops_issue_be.py）では、params が辞書でなければ TypeError、必要な項目が無ければ ValueError にします。

### op の入口

`OPS` は次の三つの op 名を持ちます。

| op 名 | 要求の項目 | 結果の項目 |
|---|---|---|
| utility_layer_stream | layers・window | steps |
| utility_expert_cache | accesses・capacity | result |
| utility_lora_plan | modules・rank・steps | plan |

## 試験

試験は標準ライブラリの unittest で、次の二つのモジュールにあります。

- `core/cmd/mods/train/test_streaming_plan.py`: 計画関数の試験（34 件）
  - 層の逐次読込: window = 1・2・全層の窓、実行順、step 番号、単一層、常駐数の上限、各層は一度だけ読まれること、捨てる層は既に読まれていたこと、各種の誤り（window の 0・真偽値・文字列・小数、空の列、tuple、非文字列、空文字、重複）
  - LRU: 基本のヒットとミス、容量 1、同じ鍵の反復、resident の順、空のアクセス、容量 0、tuple、非文字列の鍵
  - LoRA: 式の合計、単一モジュール、rank と steps の 0、空の modules、in の欠落と 0、辞書でない項目、空の name
- `core/cmd/mods/train/test_assist_ops_issue_be.py`: op の試験（12 件）
  - OPS に三つの op 名が登録され、各関数と一致すること
  - 各 op の正しい要求の結果、項目の欠落、値の誤り
  - params が辞書でない時に、三つの op とも TypeError になること

実行は次のとおりです。

```
cd core/cmd/mods/train && python3 -m unittest test_streaming_plan test_assist_ops_issue_be -q
```

結果は OK です（計 46 件）。構文は `python3 -m py_compile streaming_plan.py assist_ops_issue_be.py` で確かめます。

## 未対応

本書の計画は次を行いません。これらは後続の実装で扱います。

- 重みの読込: checkpoint からの層の読み出し、safetensors などの形式の解析、shard の作成は行いません。
- GPU の利用: VRAM の確保、デバイスへの転送、CUDA の同期は行いません。計画は値だけを返します。
- 学習: optimizer の実行、loss の計算、勾配の計算、学習の反復は行いません。LoRA の per_step_params は見積もりです。
- 実際の evict: 計画の evict は「捨ててよい層の列」を示すだけで、メモリの解放は行いません。
- 最後の層の後の残留: run の最後の step の後に常駐している層は、計画では捨てません。実行側で解放を決めます。
- 専門家の routing: router の出力から選ばれた専門家を求める処理は行いません。lru_cache は、与えられたアクセス列だけを扱います。
- prefetch の実行: 窓の先読みは計画の上の列だけで、非同期の読込は行いません。
- MoE の専門家単位の窓: 専門家単位の先読み（#53 の検討事項）は対象外です。
- 重複する LoRA の対象: modules に同じ name が二つあっても、重複は検出せず両方を数えます。
- Reference Artifact・Package への束ね: prepared artifact の管理や source weight digest の保持は対象外です（#52 の後続）。
- キャンセルと例外の回復: 計画の途中で中止する処理は行いません。
- AirLLM 互換: AirLLM の経路は #57・#58 で別に扱います。本書は AirLLM に依存しません。

## 参照

- Issue #52（層の逐次読込）: 本書の対象節を参照
- Issue #53（MoE の専門家の入れ替え）: 本書の対象節を参照
- Issue #54（LoRA 学習の計画）: 本書の対象節を参照
- `docs/low-memory-streaming-draft.md`
- `docs/moe-design-draft.md`
