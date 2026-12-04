# Capacity Recycling / Structural Reallocation: 予算・削る対象・成長の方法

> 目的: 容量の予算、何を削るか、どこへ新しい容量を足すか、容量需要と新規容量の扱いを定める。
> 状態: ドラフト
> 最終確認日: 2026-12-04
> 親: [Capacity Recycling / Structural Reallocation](capacity-recycling.md)

## 4. Capacity Budget

Recycling CycleはParameter Budgetを明示します。

```json
{
  "total_parameter_budget": 3000000000,
  "recycle_target_parameters": 500000000,
  "max_growth_over_budget": 0
}
```

原則は retained + fresh <= configured total budget です。

## 5. 何を削るか

削除側はIterative Prune / Retrainと同じProfileを利用できます。

Dense Transformerではattention heads/head groups、MLP channels/groups、hidden subspaces、blocks/layers等を候補にします。

MoEではunderused/redundant experts、expert groups、router paths等を候補にします。

ただしFrequencyだけでは決めず、Retention PolicyとSensitivityを併用します。

## 6. どこへ新しいCapacityを足すか

削除量と追加先は同じ場所である必要はありません。

```text
Layer 4 MLPから100M削除
Layer 11 Attentionから50M削除
Layer 18 MLPから150M削除
Unused expertsから200M削除

Total freed: 500M
```

これを:

```text
new code-specialized block       +180M
new MLP capacity in layers 20-24 +120M
new experts for new domain       +200M
```

へ再配置できます。

## 7. Capacity Demand Profile

Usage Profileは何を残すべきかを測ります。

Capacity Demand Profileはどこへ新しい容量を使うべきかを測ります。

Signal候補:
- gradient magnitude;
- residual/reconstruction error;
- persistent training loss by layer/module;
- activation saturation;
- adapter update magnitude;
- teacher/student disagreement;
- task-specific attribution;
- router pressure / expert overload.

この二つは別Artifactにできます。

## 8. Fresh Capacity

新しく追加するParameterは古い低価値Weightをそのまま移動するのではなく、原則としてfresh trainable capacityとして扱います。

初期化候補:
- random initialization;
- parent-derived initialization;
- teacher-derived initialization;
- duplicated + perturbed structure;
- function-preserving initialization;
- zero/near-zero residual initialization.

## 9. Function-preserving Growth

可能なArchitectureでは、新しい構造を追加した直後の出力を元Modelに近く保ちます。

例:
- residual branch outputをzero-init;
- new MLP channelのoutput contributionをzero-init;
- new adapter/gated blockをclosed gateで開始;
- duplicated structureを分割/perturb.

完全なFunction Preservationが難しい場合は追加直後のRegression Testを必須にします。
