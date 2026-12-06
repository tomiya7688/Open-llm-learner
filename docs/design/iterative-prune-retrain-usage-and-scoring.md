# Iterative Usage-Guided Prune / Retrain: 利用状況・重要度の測り方

> 目的: Usage Profileと重要度スコアで、どの構造を残し・剪定するかを決める方法を定める。
> 状態: ドラフト
> 最終確認日: 2026-12-04
> 親: [Iterative Usage-Guided Prune / Retrain](iterative-prune-retrain.md)

## 4. Usage Profile

Pruning前にCalibration / Usage Profile Datasetを流します。

Profile DatasetはTraining Datasetと同一である必要はありません。

重要なのは本番用途を代表することです。

例:

### General LLM
- general corpus;
- instruction tasks;
- code;
- reasoning;
- target deployment domains.

### Game Help Model
- actual help questions;
- common game states;
- rare but important questions.

### Code Model
- supported languages;
- common edit types;
- error cases;
- edge-case functions.

## 5. Profile Biasを避ける

特定DatasetだけでProfileすると、そのDatasetで使わない能力を誤って削る危険があります。

そのためProfileは:

- domain-balanced sampling;
- rare-case quota;
- protected task set;
- validation set;
- user-provided production traces;

を組み合わせられます。

「今ほとんど使わない」と「不要」は同義ではありません。

## 6. Importance Score

Pruning MODは複数指標を利用可能です。

例:

```text
importance =
  activation_score
  × sensitivity_score
  × task_coverage_weight
```

あるいは複数MetricをPareto比較しても構いません。

CoreはScore式を理解しません。

Pruning Strategy MODが実装します。

## 7. Pruning単位と実際の小型化

Pruning後はMaskを残すだけではなく、可能ならModel構造を再構成します。

例:

```text
32 attention heads
 -> 24 heads

MLP width 11008
 -> 8192

32 layers
 -> 28 layers
```

その結果:

- Parameter count低下;
- Weight Artifact縮小;
- Training step cost低下;
- Runtime memory低下;
- 対応RuntimeではLatency低下;

を期待できます。
