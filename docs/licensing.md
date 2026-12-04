# Licensing and third-party content

> 目的: プロジェクト所有のソースコードのライセンスと、第三者コンテンツの扱いを定める。
> 状態: 現行方針
> 最終確認日: 2026-12-04

Open LLM Learner project-owned source code is licensed under the Apache License 2.0 unless a file explicitly states otherwise.

## Third-party models, datasets, MODs, and other content

Open LLM Learner does not change the license or usage terms of third-party material.

Users are responsible for checking and complying with the licenses and terms that apply to the models, datasets, weights, adapters, MODs, APIs, and other third-party content they choose to use.

In particular:

- a base model remains subject to its own license and terms;
- datasets remain subject to their own licenses and terms;
- fine-tuned or derived artifacts may be subject to terms inherited from, or otherwise affected by, the base model, training data, or other inputs;
- third-party MODs and external services remain subject to their own licenses and terms.

Open LLM Learner does not provide a blanket license for third-party content and does not guarantee that a particular combination of model, dataset, MOD, or service is legally usable or redistributable.

This project documentation is not legal advice.

## External runtimes

Open LLM Learner may connect to external runtimes such as Strata through a connector MOD. The connector code is project-owned and is licensed under the Apache License 2.0. The external runtime is not bundled with Open LLM Learner. Users install it themselves and follow its own license, which must be checked on the runtime's official page (the Strata engine's license was not stated on the pages checked on 2026-12-04). Models used through a runtime remain subject to their own license terms, which the user must check.
