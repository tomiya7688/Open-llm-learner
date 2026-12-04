# Iterative Usage-Guided Prune / Retrain: 用途別圧縮とモデル系統

> 目的: 用途別の圧縮、Model Family生成、Model BuilderとShellへの組み込み、Artifactの系統を定める。
> 状態: ドラフト
> 最終確認日: 2026-12-04
> 親: [Iterative Usage-Guided Prune / Retrain](iterative-prune-retrain.md)

## 15. Task-specific Compression

Open LLM LearnerではGeneral-purpose能力を必ず維持する必要はありません。

Task-specific deploymentなら、そのTaskで使わない能力を積極的に削れます。

例:

```text
General Code Model
  ↓ profile on config-edit tasks
Task-specialized compact model
```

これはGeneral-purpose LLM compressionとは別Profileです。

## 16. Model Family Generation

一つの大Modelから複数Sizeを派生できます。

```text
Base 3B
 ├─ 2B
 ├─ 1B
 ├─ 500M
 └─ 200M
```

各Artifactは:

- source parent;
- prune strategy;
- profile dataset;
- recovery training;
- evaluation;

を記録します。

## 17. Model Builder UI

Training Method / Pipelineで:

```text
Compression

[ ] Iterative Prune + Retrain

Target
  ○ Parameter count
  ○ Artifact size
  ○ RAM
  ○ VRAM
  ○ Latency

Profile Dataset
  [ Deployment-like validation set ]

Strategy
  [ Safe Auto ]

Quality floor
  [ 98% of baseline ]
```

Advanced:

- prune axes;
- cycle prune rate;
- max cycles;
- protected structures;
- importance method;
- teacher distillation;
- recovery method.

## 18. Shell

概念的には:

```text
ollm model compress <project>
ollm model profile <artifact>
ollm model prune <artifact>
ollm model recover <artifact>
```

実際のCommand名はCLI実装時に確定します。

## 19. Training Pipeline integration

`training-pipeline`のStageとして:

- profile;
- prune;
- compact;
- recover;
- evaluate;
- promote;

を利用できます。

CycleはFlow/Training Pipelineで表現します。

## 20. Artifact lineage

圧縮ModelはParentを記録します。

```json
{
  "parent": "artifact://model-1b",
  "transformation": {
    "type": "iterative_structured_prune",
    "cycle": 3
  }
}
```

これにより:

- lineage表示;
- rollback;
- model family export;
- reproduction;

が可能です。

## 21. Runtimeとの関係

CompressionとStreamingは別です。

### Compression
Modelそのものを小さくする。

### Streaming
Modelを小さくせず、Memoryへ分割して載せる。

両方組み合わせ可能です。

```text
Large Model
 -> iterative compression
 -> Smaller Model
 -> layer streaming if still needed
```
