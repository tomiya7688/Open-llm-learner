# 設計書 目次

> 状態: 設計中 / 最終確認日: 2026-12-06 / 正本: このディレクトリ（日本語）

## 目的

このファイルは `docs/` 配下の設計書・仕様書・利用者向けドキュメントの入口です。読む人が、表から必要な文書を1つ選べることを目的にします。適用範囲は `docs/` 配下の文書だけで、実装コードの説明は対象外です。

## このページの使い方

- まず読む: [製品の方向性](design/product-direction.md) と [概要・アーキテクチャ](architecture.md)
- 機能を変更する: 下の「機能別設計」の表から該当行を選ぶ。
- 製品・モデル作成の全体像を知る: [設計書の索引（design）](design/README.md)
- 機械的な仕様（保存形式・プロトコル・配布形式）を知る: 「仕様書・ドラフト」の節を見る。
- 利用者向けの操作を知る: [利用者向けドキュメント（日本語）](jp/README.md) と [User Documentation（English）](en/README.md)
- 用語を確認する: [用語集（日本語）](jp/用語集.md) と [User Glossary（English）](en/glossary.md)

## 正本と更新ルール

- 設計の正本はこのディレクトリ。他の場所（`AGENTS.md`・`CLAUDE.md` など）には、このページへのリンクだけを置く。
- 設計を変えたら、同じ作業でこの目次と該当文書を更新し、最終確認日を直す。
- 英語版（`docs/en/`）は任意の翻訳。日本語と食い違う場合は日本語が優先する。
- 書き方の規則: [設計書ルール](../.claude/cloud-rules/DESIGN_DOCS_RULES.md)、テンプレート: [機能設計](../.claude/cloud-rules/FEATURE_TEMPLATE.md)、[判断記録（ADR）](../.claude/cloud-rules/ADR_TEMPLATE.md)

## 全体設計

| 文書 | 何が分かるか |
| --- | --- |
| [概要・アーキテクチャ](architecture.md) | Core・MOD・Runnerの役割と全体構成 |
| [製品の方向性](design/product-direction.md) | 製品が解く問題、対象利用者、非目標 |
| [マイルストーン](milestones.md) | v0.1からv1.0までの到達条件 |
| [ライセンス・第三者コンテンツ](licensing.md) | ライセンス方針と第三者コンテンツの扱い |
| [命名・リポジトリ名](design/naming.md) | プロジェクト名と命名の方針 |
| [判断記録（ADR）](design/decisions/README.md) | 重要な設計判断と却下案 |
| [Strata連携Runtime MOD（導入機）](design/strata-runtime-adapter.md) | Strataへ接続する導入機の範囲・権限・試験 |
| [アプリ純正の言語モデルRuntime](design/runtime-native.md) | アプリだけで学習済みモデルを読み込み生成・評価する純正Runtime |
| [アプリ純正Runtime専用の学習](design/runtime-specific-training.md) | 純正Runtime の上限に収めて学習する（制約の検査まで実装） |
| [OpenAI互換ローカルランタイム](design/openai-compatible-runtime.md) | 手元のOpenAI互換サーバー（ループバックだけ）へ文を送り本文を受け取る通信部分 |
| [マルチモーダル入出力](design/multimodal-tasks.md) | 画像から文章・文章から画像・判断モデルの入出力の範囲と段階 |
| [モデルパッケージ](design/model-package.md) | 会話モデルと画像の成果物を役割に結びつけ、種類ごとに実行する |
| [エージェントの実行器](design/agent-runner.md) | Model + Tools + Flow の手順を、許可された道具と上限つきで実行する最小の器 |
| [容量軽量化の手法と投入段階](design/footprint-reduction-methods.md) | 学習・配布・実行で使う軽量化手法と投入段階 |
| [クラウドの PR ゲート（開発手順）](cloud-review-gate.md) | PR を作る前の検査・レビュー証跡・CodeRabbit 確認・マージの手順 |

