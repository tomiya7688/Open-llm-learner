# Method Provider Contract
> 目的: Method Provider の共通契約を定める設計書。Task を Transformer や LLM に固定せず、Model Builder が手法を比較できるようにする。
> 状態: 草案
> 最終確認日: 2026-12-08

## 要約

Method Provider の共通契約を定める設計書。Task を Transformer や LLM に固定せず、Model Builder が手法を比較できるようにする。草案のため、内容は今後の設計で変わりうる。

Status: **draft**

## 1. 目的

Taskを実現する方法をTransformer/LLMに固定しないため、Model Builderが比較できる共通のMethod Provider契約を定義します。

Methodは必ずしも学習Modelではありません。

例:
- Rule / Template
- Search / Retrieval
- Classical ML
- CRF / N-gram
- CNN / RNN / GRU / LSTM
- State Space / Hybrid
- Transformer
- LLM
- External capability

## 2. TaskとMethodとRecipe

```text
Task = 何をしたいか
Method = どういう方式で実現するか
Recipe = その方式を具体的にどう構築するか
```

例:
```text
Task: 種類を判定する

Method candidates:
  Rule
  Linear Classifier
  GRU Classifier
  Transformer Encoder

Recipe:
  official.recipe.tfidf-logistic
  official.recipe.gru-classifier-small
  official.recipe.encoder-classifier-small
```

## 3. Provider declaration

Providerは少なくとも以下を宣言します。

- id / version
- supported tasks
- input/output contract
- build kind
- recipe candidates
- resource characteristics
- deterministic characteristics
- runtime capabilities
- export compatibility
- localized beginner explanation

## 4. Build kind

Methodは作成方法を宣言します。

- none: 学習不要
- build: index/dictionary等を構築
- fit: statistical fitting
- train: neural training
- adapt: existing modelへadapter/fine-tuning
- external: 外部Systemを利用

Coreは各Algorithmの意味を理解しません。

## 5. Resource characteristics

Recommendationに使うため、厳密値が不明でもResource Classを宣言できます。

例:
```json
{
  "memory": "very_low",
  "training_cost": "low",
  "latency": "low",
  "artifact_size": "small"
}
```

実測値が得られた場合はEvaluation/Benchmark Artifactを優先します。

## 6. MethodはMODから追加可能

Community MODは独自Method Providerを登録できます。

CoreへArchitecture固有コードを追加しません。

## 7. Provider selection

Recommendation EngineはProvider declarationとProject constraintsを比較します。

選択後はProvider IDとRecipe ID、選択理由をResolved Decisionとして保存します。

## 8. 非Neural Artifact

Model Artifact Lifecycleはtensor weightだけを前提にしません。

Artifactは例えば:
- sparse linear weights
- vocabulary/statistics
- CRF parameters
- search index
- dictionary
- neural weights

を持てます。

## 9. 原則

> Method Providerは「言語処理を実現する方式」のPlugin境界であり、「ニューラルモデルの種類」の一覧ではありません。