# Architecture: Projectの保存構成・モデルの対象範囲

> 目的: Projectのディレクトリとファイル構成、モデルが能力提供者であること、テキスト中心・Task中心の対象範囲を定める。
> 状態: 合意済みの方向性
> 最終確認日: 2026-12-04
> 親: [Architecture](architecture.md)

## 15. Project directory and JSON file organization

A project is represented as a directory with `project.json` as its entry point.

Different JSON document types should use separate directories and filename conventions rather than being mixed into one large file.

Initial convention:

```text
my-project/
├─ project.json
├─ flows/
│  ├─ train.flow.json
│  └─ agent.flow.json
├─ tasks/
│  └─ *.task.json
├─ dataset-contracts/
│  └─ *.dataset-contract.json
├─ recipes/
│  └─ *.recipe.json
├─ mappings/
│  └─ *.dataset-map.json
├─ configs/
│  ├─ training.config.json
│  └─ runtime.config.json
├─ refs/
│  ├─ models.ref.json
│  └─ datasets.ref.json
├─ schemas/
│  └─ action.schema.json
├─ scripts/
│  └─ ...
└─ packages/
   └─ ...
```

The exact set of directories may grow as features are added. The important rule is that document type is obvious from both its location and filename suffix.

Suggested suffixes:

- `.flow.json` for Flow definitions;
- `.task.json` for Task definitions;
- `.dataset-contract.json` for Dataset Contracts;
- `.recipe.json` for Model Recipes;
- `.dataset-map.json` for Dataset mappings;
- `.config.json` for configuration;
- `.ref.json` for external or artifact references;
- `.schema.json` for JSON Schema documents.

`project.json` is the canonical project manifest and references the other project documents.

Usability takes priority over inventing a highly abstract storage format. The format should remain easy to inspect, diff, copy, and edit with ordinary tools.


## 16. Models are capability providers, not necessarily text generators

Open LLM Learner must not assume a model is a Transformer, autoregressive model, or text generator.

Model architecture is an implementation detail owned by Runtime, Training, and other model-related MODs.

The Core and Flow interact with semantic capabilities such as text generation, typed decision/judgment, embedding, or scoring.

This allows judgment models, state-space/recurrent/hybrid language models, custom research architectures, and future model types to participate without changing the Core.

A single AI Package may use multiple specialized models: for example a judgment model for action selection and a generative model for writing.

See `docs/model-capabilities-draft.md`.


## 17. Model scope is text-centered and task-first

Open LLM Learner is primarily a **text-centered model creation and AI construction tool**.

It does not assume that the model being created is an LLM.

### Primary scope

First-class model tasks include:

- text generation / chat;
- text and code transformation/editing;
- classification;
- decision/judgment;
- extraction;
- ranking/scoring;
- template/structured filling;
- embedding;
- text-bearing multimodal -> text;
- LLM pretraining/fine-tuning.

Transformer Encoder, Encoder-Decoder, Decoder-only, MoE, Judgment, and other suitable architectures may all be first-class recipes.

### Secondary / optional scope

Models where at least one side of the model interface is text may be supported when useful.

Examples:

- text -> image generation;
- image -> text interpretation;
- image + text -> text.

These remain extensions rather than the center of the product.

### Out of scope

Models whose **input and output are both non-text** are not a first-class project target.

Examples include:

- image -> image;
- audio -> audio;
- image -> audio;
- general-purpose non-language ML pipelines.

Generic MODs and external adapters may still invoke such systems.

### Task-first principle

The Model Builder starts from the task and selects compatible Dataset Contracts, Model Recipes, Training Methods, and Evaluation.

A decoder-only LLM is a first-class recipe, but not the universal default.

See `docs/design/product-direction.md`, `docs/design/model-tasks.md`, and `docs/design/model-builder.md`.
