# Capacity Recycling / Structural Reallocation

> 状態: ドラフト
> 最終確認日: 2026-12-04

Status: **draft**

## 1. 目的

Open LLM LearnerではPruningをModelを小さくするためだけに使いません。

もう一つの重要なTraining方式として、役に立っていないParameter Capacityを捨て、そのParameter予算を新しい学習余地として再利用します。

```text
3.0B Model
   ↓ Usage / Importance Profile
2.5B retained structure
+ 0.5B low-value structure removed
   ↓
0.5B fresh capacityを再配置
   ↓
3.0B Model
(new topology / refreshed capacity)
   ↓
重点学習
   ↓
統合学習
```

最終Modelを3Bのまま維持しても構いません。

目的はParameter数削減ではなく、限られたParameter Budgetの中身を入れ替えることです。

## 2. Compressionとの違い

### Compression Mode

```text
3.0B -> prune -> 2.5B -> retrain
```

目的はModel size、memory、latency、training costを下げることです。

### Recycling Mode

```text
3.0B -> prune 0.5B -> retained 2.5B
     -> allocate fresh 0.5B -> train -> 3.0B
```

目的はobsolete/redundant capacityを捨て、新しいTaskやDomainへcapacityを移し、総Parameter Budgetを増やさず新しい学習余地を作ることです。

## 3. 基本Cycle

```text
Current Model
    ↓
Profile old + current workloads
    ↓
Importance / Retention analysis
    ↓
Retain high-value structure
    ↓
Remove low-value capacity
    ↓
Capacity Budget = removed parameters
    ↓
Find where new capacity is needed
    ↓
Allocate fresh structure
    ↓
Focused Training
    ↓
Consolidation Training
    ↓
Regression / New-task Evaluation
   / \
accept rollback
  |
  v
Next Cycle
```

## 子文書と章の対応

| 文書 | 何が分かるか | 対応する節 |
| --- | --- | --- |
| [予算・削る対象・成長の方法](capacity-recycling-budget-and-growth.md) | 容量の予算、何を削るか、どこへ新しい容量を足すか、容量需要と新規容量の扱いを定める。 | §4〜§9 |
| [学習方式・構造・継続学習](capacity-recycling-training.md) | 重点学習と統合学習、Teacher保持、容量配分、MoEとDenseへの適用、予算を固定した継続学習を定める。 | §10〜§19 |
| [成功条件・失敗時の扱い・Model Builderとの接続](capacity-recycling-operations.md) | 成功条件、失敗とロールバック、圧縮・Streamingとの組み合わせ、Model Builder UI、Artifact系統、設計上の位置づけを定める。 | §20〜§25 |

節番号は分割前と同じにしてあり、他文書からの参照を変えずに済むようにしている。