## 機能別設計

| 機能 | 何が分かるか | 設計書 | 状態 | 最終確認日 |
| --- | --- | --- | --- | --- |
| Task・能力 | Taskの定義と Model Capability | [TaskとModel Capability](design/model-tasks.md) | 設計中 | 2026-12-04 |
| Task の合成 | 複数Taskの組み合わせ方 | [Task Composition](design/task-composition.md) | 設計中 | 2026-12-04 |
| 初心者向け入口 | 「やりたいこと」から選ぶUI | [初心者向け「やりたいこと」選択UI](design/beginner-action-ui.md) | 設計中 | 2026-12-04 |
| 標準Task | 標準的なTaskの一覧 | [Standard Task Catalog](design/standard-task-catalog.md) | 設計中 | 2026-12-04 |
| 手法の選択 | Taskから手法を選ぶ基準 | [手法選択マトリクス](design/method-selection-matrix.md) | 設計中 | 2026-12-04 |
| 言語処理手法 | 手法の一覧と分類 | [言語処理手法カタログ](design/language-processing-method-catalog.md) | 設計中 | 2026-12-04 |
| Model Builder | 初心者から上級者までのモデル作成 | [Model Builder](design/model-builder.md) | 設計中 | 2026-12-04 |
| Model Builderの流れ | 作成手順の画面・処理の流れ | [Model Builder Flow](design/model-builder-flow.md) | 設計中 | 2026-12-04 |
| Model Recipe | 学習・構造の雛形の定義 | [Model Recipe](design/model-recipes.md) | 設計中 | 2026-12-04 |
| Recipe推薦 | Taskや予算からRecipeを提案する方法 | [Recipe Recommendation](design/recipe-recommendation.md) | 設計中 | 2026-12-04 |
| 最初の言語モデル学習 | テキストから小さな Transformer・LSTM を学習する経路 | [最初の言語モデル学習](design/first-language-model-training.md) | 実装済み | 2026-12-06 |
| クラウドの作業単位 | 「次」1回の流れと、量のゲート・候補表・評価・停止フックの仕組み | [クラウドの作業単位](design/cloud-unit-workflow.md) | 実装済み | 2026-12-08 |
| 公式Recipe | 公式に用意するRecipeの一覧 | [Official Model Recipe Catalog](design/official-recipe-catalog.md) | 設計中 | 2026-12-04 |
| 非Transformer | Transformer以外のRecipe | [非Transformer Model Recipe](design/non-transformer-recipes.md) | 設計中 | 2026-12-04 |
| 学習しない検索 | 学習しないRecipe（キーワード・正規表現・テンプレート・BM25） | [学習しない Recipe](design/rule-search-recipes.md) | 実装済み | 2026-12-09 |
| Preset・テンプレート | 初期設定の雛形 | [Model Preset / Template](design/presets-and-templates.md) | 設計中 | 2026-12-04 |
| 設定の解決 | 設定値の優先順位と解決結果 | [Config Resolution](design/config-resolution.md) | 設計中 | 2026-12-04 |
| 版と移行 | Task・Recipeのバージョンと移行 | [Task / Recipe Versioning](design/versioning-and-migration.md) | 設計中 | 2026-12-04 |
| Dataset | Datasetの契約と処理の流れ | [Dataset Contract](design/dataset-contracts.md) | 設計中 | 2026-12-04 |
| Datasetの処理 | Datasetの読み込み・変換・検査 | [Dataset Pipeline](design/dataset-pipeline.md) | 設計中 | 2026-12-04 |
| 内製チャット画面と GUI の検査 | 学習したモデルを使う画面の配信・自己レビュー・評価 | [GUI チャット](design/gui-chat.md) | 設計中 | 2026-12-11 |
| 利用者の類型と設定項目 | 利用者の洗い出しと、設定の割り当て | [利用者の類型](design/user-profiles.md) | 設計中 | 2026-12-11 |
| 利用者ごとのやりたいこと | 100 人の利用者ごとの、やりたいこと・必要な操作・足りない要素 | [利用者ごとのやりたいこと（100 人）](design/user-wants.md) | 設計中 | 2026-12-14 |
| 想定する利用者 P601〜P700 | 100 人の利用者（P601〜P700）の職業・年齢・PC の環境と、足りない要素 | [想定する利用者 P601〜P700](design/user-personas-7.md) | 設計中 | 2026-12-14 |
| 想定する利用者 P3301〜P3400 | 100 人の利用者（P3301〜P3400）の職業・年齢・PC の環境と、足りない要素 | [想定する利用者 P3301〜P3400](design/user-personas-33.md) | 設計中 | 2026-12-16 |
| 想定する利用者 P3401〜P3500 | 100 人の利用者（P3401〜P3500）の職業・年齢・PC の環境と、足りない要素 | [想定する利用者 P3401〜P3500](design/user-personas-34.md) | 設計中 | 2026-12-16 |
| 想定する利用者 P3501〜P3600 | 100 人の利用者（P3501〜P3600）の職業・年齢・PC の環境と、足りない要素 | [想定する利用者 P3501〜P3600](design/user-personas-35.md) | 設計中 | 2026-12-17 |
| 想定する利用者 P3601〜P3700 | 100 人の利用者（P3601〜P3700）の職業・年齢・PC の環境と、足りない要素 | [想定する利用者 P3601〜P3700](design/user-personas-36.md) | 設計中 | 2026-12-17 |
| 想定する利用者 P3701〜P3800 | 100 人の利用者（P3701〜P3800）の職業・年齢・PC の環境と、足りない要素 | [想定する利用者 P3701〜P3800](design/user-personas-37.md) | 設計中 | 2026-12-17 |
| 利用者の補助機能（第二十二陣） | 利用者の足りない要素に挙がった 25 件の候補（U5001〜U5025） | [利用者の補助機能（第二十二陣）](design/user-utilities-22.md) | 設計中 | 2026-12-16 |
| 利用者の補助機能（第二十三陣） | 利用者の足りない要素に挙がった 25 件の候補（U5201〜U5225） | [利用者の補助機能（第二十三陣）](design/user-utilities-23.md) | 設計中 | 2026-12-16 |
| 利用者の補助機能（第二十四陣） | 利用者の足りない要素に挙がった 25 件の候補（U5301〜U5325） | [利用者の補助機能（第二十四陣）](design/user-utilities-24.md) | 設計中 | 2026-12-17 |
| 利用者の補助機能（第二十五陣） | 利用者の足りない要素に挙がった 25 件の候補（U5401〜U5425） | [利用者の補助機能（第二十五陣）](design/user-utilities-25.md) | 設計中 | 2026-12-17 |
| 利用者の補助機能（第二十六陣） | 利用者の足りない要素に挙がった 25 件の候補（U5501〜U5525） | [利用者の補助機能（第二十六陣）](design/user-utilities-26.md) | 設計中 | 2026-12-17 |
| テキスト表現 | Tokenizerと入力表現 | [TokenizerとText Representation](design/tokenizer-and-text-representation.md) | 設計中 | 2026-12-04 |
| 構造化・言語特化 | 構造化言語と言語別の前処理 | [構造化言語と言語特化](design/structured-and-language-specific-models.md) | 設計中 | 2026-12-18 |
| 効率化言語モデル手法（TAH） | 資源の少ない利用者向けの新手法 | [TAH（Tomiya Adaptive Hybrid）](design/tah-adaptive-hybrid.md) | 2026-12-17 |
| 文脈と構造化入力 | 文脈情報と構造化された入力 | [Contextと構造化Input](design/context-and-structured-input.md) | 設計中 | 2026-12-04 |
| 学習方式 | 学習の方法の種類と選び方 | [学習方式](design/training-methods.md) | 設計中 | 2026-12-04 |
| 学習段階 | 学習のStageとPipeline | [Training Stage / Pipeline](design/training-stages.md) | 設計中 | 2026-12-04 |
| LLM学習 | LLMの学習設計 | [LLM学習](design/llm-training.md) | 設計中 | 2026-12-04 |
| 蒸留・Teacher | Teacherモデルを使った学習 | [Teacher / Distillation](design/distillation-and-teacher.md) | 設計中 | 2026-12-04 |
| 反復Prune | 利用状況に基づく剪定と再学習 | [Iterative Usage-Guided Prune / Retrain](design/iterative-prune-retrain.md) | 設計中 | 2026-12-04 |
| 容量の再配分 | 容量の再利用と再配分 | [Capacity Recycling](design/capacity-recycling.md) | 設計中 | 2026-12-04 |
| 小型モデル戦略 | 用途特化の小型モデルの方針 | [小型用途特化モデル戦略](design/small-model-strategy.md) | 設計中 | 2026-12-04 |
| 用途特化モデルの例 | 具体的な用途ごとの設計例 | [用途特化モデルの設計例](design/specialized-model-examples.md) | 設計中 | 2026-12-04 |
| Code Model | コード向けモデルの設計 | [Code Model設計](design/code-models.md) | 設計中 | 2026-12-04 |
| 組み込みモデル | ゲーム・アプリ組み込み用モデル | [ゲーム・アプリ組み込みModel設計](design/game-embedded-models.md) | 設計中 | 2026-12-04 |
| 複数Modelの組み合わせ | 複数Modelを組み合わせる方法 | [複数Modelの組み合わせ](design/model-composition.md) | 設計中 | 2026-12-04 |
| サイズと資源予算 | RAM/VRAM/遅延などの資源予算 | [Model Size / Resource Budget](design/model-size-and-budget.md) | 設計中 | 2026-12-04 |
| 容量軽量化 | 学習・配布・実行で使う軽量化手法と投入段階 | [容量軽量化の手法と投入段階](design/footprint-reduction-methods.md) | 設計中 | 2026-12-04 |
| GGUF量子化 | 配布段階で水準を選び、品質と容量を並べて確認する | [GGUF量子化の配布設定](design/gguf-quantization-distribution.md) | ドラフト | 2026-12-04 |
| Strata連携 | Strataへ接続する導入機の範囲・権限・試験 | [Strata連携Runtime MOD（導入機）](design/strata-runtime-adapter.md) | 設計中 | 2026-12-04 |
| アプリ純正Runtime | 学習済みモデルを読み込み生成・評価する純正Runtime | [アプリ純正の言語モデルRuntime](design/runtime-native.md) | ドラフト | 2026-12-09 |
| OpenAI互換ローカルランタイム | 手元のOpenAI互換サーバーの通信部分（ループバックだけ）と、配信のストリーム応答（SSE） | [OpenAI互換ローカルランタイム](design/openai-compatible-runtime.md) | 実装済み（通信部分・配信のSSE） | 2026-12-13 |
| マルチモーダル入出力 | 画像から文章・文章から画像・判断モデルの入出力 | [マルチモーダル入出力](design/multimodal-tasks.md) | ドラフト | 2026-12-09 |
| モデルパッケージ | 会話・画像生成・画像説明の成果物を一つにまとめ、種類ごとに実行する | [モデルパッケージ](design/model-package.md) | 実装中 | 2026-12-09 |
| 評価 | 学習後の評価設計 | [Evaluation](design/evaluation.md) | 設計中 | 2026-12-04 |
| 成果物の寿命 | Model Artifactの生成から廃棄まで | [Model Artifact Lifecycle](design/model-artifact-lifecycle.md) | 設計中 | 2026-12-04 |
| 層の連番シャード | 推論の順の連番ファイルと目次 | [Layer Shards](design/layer-shards.md) | 設計中 | 2026-12-16 |
| 実行環境の能力 | Runtimeが満たす能力の契約 | [Runtime Capability Contract](design/runtime-capability-contracts.md) | 設計中 | 2026-12-04 |
| テスト・互換性 | テストの方針と互換性の確認 | [Testing / Compatibility](design/testing-and-compatibility.md) | 設計中 | 2026-12-04 |

