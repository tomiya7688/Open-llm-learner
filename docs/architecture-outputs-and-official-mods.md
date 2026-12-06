# Architecture: 成果物・モデルサイズ・公式MODの方向性

> 目的: 重み生成とAIパッケージ生成の分離、モデルサイズの扱い、初期の用途、公式MODの範囲、外部サービスとの関係を定める。
> 状態: 合意済みの方向性
> 最終確認日: 2026-12-04
> 親: [Architecture](architecture.md)

## 4. Weight generation and AI package generation are separate

Open LLM Learner treats these as distinct workflows.

### Weight generation

Purpose: create portable model artifacts.

A user may only want to create weights and then use them with:

- an existing local runtime;
- another application;
- custom software;
- an external model service.

The project must not require users to build an AI package after training.

### AI package generation

Purpose: combine a model with behavior and operations.

An AI package may use:

- weights created by Open LLM Learner;
- existing local weights;
- an external model runtime;
- a remote model API.

An AI package may additionally contain or reference:

- prompts;
- flow definitions;
- tools / operations;
- user scripts;
- adapters;
- filters;
- runtime configuration.

Weights are only one part of an AI system.

## 5. Model size

The architecture must not impose a small-model-only limit.

The reference project may primarily test configurations available to its maintainers, but large models, multi-GPU setups, and other larger environments should remain possible through MOD implementations.

Quality assurance scope and architectural capability are separate concerns.

## 6. Initial use cases

Important target use cases include:

- small task-specific Transformer models;
- text classification, extraction, ranking, and judgment models;
- instruction-driven code transformation models;
- game-local help/NPC models;
- character and general-purpose LLMs;
- coding agents specialized for narrow tasks such as CI repair;
- user-defined local AI systems;
- larger custom dense or MoE language models where the user provides the required compute environment.

The architecture must support both "one large model" and "several small specialized models connected by Flow."

## 7. Initial official MOD direction

Reference MODs are expected to include:

### File and data

- file read;
- text read;
- file write;
- text write;
- JSON Schema structured writing;
- binary header inspection;
- CRC checking.

### Execution

- command execution.

### Models

- LoRA adapter attachment.

### Images

- simple SDXL generation;
- image semantic interpretation;
- ComfyUI adapter for more advanced image workflows.

### Filters

- simple input content filter;
- simple output content filter.

Official filters are convenience implementations, not intended to replace specialized user or third-party filtering systems.

### Script runners

- Luau;
- Python;
- Ruby.

## 8. External services

Complex capabilities should be delegable to external software and APIs rather than reimplemented inside the project.

ComfyUI is the first planned reference adapter for this approach.

The same architecture should allow future adapters for other image, audio, video, model, or automation services without changing the Core.
