# Architecture: 成果物の配布形式・資源安全・モデル作成の流れ

> 目的: 重みとパッケージの別配布、Runtime Export、Artifact形式、資源安全をCoreの責務とする扱い、Task→Recipe→Trainingの流れを定める。
> 状態: 合意済みの方向性
> 最終確認日: 2026-12-04
> 親: [Architecture](architecture.md)

## 18. Weight artifacts and Packages are independent distribution products

Open LLM Learner supports distributing a model as a **weight artifact alone** or as part of a **Package**.

A weight artifact is intentionally portable and may be used entirely outside Open LLM Learner.

A Package may bind that model to:

- a Runtime MOD;
- runtime/memory configuration;
- derived runtime-prepared artifacts;
- capability bindings;
- Flow;
- tools/operations;
- scripts;
- filters.

Runtime-specific preparation such as AirLLM-style layer/expert sharding must not replace or redefine the canonical trained weights. It is a derived execution artifact that can be regenerated from the canonical model.

This keeps model ownership/export independent from Open LLM Learner while still allowing highly optimized self-contained Packages.


## 19. Runtime Export is a separate distribution path

Open LLM Learner distinguishes:

1. **Weight Export** — portable model weights/adapters;
2. **Runtime Export** — a target application's expected model format, layout, configuration, and metadata;
3. **Package Export** — a complete Open LLM Learner AI package containing model/runtime bindings plus Flow, operations, scripts, filters, and related assets.

Runtime-specific conversion is implemented by Exporter MODs.

The Core must not contain Ollama, LM Studio, llama.cpp, AirLLM, or other target-specific export logic.

Runtime Export creates a derived artifact from canonical weights. It must not destroy or replace the canonical model artifact.

Runtime Export and Runtime Install are separate operations: export can generate a target-ready folder without modifying an installed external application; install/import is an optional permission-controlled action.

See `docs/runtime-export-v1-draft.md`.

## 20. Model artifact formats are pluggable and typed

Open LLM Learner distinguishes weight containers, framework checkpoints, executable graphs, and runtime-derived artifacts.

Initial first-class formats include:

- Safetensors as the preferred portable weight container;
- PyTorch `.pt/.pth` for compatibility, using safe tensor/state_dict loading by default;
- ONNX as an executable graph artifact;
- runtime-derived formats such as GGUF and AirLLM prepared representations.

The Core must not assume every model Artifact is only a set of weights.

Import/export/runtime MODs own format-specific behavior.

ONNX Custom Ops are explicit Runtime/Package dependencies rather than arbitrary code implicitly trusted by the Core.

See `docs/model-artifact-formats-v1-draft.md`.

## 21. Host resource safety is a Core execution concern

Open LLM Learner is local-first. The Core therefore owns host-level execution safety:

- cancellation propagation;
- emergency stop / process-tree termination;
- RAM/VRAM headroom budgets;
- heavy-task admission control;
- task priority and safe preemption/retreat where supported.

The Core does not implement model offload/streaming itself. It supplies resource constraints to Runtime/Training MODs and coordinates execution.

Memory-aware MODs may expose lower-memory plans such as resident, CPU offload, layer streaming, expert streaming, or partitioned training.

Auto mode must preserve host headroom rather than target 100% RAM/VRAM utilization.

See `docs/resource-safety-draft.md`.


## 22. Model creation uses Task -> Recipe -> Training

Model creation is expressed through four distinct concepts:

1. **Task** — the semantic job the model should learn;
2. **Dataset Contract** — how training examples represent that job;
3. **Model Recipe** — architecture family, objective, runtime capability, and compatible training methods;
4. **Training Method** — scratch training, full fine-tuning, head-only, adapter/LoRA, distillation, preference/ranking training, partitioned streaming, etc.

This prevents model creation from collapsing into "CausalLM + dataset."

Examples:

```text
code_transform
 -> structured_edit recipe
 -> supervised task training
 -> model.code.transform
```

```text
text_classification
 -> transformer_encoder recipe
 -> head-only or full fine-tuning
 -> model.text.classify
```

```text
general_text_generation
 -> decoder_llm recipe
 -> pretraining / SFT / LoRA
 -> model.text.generate
```

See `docs/design/`.
