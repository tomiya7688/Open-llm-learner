# Capacity Recycling / Structural Reallocation: 学習方式・構造・継続学習

> 目的: 重点学習と統合学習、Teacher保持、容量配分、MoEとDenseへの適用、予算を固定した継続学習を定める。
> 状態: ドラフト
> 最終確認日: 2026-12-04
> 親: [Capacity Recycling / Structural Reallocation](capacity-recycling.md)

## 10. Focused Training

Fresh Capacity追加直後は全3Bを同じLearning Rateで学習する必要はありません。

```text
Retained 2.5B
  -> frozen / low LR

Fresh 0.5B
  -> high LR / primary train target
```

設定例:

```json
{
  "retained_parameters": {
    "mode": "low_lr",
    "lr_scale": 0.05
  },
  "fresh_parameters": {
    "mode": "train",
    "lr_scale": 1.0
  }
}
```

## 11. Consolidation Training

Focused Training後に全体を軽くJoint Trainingします。

```text
Focused phase
  fresh capacity learns new task
       ↓
Consolidation phase
  retained + fresh jointly adjust
```

目的は新Capacityと既存Representationを馴染ませ、routing/attention/normalizationを調整することです。

## 12. Replay / Teacher Retention

古い能力維持のため、Consolidationではprotected old-task samples、rare-case buffer、parent-model distillation、previous task examples等を混ぜられます。

完全なRetention保証はできません。

## 13. Parent ModelをTeacherにする

```text
Parent 3B
  ├─────────────┐
  ↓             │
Recycle 0.5B    │ teacher outputs
  ↓             │
New 3B Student <-┘
```

新Taskは新Datasetで学習し、旧TaskはParentからDistillationできます。

## 14. Capacity Allocation Strategy

Allocation StrategyはMODとして交換可能にします。

- Same-place Regrowth: 削った場所へfresh structureを再生成。
- Demand-guided Reallocation: 新Task gradient等を見て別Layerへ移す。
- New Specialized Module: 新Task専用Block/Adapter/Expertとして追加。
- MoE Expert Recycling: 低価値Expertを削除しfresh Expertとして再初期化。

## 15. MoEは特に相性が良い

```text
Expert 12: almost unused
Expert 27: redundant
        ↓
remove/reinitialize
        ↓
fresh Expert A/B
        ↓
new domain/taskへrouting
```

総Expert数を維持したまま中身を入れ替えられます。Routerも再学習します。

## 16. Dense Transformerでも行う

Dense TransformerではParameterを完全に独立した経路として扱いにくいため、grouped MLP channels、attention head groups、replaceable residual blocks、recyclable side modules等のStructure単位で扱います。

## 17. Recycling-friendly Architecture

継続学習前提RecipeではArchitecture自体をRecyclingしやすくできます。

例:
- modular MLP groups;
- gated residual blocks;
- replaceable experts;
- separated task-capacity blocks;
- structured head groups.

standard-compatible Recipeとrecycling-optimized Recipeは分けて提供できます。

## 18. Total Budgetを固定したContinual Learning

```text
Fixed 3B parameter budget
Cycle 1: general language
Cycle 2: code ability追加
Cycle 3: domain knowledge更新
Cycle 4: new tool/action behavior
```

各Cycleで古い低価値Capacityを入れ替え、Model sizeは3B前後を維持します。

## 19. Budget Split / Plasticity Zones

全Parameterを同じ扱いにしません。

```text
3B total

2.0B stable core
0.7B semi-plastic
0.3B recycle pool
```

Parameter groupへstable / adaptive / recyclable / protected等のPlasticity classを付けられます。
