# 判断記録（ADR）

> 目的: 設計上の重要な判断と、その理由・却下案を一覧する。
> 状態: 採用
> 最終確認日: 2026-12-04

## このページの使い方

- 判断の理由を知る: 下の表から該当ADRを選ぶ。
- 新しい判断を残す: [ADRテンプレート](../../../.claude/cloud-rules/ADR_TEMPLATE.md)に従い、次の番号で1判断1ファイルを作る。
- 古い判断を変える: 古いADRは書き換えず、新しいADRで置き換え、古いADRの状態を「廃止（ADR-MMMMに置換）」にする。

## 一覧

| ADR | 判断 | 状態 | 関連する設計書 |
| --- | --- | --- | --- |
| [ADR-0001](0001-core-flow-execution-only.md) | Coreはフロー実行だけを担う | 採用 | [Architecture](../../architecture.md) |
| [ADR-0002](0002-official-features-are-ordinary-mods.md) | 公式機能も通常のMODとして提供する | 採用 | [Architecture](../../architecture.md) |
| [ADR-0003](0003-separate-weight-and-ai-package-generation.md) | 重み生成とAIパッケージ生成を別ワークフローにする | 採用 | [Architecture §4](../../architecture-outputs-and-official-mods.md) |
| [ADR-0004](0004-no-architecture-size-limit.md) | アーキテクチャでモデルサイズを制限しない | 採用 | [Architecture §5](../../architecture-outputs-and-official-mods.md) |
| [ADR-0005](0005-self-contained-official-distribution.md) | 公式配布は自己完結させ、システムPythonを前提にしない | 採用 | [Architecture §10](../../architecture-distribution-and-protocol.md) |
| [ADR-0006](0006-go-core-and-stdio-json-protocol.md) | CoreはGoで実装し、MODとはstdio・JSONで通信する | 採用 | [Architecture §11](../../architecture-distribution-and-protocol.md) |
| [ADR-0007](0007-task-first-not-llm-first.md) | LLM専用ではなく、Taskから始めてモデルを作る | 採用 | [製品の方向性](../product-direction.md) |
| [ADR-0008](0008-strata-as-external-runtime-mod.md) | Strataは同梱せず、連携用のRuntime MODを本プロジェクトが持つ | 採用 | [Strata連携Runtime MOD](../strata-runtime-adapter.md) |
| [ADR-0009](0009-footprint-reduction-as-standard-stage.md) | 容量軽量化を学習と配布の標準段階に入れる | 採用 | [容量軽量化の手法](../footprint-reduction-methods.md) |

## 注意

- 元の合意日は記録されていないため、各ADRの日付は記録日（2026-12-04）にしている。