## 仕様書・ドラフト

Core・MOD・保存形式など、機械的に扱う仕様です。ドラフトは未確定のため、実装前に現行仕様へ整理します。

| 文書 | 何が分かるか | 状態 |
| --- | --- | --- |
| [Project Format v1](project-format-v1.md) | Projectの保存形式 | 仕様 |
| [Flow v1 Draft](flow-v1-draft.md) | Flowの定義と実行の仕様 | ドラフト |
| [MOD Protocol v1](mod-protocol-v1.md) | MODとCoreの通信仕様 | 仕様 |
| [MOD Package v1](mod-package-v1.md) | MODの配布単位と構成 | 仕様 |
| [Benchmark v1 draft](benchmark-v1-draft.md) | ベンチマーク定義の形式・採点・結果の保存 | ドラフト |
| [Stage Run v1 draft](stage-run-v1-draft.md) | タスクの段階実行・保存・再開の形式 | ドラフト |
| [Editor Integration v1 draft](editor-integration-v1-draft.md) | エディタ（VS Code の Copilot など）から `oll mcp` で Project を動かす仕様 | ドラフト |
| [Model Capabilities draft](model-capabilities-draft.md) | Model Capabilityの仕様案 | ドラフト |
| [Model Artifact Formats v1 draft](model-artifact-formats-v1-draft.md) | Model Artifactの保存形式案 | ドラフト |
| [Runtime Export v1 draft](runtime-export-v1-draft.md) | 外部Runtime向け出力の仕様案 | ドラフト |
| [Low-memory model streaming draft](low-memory-streaming-draft.md) | 低メモリでのModel読み込み案 | ドラフト |
| [Resource Safety and Emergency Stop draft](resource-safety-draft.md) | 資源の安全策と緊急停止の案 | ドラフト |
| [Agent Presets v1 draft](agent-presets-v1-draft.md) | Agent Presetの仕様案 | ドラフト |
| [MoE design draft](moe-design-draft.md) | MoE構成の設計案 | ドラフト |
| [Official Autonomous Agent draft](official-autonomous-agent-draft.md) | 公式自律Agentの設計案 | ドラフト |

