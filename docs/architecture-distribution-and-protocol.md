# Architecture: 配布・実装言語・Project・権限

> 目的: 公式配布の自己完結、実装言語と通信形式、再現性のためのProjectファイル、Artifactの転送、権限モデルを定める。
> 状態: 合意済みの方向性
> 最終確認日: 2026-12-04
> 親: [Architecture](architecture.md)

## 10. Official distribution must be self-contained

Official functionality must not require end users to manually install or configure a system Python environment.

This applies even when an official MOD is implemented in Python.

The intended distribution boundary is:

- project developers may freely use Python internally for training and other official MOD implementations;
- official Python-based MODs should be built/packaged into self-contained distributable artifacts;
- the official Python Runner should provide or manage its own Python runtime;
- the system Python installation, if any, must not be a prerequisite for normal use of official functionality;
- user-authored Python MODs should execute through the managed Runner model rather than relying on an arbitrary global Python installation.

The exact packaging technology is an implementation detail and is not fixed by the architecture.


## 11. Implementation language and wire format

The application/Core is implemented in **Go**.

The Core-to-local-MOD protocol uses **standard input / standard output with JSON messages**.

The protocol must remain language-neutral. A MOD may be implemented in any language as long as it can participate in the protocol.

Flow definitions are stored as **JSON**. YAML is not part of the Flow format.

Human readability should be achieved through a small, explicit JSON schema and good tooling rather than by introducing a second canonical serialization format.


## 12. Project file is the source of reproducibility

Open LLM Learner does not require a separate reproducibility subsystem.

The project file is the canonical saved state of a project and should contain or reference everything needed to reconstruct its intended behavior, including:

- Flow definitions;
- selected MODs and their versions;
- user configuration and resolved settings;
- model / dataset / artifact references;
- script and package references;
- relevant seeds or deterministic settings when used.

Execution logs, metrics, caches, and generated outputs are supplementary artifacts. They may help debugging or analysis, but they are not the primary source of project reproducibility.

Saving the project means saving the reproducible project state.


## 13. Artifact transport

Flow values use two broad classes:

- small values are passed directly as JSON-compatible values;
- large or externally managed data is passed by reference.

The Core must not copy large model weights, datasets, images, directories, or other large resources between nodes merely to satisfy Flow transport.

A reference is opaque to the Core. The Core transports it while the producing and consuming MODs determine how to interpret it.

The project format may store stable references to artifacts when they are part of the saved project state.

## 14. Permission model

MODs declare the capabilities / permissions they require.

The initial security model is:

1. a MOD declares requested permissions;
2. the application presents relevant permission requests to the user;
3. approved permissions are recorded in project/application state as appropriate;
4. the Core enforces the execution boundary and does not rely solely on the MOD to self-police.

The first implementation does not need to promise a perfect hostile-code sandbox. Stronger isolation mechanisms may be added later without changing the basic permission declaration model.
