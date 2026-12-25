# 設計書

> 目的: 製品・モデル作成・学習・実行に関する設計の中心となる索引を示す。
> 状態: 設計中
> 最終確認日: 2026-12-04

Status: **設計中**

このディレクトリはOpen LLM Learnerの製品・モデル作成・学習・実行に関する設計の中心です。

Open LLM Learnerは「LLMだけを作るアプリ」ではありません。

中心となる考え方は:

> **利用者が作りたい仕事から逆算して、必要なモデルを作る。**

LLMが必要ならLLMを学習します。
小さなTransformer、分類器、編集モデル、判断モデル、ランキングモデルで十分なら、巨大な生成LLMを使う必要はありません。

## 基本フロー

```text
やらせたい仕事
   ↓
Task
   ↓
Dataset Contract
   ↓
Model Recipe
   ↓
Training Method / Training Stages
   ↓
Evaluation
   ↓
Model Artifact
   ↓
Weight Export / Runtime Export / AI Package
```

## 1. 製品・概念設計

- [Naming / Repository Name](naming.md)

- [製品の方向性](product-direction.md)
- [TaskとModel Capability](model-tasks.md)
- [初心者向け「やりたいこと」選択UI](beginner-action-ui.md)
- [Task Composition](task-composition.md)
- [言語処理手法カタログ](language-processing-method-catalog.md)
- [手法選択マトリクス](method-selection-matrix.md)
- [Method Provider Contract](method-provider-contract.md)
- [Method / Recipe Resolution](method-recipe-resolution.md)
- [Typed Task Composition](typed-task-composition.md)
- [非Transformer Model Recipe](non-transformer-recipes.md)
- [Standard Task Catalog](standard-task-catalog.md)
- [Official Model Recipe Catalog](official-recipe-catalog.md)
- [Contextと構造化Input](context-and-structured-input.md)
- [複数Modelの組み合わせ](model-composition.md)
- [小型用途特化モデル戦略](small-model-strategy.md)
- [反復Prune / Retrain](iterative-prune-retrain.md)
- [Capacity Recycling / Structural Reallocation](capacity-recycling.md)
- [Model Size / Resource Budget](model-size-and-budget.md)
- [容量軽量化の手法と投入段階](footprint-reduction-methods.md)
- [Strata連携Runtime MOD（導入機）](strata-runtime-adapter.md)
- [Strata への接続口の仕様（要求と応答の形）](strata-connection.md)
- [GGUF量子化の配布設定](gguf-quantization-distribution.md)

- [文脈理解AI：能力別学習・外部知識統合](context-understanding.md)

## 2. Model Builder

- [Model Builder](model-builder.md)
- [Model Recipe](model-recipes.md)
- [Recipe Recommendation](recipe-recommendation.md)
- [Model Size / Resource Budget](model-size-and-budget.md)
- [Model Preset / Template](presets-and-templates.md)
- [Config Resolution](config-resolution.md)
- [Model Builder Flow](model-builder-flow.md)
- [Task / Recipe Versioning](versioning-and-migration.md)

## 3. Dataset / Text Representation

- [Dataset Contract](dataset-contracts.md)
- [Dataset Pipeline](dataset-pipeline.md)
- [TokenizerとText Representation](tokenizer-and-text-representation.md)
- [構造化言語と言語特化の学習](structured-and-language-specific-models.md)
- [TAH（Tomiya Adaptive Hybrid）: 資源の少ない利用者向けの効率化言語モデル手法](tah-adaptive-hybrid.md)

## 4. Training

- [学習方式](training-methods.md)
- [Training Stage / Pipeline](training-stages.md)
- [LLM学習](llm-training.md)
- [Teacher / Distillation](distillation-and-teacher.md)
- [Training Stage / Pipeline](training-stages.md)
- [Teacher / Distillation](distillation-and-teacher.md)

## 5. Evaluation / Artifact / Runtime