## 利用者向けドキュメント

| 文書 | 何が分かるか |
| --- | --- |
| [利用者向けドキュメント（日本語）](jp/README.md) | 日本語の利用者向け入口 |
| [一般の人向けの導入手順](guides/install-general-users.md) | Windows・macOS・Linux ごとの導入から、学習を始めるまでの手順 |
| [画面操作（GUI）](jp/画面操作.md) | GUIでの操作手順 |
| [コマンド操作（Shell / CLI）](jp/コマンド操作.md) | CLIでの操作手順 |
| [利用者向けの CLI の使い方（補助機能と取得の手順）](design/user-cli-guide.md) | 実際に動く CLI の引数の読み方と、その結果の見方 |
| [用語集](jp/用語集.md) | 利用者向けの用語 |
| [User Documentation（English）](en/README.md) | English entry for users |
| [GUI Guide](en/gui.md) | GUI operation guide in English |
| [Shell / CLI Guide](en/shell.md) | CLI guide in English |
| [User Glossary](en/glossary.md) | Glossary in English |

## 判断記録

- [判断記録（ADR）の一覧](design/decisions/README.md)。1判断1ファイルで、理由・却下案・置換関係を残す（[ADRテンプレート](../.claude/cloud-rules/ADR_TEMPLATE.md)）。

## 検証

- 目次・リンク・要約の検査: `python3 tools/check_docs.py`
- リンク切れの検査: `python3 tools/check_links.py <文書...>`
- 検査で出た警告（要約の項目不足など）は、該当文書を更新する作業と同じ作業で直す。
