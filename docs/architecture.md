# Architecture

> 目的: Core・MOD・Runnerの役割と全体構成のうち、合意済みの決定を記録する。
> 状態: 合意済みの方向性
> 最終確認日: 2026-12-04

Status: **agreed direction**

This document captures the architectural decisions already agreed for Open LLM Learner.

## 1. Core responsibility

The Core implements **flow execution**.

The Core is responsible for:

- loading a flow definition;
- invoking MOD APIs;
- connecting node inputs and outputs;
- execution ordering;
- branching;
- loops;
- run-scoped state;
- retries, timeouts, cancellation, and error transitions;
- tracking execution status.

The Core should not contain domain-specific implementations such as model training, inference, image generation, or file manipulation.

## 2. MOD

A MOD is a capability provider that exposes an API and communicates with the Core.

A MOD may implement anything, including:

- model training;
- model inference;
- evaluation;
- export / conversion;
- file access;
- command execution;
- filters;
- image generation;
- image interpretation;
- external service integration.

The Core does not need to know the implementation language or internal architecture of a MOD.

### Official MODs are ordinary MODs

Official functionality is provided as reference / starter MODs.

Official MODs should use the same public MOD mechanism as third-party MODs. Users should be free to replace official implementations with their own.

This is intentional: requirements in the AI ecosystem change quickly, while the Core should remain small and stable.

## 3. Runner MODs

A Runner is a MOD that adapts a scripting language to the MOD interface.

Planned official runners:

- Luau;
- Python;
- Ruby.

A Runner exists for convenience. MODs are not restricted to these languages.

A developer may implement the MOD protocol directly in any language or runtime capable of exposing the required API.


## 9. Architectural rule

When deciding whether functionality belongs in the Core, use this test:

> Does this functionality define how a flow is executed, or does it perform work inside that flow?

If it defines flow execution, it may belong in the Core.

If it performs work, it should normally be a MOD.

## 子文書と章の対応

| 文書 | 何が分かるか | 対応する節 |
| --- | --- | --- |
| [成果物・モデルサイズ・公式MODの方向性](architecture-outputs-and-official-mods.md) | 重み生成とAIパッケージ生成の分離、モデルサイズの扱い、初期の用途、公式MODの範囲、外部サービスとの関係を定める。 | §4〜§8 |
| [配布・実装言語・Project・権限](architecture-distribution-and-protocol.md) | 公式配布の自己完結、実装言語と通信形式、再現性のためのProjectファイル、Artifactの転送、権限モデルを定める。 | §10〜§14 |
| [Projectの保存構成・モデルの対象範囲](architecture-project-and-model-scope.md) | Projectのディレクトリとファイル構成、モデルが能力提供者であること、テキスト中心・Task中心の対象範囲を定める。 | §15〜§17 |
| [成果物の配布形式・資源安全・モデル作成の流れ](architecture-artifacts-and-safety.md) | 重みとパッケージの別配布、Runtime Export、Artifact形式、資源安全をCoreの責務とする扱い、Task→Recipe→Trainingの流れを定める。 | §18〜§22 |

節番号は分割前と同じにしてあり、他文書からの参照（例: `Architecture §10`）を変えずに済むようにしている。