- [Evaluation](evaluation.md)
- [Model Artifact Lifecycle](model-artifact-lifecycle.md)
- [層の連番シャード保存](layer-shards.md)
- [Runtime Capability Contract](runtime-capability-contracts.md)
- [Model Artifact Lifecycle](model-artifact-lifecycle.md)
- [Testing / Compatibility](testing-and-compatibility.md)
- [Testing / Compatibility](testing-and-compatibility.md)

## 6. 代表ユースケース

- [対象ユーザー別の利用フロー](target-user-workflows.md)
- [利用状況と欲しい機能](user-situations.md)
- [利用者の操作と画面の設計](user-operations.md)
- [利用者向けの学習手順](user-learning-steps.md)
- [未実装の要素（M 記号）の実装設計](user-gaps-m.md)
- [想定する利用者 P101〜P200（二周目）](user-personas-2.md)
- [想定する利用者 P1901〜P2000（第十九回）](user-personas-19.md)
- [想定する利用者 P2001〜P2100（第二十回）](user-personas-20.md)
- [想定する利用者 P2101〜P2200（第二十一回）](user-personas-21.md)
- [想定する利用者 P2201〜P2300（第二十二回）](user-personas-22.md)
- [想定する利用者 P2301〜P2400（第二十三回）](user-personas-23.md)
- [想定する利用者 P2401〜P2500（第二十四回）](user-personas-24.md)
- [想定する利用者 P2501〜P2600（第二十五回）](user-personas-25.md)
- [想定する利用者 P2601〜P2700（第二十六回）](user-personas-26.md)
- [想定する利用者 P2701〜P2800（第二十七回）](user-personas-27.md)
- [想定する利用者 P2801〜P2900（第二十八回）](user-personas-28.md)
- [想定する利用者 P2901〜P3000（第二十九回）](user-personas-29.md)
- [想定する利用者 P3001〜P3100（第三十回）](user-personas-30.md)
- [想定する利用者 P3101〜P3200（第三十一回）](user-personas-31.md)
- [想定する利用者 P3201〜P3300（第三十二回）](user-personas-32.md)
- [想定する利用者 P3301〜P3400（第三十三回）](user-personas-33.md)
- [想定する利用者 P3401〜P3500（第三十四回）](user-personas-34.md)
- [想定する利用者 P3501〜P3600（第三十五回）](user-personas-35.md)
- [想定する利用者 P3601〜P3700（第三十六回）](user-personas-36.md)
- [想定する利用者 P3701〜P3800（第三十七回）](user-personas-37.md)
- [想定する利用者 P201〜P300（三周目）](user-personas-3.md)
- [想定する利用者 P301〜P400（四周目）](user-personas-4.md)
- [想定する利用者 P401〜P500](user-personas-5.md)
- [想定する利用者 P501〜P600](user-personas-6.md)
- [想定する利用者 P601〜P700](user-personas-7.md)
- [想定する利用者 P701〜P800](user-personas-8.md)
- [想定する利用者 P801〜P900](user-personas-9.md)
- [想定する利用者 P901〜P1000](user-personas-10.md)
- [想定する利用者 P1001〜P1100](user-personas-11.md)
- [想定する利用者 P1101〜P1200](user-personas-12.md)
- [想定する利用者 P1201〜P1300](user-personas-13.md)
- [想定する利用者 P1301〜P1400](user-personas-14.md)
- [想定する利用者 P1401〜P1500](user-personas-15.md)
- [想定する利用者 P1501〜P1600](user-personas-16.md)
- [想定する利用者 P1601〜P1700](user-personas-17.md)
- [想定する利用者 P1701〜P1800](user-personas-18.md)
- [足りない要素の設計（P601〜P700）](user-utilities-3.md)
- [利用者の補助の設計 4（U2305 関税）](user-utilities-4.md)
- [利用者の補助機能（第七陣）](user-utilities-7.md)
- [利用者の補助機能（第二弾）](user-utilities-2.md)
- [文章の補助機能（単位換算・和暦・表記の統一）](user-utilities.md)
- [利用者の補助機能（第十五陣）: 服薬・記録・日程などの候補](user-utilities-15.md)
- [利用者の補助機能（第十六陣）: 在庫・通帳・予約などの候補](user-utilities-16.md)
- [利用者の補助機能（第十七陣）: 年齢・時間・分量などの候補](user-utilities-17.md)
- [利用者の補助機能（第十八陣）: 睡眠・身体・家事・園芸などの候補](user-utilities-18.md)
- [利用者の補助機能（第十九陣）: 暮らし・料理・身体・衣類などの候補](user-utilities-19.md)
- [利用者の補助機能（第二十陣）: 暮らし・仕事・家事などの候補](user-utilities-20.md)
- [利用者の補助機能（第二十一陣）: 暮らし・仕事・家事などの候補](user-utilities-21.md)
- [利用者の補助機能（第二十二陣）: 暮らし・仕事・家事などの候補](user-utilities-22.md)
- [利用者の補助機能（第二十三陣）: 暮らし・仕事・家事などの候補](user-utilities-23.md)
- [利用者の補助機能（第二十四陣）: 暮らし・仕事・趣味などの候補](user-utilities-24.md)
- [利用者の補助機能（第二十五陣）: 暮らし・仕事・趣味などの候補](user-utilities-25.md)
- [利用者の補助機能（第二十六陣）: 暮らし・仕事・趣味などの候補](user-utilities-26.md)
- [想定する利用者 100 人](user-personas.md)
- [言語モデルの用途カタログ](llm-use-cases.md)
- [利用者ごとのやりたいこと（100 人）](user-wants.md)
- [用途特化モデルの例](specialized-model-examples.md)
- [Code Model](code-models.md)
- [ゲーム・アプリ組み込みModel](game-embedded-models.md)
- [Code Model](code-models.md)
- [ゲーム・アプリ組み込みModel](game-embedded-models.md)

