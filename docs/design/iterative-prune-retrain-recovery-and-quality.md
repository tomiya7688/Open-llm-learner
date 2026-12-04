# Iterative Usage-Guided Prune / Retrain: 回復学習・品質ゲート・ロールバック

> 目的: 剪定後の回復学習、品質ゲート、ロールバック、剪定率と保護構造の扱いを定める。
> 状態: ドラフト
> 最終確認日: 2026-12-04
> 親: [Iterative Usage-Guided Prune / Retrain](iterative-prune-retrain.md)

## 8. Recovery Retraining

削除直後は性能が落ちる可能性が高いため、再学習します。

方法:

- same training objective;
- task-specific supervised training;
- continued pretraining;
- SFT;
- LoRA/Adapter recovery;
- full-weight recovery;
- Knowledge Distillation.

## 9. Pre-prune ModelをTeacherにする

Prune直前のModelをTeacher snapshotとして保存できます。

```text
Model N
  ├─ Teacher snapshot
  ↓
Prune
  ↓
Smaller Model N+1
  ↓
Distill from Model N
```

これにより元ModelのOutput distributionやTask behaviorを小型Modelへ戻しやすくします。

Teacher snapshotは次Cycle完了後に保持/削除を選択できます。

## 10. Iterative Compression

一度に50%削るより、小さな割合を複数Cycleで削るStrategyを提供できます。

例:

```text
1.0B
 -> 900M
 -> 780M
 -> 650M
 -> 520M
```

各Cycleで:

1. profile;
2. prune;
3. recover;
4. evaluate.

を行います。

後半CycleほどModelが小さいため、Recovery Training Costも下がります。

## 11. Quality Gate

Cycleを採用する条件をProjectで設定します。

例:

```json
{
  "max_quality_drop": 0.02,
  "min_parameter_reduction": 0.08,
  "max_latency_ms": 100,
  "max_ram_bytes": 1073741824
}
```

EvaluationはTask-specificです。

LLMなら:

- held-out loss/perplexity;
- downstream benchmark;
- generation tests.

Code Modelなら:

- compile;
- unit tests;
- exact edit correctness.

Classifierなら:

- accuracy/F1/calibration.

## 12. Rollback

Evaluation Gateを通らないCycleは:

```text
Candidate compressed model
 -> reject
 -> previous Canonical restored
```

Profile情報自体は分析用Artifactとして保持可能です。

## 13. Adaptive Prune Rate

Cycleごとに削除割合を固定する必要はありません。

例:

- quality margin大 -> prune率を上げる;
- quality drop大 -> prune率を下げる;
- sensitive layer ->保守的;
- redundant layer ->積極的.

Strategy MODが決めます。

## 14. Protected Structures

利用者/Recipeは削除禁止領域を指定できます。

例:

- embedding;
- output head;
- safety classifier head;
- specific experts;
- first/last layers;
- domain-critical module.
