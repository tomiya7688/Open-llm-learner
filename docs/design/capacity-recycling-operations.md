# Capacity Recycling / Structural Reallocation: 成功条件・失敗時の扱い・Model Builderとの接続

> 目的: 成功条件、失敗とロールバック、圧縮・Streamingとの組み合わせ、Model Builder UI、Artifact系統、設計上の位置づけを定める。
> 状態: ドラフト
> 最終確認日: 2026-12-04
> 親: [Capacity Recycling / Structural Reallocation](capacity-recycling.md)

## 20. 成功条件

Recycling Cycleは以下を比較します。

Old capability:
- protected task quality;
- rare cases;
- regression.

New capability:
- new task score;
- adaptation speed.

Efficiency:
- total parameters;
- training FLOPs;
- peak memory;
- latency;
- artifact size.

Plasticity:
- fresh capacityが実際にgradient/updateを受けているか;
- retained capacityへ過度にupdateが集中していないか.

## 21. Failure / Rollback

新Modelが旧能力を失いすぎた場合:
- ParentへRollback;
- recycle量を減らす;
-別Allocationを使う;
- Focused/Consolidation比率を変える;
- replay/distillationを増やす;
- protected structuresを増やす.

## 22. Compression / Streamingとの組み合わせ

CompressionはModelを小さくする。

Recyclingは固定Budget内でParameterの役割を入れ替える。

StreamingはModelを小さくせずMemoryへ分割して載せる。

三つは組み合わせ可能です。

## 23. Model Builder UI

```text
Continual Learning

Capacity Policy
  ○ Grow freely
  ● Fixed budget recycling
  ○ Compress over time

Total parameter budget
  3.0B

Recycle per cycle
  0.5B

Old capability retention
  [ Protected Tasks ... ]

Fresh capacity training
  Focused phase: 20%
  Consolidation: 80%

Allocation
  [ Safe Auto ]
```

## 24. Artifact Lineage

Recyclingは同じ3BでもTopologyが変わる可能性があるため、ParentとTransformationを記録します。

```json
{
  "parent": "artifact://model-cycle-4",
  "transformation": {
    "type": "capacity_recycling",
    "removed_parameters": 500000000,
    "allocated_parameters": 500000000,
    "cycle": 5
  }
}
```

## 25. 設計上の位置づけ

Continual Training policyを三つに分けます。

```text
A. Grow
   新Capacityを足してModelを大きくする

B. Compress
   不要Capacityを削ってModelを小さくする

C. Recycle
   不要Capacityを削り、同じBudget内で新Capacityへ置換する
```

今回の方式はC. Recycleです。