## 7. 既存仕様書との関係

`docs/design/` は「何を作るか・どういう製品にするか」を扱います。

Protocolや保存形式などの機械的な仕様は `docs/` 直下に置きます。

主な関連仕様:

- `docs/architecture.md`
- `docs/project-format-v1.md`
- `docs/flow-v1-draft.md`
- `docs/mod-protocol-v1.md`
- `docs/mod-package-v1.md`
- `docs/model-capabilities-draft.md`
- `docs/model-artifact-formats-v1-draft.md`
- `docs/runtime-export-v1-draft.md`
- `docs/low-memory-streaming-draft.md`
- `docs/resource-safety-draft.md`

## 8. 設計原則

1. **Task-first**
   - Architectureより先にTaskを決める。

2. **LLMはFirst-classだが唯一ではない**
   - LLM学習を本格対応しつつ、小型専用Modelも同じくらい重要に扱う。

3. **Coreは小さく**
   - Architecture、Tokenizer、Loss、Optimizer等はMOD/Recipe側。

4. **構造化Input/Outputを使える**
   - 何でもString生成にしない。

5. **Deterministic ToolとModelを組み合わせる**
   - Modelに全部を生成させない。

6. **Portable Artifact**
   - Weightだけでも外へ持ち出せる。

7. **複数Modelを組み合わせられる**
   - 一つの巨大Modelへ全Taskを押し込まない。

8. **Resource-aware**
   - Model qualityだけでなくRAM/VRAM/Latency/Artifact sizeも設計変数。

9. **ProjectにResolved Stateを保存**
   - GUI Wizard内だけに重要設定を閉じ込めない。

10. **設計上可能と公式QA済みを区別**
    - 未検証構成を保証済みのように扱わない。
- [Tomiya Language Neo: 手法オーケストレーション](language-neo-orchestrator.md)
- [見積もりと実測の照合](estimate-measurement-check.md)
