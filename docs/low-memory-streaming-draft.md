# Low-memory model streaming draft

> 目的: 低メモリでModelを層単位・Expert単位にストリーミング実行する方式を、MODの戦略として定める。
> 状態: ドラフト
> 最終確認日: 2026-12-04

Status: **draft**

Open LLM Learner should support AirLLM-style low-memory execution as a **Runtime / Training MOD strategy**, not as Core behavior.

The design is inspired by AirLLM's layer-wise model streaming and its newer expert-wise streaming for sparse MoE models.

Reference implementation/project:

- https://github.com/lyogavin/airllm

## Goals

- allow models larger than available VRAM to run locally;
- preserve the normal model capability interface;
- make low-memory execution an implementation strategy rather than a special Flow primitive;
- support both dense models and sparse MoE models;
- avoid forcing streaming when the model already fits efficiently in device memory.

## 子文書

| 文書 | 何が分かるか | 対応する節 |
| --- | --- | --- |
| [実行時のストリーミング方式](low-memory-streaming-runtime.md) | Runtimeモードと、層・Expert単位のストリーミング、先読み、常駐する部品の扱いを定める。 | Runtime modes〜Resident components |
| [ストリーミング学習と品質保証](low-memory-streaming-training.md) | Adapter・全パラメータ学習をストリーミングで行う方法、Project設定、準備済みArtifact、性能と品質の原則を定める。 | Streamed adapter training〜Quality guarantee |
| [配布形式と派生Artifact](low-memory-streaming-distribution.md) | 重みだけの配布とパッケージ配布、準備済みRuntime Artifactの位置づけ、移植可能版と最適化版の違いを定める。 | Distribution and packaging〜Portable vs optimized packages |
| [AirLLM関連の3つの経路と第三者境界](low-memory-streaming-airllm-paths.md) | Native Streaming Runtime、AirLLM互換の準備、分割学習の3経路と、AirLLMとの第三者境界を定める。 | Three separate AirLLM-related paths〜AirLLM third-party boundary |

