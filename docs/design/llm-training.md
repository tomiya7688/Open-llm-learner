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

## 13. 拡散（テキスト）

要約: 文章を左から 1 語ずつ作る自己回帰とは別に、全ての位置を同時に直しながら作る「マスク拡散」を、小さい最小実装として加えます。学習は「伏せた語を当てる」だけで、生成は全部を伏せた列から数回の反復で埋めます。純粋な関数（`core/cmd/mods/train/diffusion_text.py`）に加え、操作（OPS）の `diffusion_train`・`diffusion_generate` に接続しました（U923。train の arch としての接続は範囲外です）。

### 13.1 学習の目的

- 吸収状態（マスク）の離散拡散を採ります。語彙に伏せ用の語 `MASK`（id は語彙の大きさ V）を 1 つ足し、モデルの出力は V+1 に広げます。
- 1 step は、列ごとに伏せる割合 t を (0, 1] の一様乱数で引き、各位置を確率 t で `MASK` に置き換えます。損失は伏せた位置だけの交差エントロピーを 1/t で重み付けして平均します（変分下界の重み。t が小さい時は伏せが少なく当てやすいので重みを大きくします）。伏せた位置が 0 になる列は、少なくとも 1 か所を伏せます。
- 判断の理由: 連続値の拡散より、語（離散）にそのまま使えて実装が小さく、既存の語彙・交差エントロピーをそのまま使えるためです。

### 13.2 ノイズの与え方

- 前向きの過程は「語を確率 t で `MASK` にする」だけです。語を別の語に置き換えるノイズは使いません（誤った語が混ざらず、伏せた位置が明確です）。
- t の下限は 1e-3 とし、1/t の重みが発散しないようにします。乱数は呼び出し側が渡す `torch.Generator` で決め、同じ種なら同じ結果になります。

### 13.3 生成の手順

1. 長さ L の列を全て `MASK` にします。
2. steps 回繰り返します。モデルで全位置の確率を出し、伏せている位置ごとに最も確からしい語（または温度つきの抽出）と、その確信度を得ます。
3. 反復 i の終わりに「埋まっている位置の数が L × i / steps」になるよう、確信度の高い順に確定します。確定済みの位置は変えません。
4. 最後の反復で全ての位置が埋まります。返す列の長さは、指定した L と必ず等しくなります。

### 13.4 自己回帰との違い

| 項目 | 自己回帰 | 拡散（テキスト） |
|---|---|---|
| 注意の向き | 因果（左だけ） | 双方向（全位置） |
| 生成の回数 | 長さ L 回の順次の計算 | steps 回（L より小さくできる） |
| 長さ | 終端の語で決まる | 先に L を決める |
| 学習の目的 | 次の語 | 伏せた語 |
| 欠点 | 逐次で並列にできない | 長さが固定・小さい規模では品質が低い・KV キャッシュが使えない |

### 13.5 資源（小さい環境で動く規模）

- 最小実装のモデルは、埋め込み・位置・双方向の Transformer 符号化器 2 層・出力の線形層で、d_model 32・文脈 32 程度なら数万パラメータで、CPU の数十 ms で 1 step が終わります。
- 生成の費用は steps 回の全位置の前向き計算です。steps を L の 1/4 程度にすると、自己回帰より前向きの回数が少なくなりますが、1 回あたりは全位置を計算します。長い文脈では 1 回あたりの費用が長さの 2 乗で増えるため、文脈は小さく保ちます。

### 13.6 範囲外と未解決

- 接続した事実（U923）: テキストの拡散は、操作（OPS）の `diffusion_train`（学習）と `diffusion_generate`（生成）に登録しました。学習の結果は out_dir に `model.pt` と `config.json`（arch は diffusion）として保存し、生成は保存された成果物を読み込んで行います。不正な入力は InputError で拒否します。
- 今回も範囲外のままのもの: train の arch としての接続（既存の学習の arch の表には入れません）、チェックポイント・評価。GGUF の書き出しは対象外のまま拒否します（llama.cpp の GGUF は因果の言語モデルだけで、拡散は写せません。gguf-quantization-distribution.md の U922 を参照）。
- 未解決: 確信度以外の確定の順序（ランダム・再マスク）、長さの可変、実際のデータでの品質の測定。
