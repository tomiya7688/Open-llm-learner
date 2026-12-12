# Iterative Usage-Guided Prune / Retrain

> 状態: ドラフト
> 最終確認日: 2026-12-04

Status: **draft**

## 1. 目的

Open LLM Learnerは、Modelを一度学習して終わりにせず、

```text
Train
 -> Profile
 -> Prune
 -> Retrain
 -> Evaluate
 -> Profile
 -> Prune
 -> Retrain
 -> ...
```

と繰り返し、小さなModelへ縮めていくTraining PipelineをFirst-classで扱います。

狙いは:

- 学習済みModelから不要な構造を見つける;
- 実際にほとんど寄与しない経路を削る;
- Modelを物理的に小さくする;
- 小さくなったModelを再学習して性能を回復する;
- 次のCycleでは学習・推論Costそのものを下げる.

これは単なるPost-training compressionではなく、**Model creation loopの一部**です。

## 2. 基本Pipeline

```text
Initial Model
    ↓
Train / Pretrain
    ↓
Usage Profile
    ↓
Importance Score
    ↓
Candidate Prune Plan
    ↓
Structural Compaction
    ↓
Recovery Retraining
    ↓
Evaluation Gate
   / \
accept rollback
  |
  v
Next Cycle
```

終了条件:

- target parameter count;
- target RAM/VRAM;
- target latency;
- target artifact size;
- quality floor;
- no further safe reduction;
- max cycles.

## 3. 「使われない経路」の意味

Architectureによって意味が違います。

### Dense Transformer

Dense Transformerでは通常、ほぼ全WeightがForward計算へ参加します。

したがって「使われない」は単純なcall countではなく:

- activation magnitude;
- activation frequency;
- attention head contribution;
- MLP neuron/channel contribution;
- gradient sensitivity;
- ablation impact;
- learned gate/mask score;
- output reconstruction error;

等から評価します。

削除候補の単位:

- Attention Head;
- Head Group;
- MLP neuron/group;
- hidden dimension;
- layer/block;
- embedding dimension;
- structured channel group.

実際のSpeed/Memory削減を狙う場合、まず**構造Pruning**を優先します。

個々のWeightを0にするUnstructured sparsityは、対応Sparse Kernel/RuntimeがなければParameter数だけ減って実計算が減らないことがあります。

### MoE

MoEでは実際のRoutingがあるため:

- expert routing frequency;
- gate probability/weight;
- expert activation strength;
- expert output contribution;
- expert redundancy;

を直接利用できます。

削除候補:

- Expert;
- Expert group;
- Shared/Routed expert allocation;
- Router path.

MoEでは「ほとんど選ばれないExpert」という利用統計が特に分かりやすいですが、単純なFrequencyだけで削るとは限りません。

### 実装状況（U526・U527）

- `structured_prune` は、FFN のチャネルに加えて `head_ratio`（注意の頭を削る割合）と `importance`（`norm` か `activation`）を受け付けます。頭の剪定は qkv の頭の行と proj の対応する列を 0 にします。`activation` は数バッチの活性化の平均の大きさの小さい順に削ります。既定（`head_ratio` 0・`norm`）は従来と同じ結果です。
- `prune_rounds`（`prune.py`）は、非減少の割合の列 `ratios` に沿って剪定→回復を最大 8 ラウンド回し、ラウンドごとの割合・0 の割合・回復前後の損失を `rounds.json` に記録します。
- 入口への登録（U546）: `prune_rounds` を trainer の op 表（`OPS`）と Go の `main.go` の handler 表に登録しました。空の要求の拒否は `op_entry_reject_test.go`、op 表の登録と呼び出しは `test_prune_rounds_op.py` で確かめます。

## 子文書

| 文書 | 何が分かるか | 対応する節 |
| --- | --- | --- |
| [利用状況・重要度の測り方](iterative-prune-retrain-usage-and-scoring.md) | Usage Profileと重要度スコアで、どの構造を残し・剪定するかを決める方法を定める。 | §4〜7 |
| [回復学習・品質ゲート・ロールバック](iterative-prune-retrain-recovery-and-quality.md) | 剪定後の回復学習、品質ゲート、ロールバック、剪定率と保護構造の扱いを定める。 | §8〜14 |
| [用途別圧縮とモデル系統](iterative-prune-retrain-applications.md) | 用途別の圧縮、Model Family生成、Model BuilderとShellへの組み込み、Artifactの系統を定める。 | §15〜21 |
| [成功条件・継続学習・保持契約](iterative-prune-retrain-evaluation-and-retention.md) | 成功条件、既存研究との関係、継続学習の重さ対策、Retention Contract、将来のRegrowthを定める。 | §22〜30 |

節番号は分割前と同じにしてあり、他文書からの参照を変えずに済むようにしている。
