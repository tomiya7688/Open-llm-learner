# LLM学習設計

> 目的: LLMをFirst-class Model Recipeとして学習する設計を定める。
> 状態: ドラフト
> 最終確認日: 2026-12-04

Status: **draft**

LLMはOpen LLM Learnerの重要なFirst-class Model Recipeです。
ただし他のTask Modelと同じModel Builder / Training MOD基盤を利用します。

## 1. LLM Recipe

代表的な出力Capability:

- `model.text.generate`;
- optional structured generation capability.

代表Architecture:

- Decoder-only dense Transformer;
- Decoder-only MoE Transformer;
-将来の非Transformer/Hybrid Language Model.

## 2. Pretraining from scratch

必要要素:

- tokenizer / vocabulary;
- architecture config;
- corpus;
- sequence packing;
- causal language modeling objective;
- optimizer/schedule;
- checkpoint;
- evaluation.

Model Builderは簡単設定とAdvanced設定を分けます。

簡単設定では:

- target model scale;
- context target;
- dense/MoE;
- available resource.

からRecipeがresolved architectureを提案できます。

## 3. Continued Pretraining

既存Base ModelへDomain Corpusを追加学習します。

出力は新しいFull Weight Artifactまたは対応Recipeが許せばAdapter系Artifactです。

## 4. Supervised Fine-tuning / Instruction Tuning

Dataset例:

```json
{
  "instruction": "質問",
  "input": "追加Context",
  "output": "期待応答"
}
```

Chat形式DatasetもTask Mappingで同じ内部Contractへ変換できます。

## 5. Full Fine-tuning

Base Weightを更新します。

要件:

- checkpoint/resume;
- metrics;
- cancellation;
- portable final artifact;
- Resource Preflight;
- optional Partitioned Streaming mode.

## 6. LoRA / Adapter

設定:

- rank;
- alpha;
- target modules;
- dropout等のRecipe-specific options.

通常LoRAとStreamed LoRAは同じAdapter Artifact契約へ揃えます。

## 7. Quantized / Low-memory Adapter Training

Baseを低精度/低Memory表現で扱いAdapterを学習するRecipeを追加可能にします。

特定Library名をCore仕様には入れません。

## 8. Preference Optimization

Instruction-following LLM向けに:

- chosen/rejected;
- ranking;
- reward/judgment;

Datasetを利用するTraining Stageを追加可能にします。

AlgorithmはMOD側です。

## 9. MoE

Model Builderでは:

- target_total_parameters;
- target_active_parameters;

を別々に指定します。

Advancedで:

- expert count;
- top-k;
- shared experts;
- router;
- load balancing;
- expert dimensions;

等をoverrideできます。

### 実装状況（U545）

`core/cmd/mods/train/moe.py` と trainer の `arch="moe"` で実装しました。

- 指定は `moe` の辞書です。`target_total_parameters` と `target_active_parameters` の両方、または `experts` と `expert_hidden` の直接指定のどちらかが必要です。`top_k`（既定 2）、`shared_experts`（既定 0）、`aux_coef`（既定 0.01）で上書きできます。
- 目標から指定する時は、expert 数（top_k+1 から 64）を走らせ、expert の幅を総数に合わせて丸め、有効数が目標に最も近い組を選びます。総数は expert の幅の丸め分だけ目標と差が出ます。
- 有効パラメータ数は、固定部分（埋め込み・出力層・注意・正規化）と router と、選ぶ k 個と共有 expert の重みの合計です。
- router は softmax の後に上位 k 個を選び、選んだ重みを合計 1 に再正規化します。負荷の偏りは Switch 形式の損失 `aux_loss()` で測ります。学習ループへの足し込みは U581 で実装しました。
- 学習ループ（U581）: trainer は交差エントロピーの直後に `moe.with_aux(model, loss)` で `aux_loss()`（係数 `aux_coef` 掛け、層の平均）を損失に足してから逆伝播します。`aux_coef` が 0 の時と MoE 以外のモデルは損失をそのまま返し、従来と同じです。足し込みは fp32 で、検証用の損失（evaluate_loss）には足しません。
- 拒否する入力は、空の experts、top_k が experts を超える指定、総数以上の有効数、固定部分以下の有効数、未知のキー、arch が moe 以外での指定です。

## 10. Low-memory execution

推論:

```text
Resident
 -> CPU Offload
 -> Layer Streaming
 -> Expert Streaming
```

学習:

```text
Resident Training
 -> Partitioned Streaming Training
```

Resource Governorのbudget内でRuntime/Training MODがplanを解決します。

## 11. Evaluation

LLM Evaluationは単一指標に固定しません。

Projectは:

- held-out loss;
- task-specific evaluation;
- generation tests;
- structured tests;
- downstream Agent tests;

を組み合わせられます。

## 12. Export

LLM Training後も:

- Weight Export;
- Runtime Export;
- Package Export;

を分離します。

Safetensors等のCanonical Weightを保持し、GGUF/AirLLM等は派生Runtime Artifactとして扱います。
