# TaskとModel Capability

> 目的: 学習させるTaskと、学習後にRuntimeが提供するCapabilityを分けて定める。
> 状態: ドラフト
> 最終確認日: 2026-12-04

Status: **draft**

## 1. TaskとCapabilityを分ける

**Task** は「何を学習させるか」です。

**Capability** は「学習後のModelがRuntimeで何を提供するか」です。

例:

```text
Task: instruction_code_edit
        ↓ training
Capability: model.code.transform
```

複数のTraining Recipeが同じCapabilityを作っても構いません。

## 2. Initial Task families

### Text Generation

入力:
- prompt / context

出力:
- text

Capability:
- `model.text.generate`

Recipe候補:
- Decoder-only;
- Encoder-Decoder.

### Text Transform / Edit

入力:
- source text;
- instruction;
- optional structured context.

出力:
- transformed text.

Capability:
- `model.text.transform`

用途:
- rewrite;
- translation;
- code edit;
- style transform;
- template modification.

### Code Transform

入力:
- code;
- instruction;
- optional symbol/function context.

出力:
- updated code or structured edit.

Capability:
- `model.code.transform`

重要:
モデルが全文コードを生成するRecipeと、Edit Operationだけを返すRecipeの両方を許可します。

### Classification

入力:
- text/context.

出力:
- class / label.

Capability:
- `model.text.classify`

### Decision / Judgment

入力:
- text-bearing state;
- typed questions / candidates.

出力:
- boolean / choice / score / probability.

Capability:
- `model.decision.evaluate`

### Extraction

入力:
- text.

出力:
- spans / fields / structured values.

Capability:
- `model.text.extract`

### Fill / Template Completion

入力:
- template;
- variables/context;
- instruction.

出力:
- filled fields or completed text.

Capability:
- `model.text.fill`

### Ranking

入力:
- query/context;
- candidates.

出力:
- scores / ranking.

Capability:
- `model.rank`

### Embedding

入力:
- text.

出力:
- vector.

Capability:
- `model.embedding.create`

## 3. Task Definition

Task Recipeは少なくとも以下を宣言します。

```json
{
  "id": "official.task.code-transform",
  "inputs": {
    "source": "text",
    "instruction": "text"
  },
  "outputs": {
    "result": "text"
  },
  "capability": "model.code.transform",
  "dataset_contract": "official.dataset.code-transform.v1",
  "supported_recipe_families": [
    "encoder_decoder",
    "decoder_only",
    "structured_edit"
  ]
}
```

Task定義はModel Architectureを固定しません。

## 4. Dataset Contract

TaskごとにTraining Dataの意味を定義します。

Code Transform例:

```json
{
  "source": "if (value > limit) { warn(); }",
  "instruction": "条件を80以上にしてください",
  "target": "if (value >= 80) { warn(); }"
}
```

Structured Edit RecipeならTargetを:

```json
{
  "operation": "replace_condition",
  "operator": ">=",
  "right": 80
}
```

としても構いません。

## 5. Evaluation Contract

Taskは推奨Metricも宣言できます。

例:

- Classification: accuracy / F1等;
- Ranking: ranking metric;
- Extraction: field/span correctness;
- Code Transform: compile/test/result equivalence;
- Text Generation: task-specific evaluator;
- Decision: held-out correctness / calibration;
- Template Fill: exact field correctness.

Metric実装はEvaluator MODです。

## 6. User-defined Task

利用者は独自Taskを作れます。

必要なのは:

- input schema;
- output schema;
- dataset mapping;
- target Capability;
- compatible Training Recipe;
- evaluation.

Core変更は不要です。


## 7. Taskは実装方式を意味しない

同じTaskは異なるMethodで実装できます。

例:

```text
Task: text_classification

Rule
Linear Classifier
CNN
GRU
Transformer Encoder
Judgment Model
```

Task Definitionの `supported_recipe_families` は互換性Hintとして残せますが、Method Provider / Recipe Catalogが実際の候補を宣言する方を優先します。

## 8. Task Port Contract

Task Compositionのため、Task input/outputはnamed portとして扱います。

CompositionではStep全体を曖昧に渡さず、どのoutput portをどのinput portへ接続するか保存します。

詳細は `docs/design/typed-task-composition.md`。

## 9. 判断 Task の学習経路（実装状況）

- 実装済み: 判断 Task（text→label）は `judgment_train` で線形分類の Recipe を学習し、成果物に `task.json`（形式 `open-llm-learner.judgment-task` 版 1、input・output・runtime）を残します。
- `judgment_predict` と `judgment_evaluate` は、`task.json` があれば結びつきを確かめます。形式違い・別の Task への書き換えは INVALID_INPUT で拒否します。`task.json` の無い従来の成果物は、従来どおり通します。
- 画像の判断（U226）: 画像入力の判断 Task（image→label・image-label）は、画像分類（image_label）に接続しました。学習は `judgment_image_train`、予測は `judgment_image_predict`、評価は `judgment_image_evaluate` で、task.json に `input: image` と `runtime: image-label` を残します。入力を文字の Runtime で扱うと拒否し、結びつきを書き換えた成果物も拒否します（試験 `test_judgment_image.py` の 3 件）。評価の表は `judgment_image_report`（U228）で、結びつきを確かめてから返します（試験 `test_judgment_image.py`）。限界: 画像の判断の学習データは、画素の格子（4×4 に平均）の特徴に限ります。
- 画像説明との区別（U663）: 画像入力の判断は実装済みで、未対応ではありません。画像→文章の説明（img2txt）は判断 Task とは別の経路で、Capability の `image_describe`（モデルのパッケージに画像説明の役割があること）で有効かどうかを示します。判断の Task は画像からラベルを返し、説明文は返しません。
- 判断の詳細: `judgment_report` は、ラベル別の適合率・再現率・F1・混同行列を返します（同じ `task.json` の検査を通します）。試験は `JudgmentReportTest` です。

### N-gram による判断（U189・実装済み）

- 決めたこと: 判断 Task（text→label）を、ラベルごとの N-gram 言語モデルで行う Runtime `ngram-label` を置きます。学習はラベルごとに文を連ねて表を作り、予測は各ラベルの表で文の負の対数尤度を比べて、最も小さいラベルを返します。
- 入出力: 学習は `dataset`（ラベル<TAB>文）・`out_dir`・`order`（2〜8、既定 3）・`k`（既定 0.1）。予測は `text`、評価は `dataset`（同じ形式）です。
- 成果物: `ngram_label.json`（形式 `open-llm-learner.ngram-label` 版 1）と `task.json`（runtime は `ngram-label`）。
- 結びつき: `bind_task` と `check_bound_task` は、ランタイム名を引数で受けます（既定は `linear-text`）。線形分類の成果物は従来どおり通り、別のランタイムの成果物を N-gram の予測に使うと拒否されます。
- 限界: 確率は、ラベルごとの負の対数尤度の和のソフトマックスです。ラベル間の不均衡は補正しません。文が order より短い時は予測を拒否します。
- 試験: `test_ngram_label.py`（6 件。学習、予測、確率、評価、誤った入力、別のランタイムの拒否）と、Go の `ngram_label_entry_test.go`。

### Text CNN による判断（U190・実装済み）

- 決めたこと: 判断 Task（text→label）を Text CNN で行う Runtime `text-cnn-label` を置きます。学習・予測・評価は `text_cnn.py` に任せ、判断 Task の結びつき（`task.json`）を足します。
- 入出力: 学習は `text_cnn_train` と同じ要求（`dataset`・`out_dir`・`emb`・`filters`・`widths`・`epochs`・`lr`・`seed`）。予測は `model_dir` と `text`、評価は `model_dir` と `dataset` です。
- 成果物: Text CNN の `cnn.json` と `cnn.pt`、および `task.json`（runtime は `text-cnn-label`）。
- 結びつき: 予測と評価の前に、`task.json` が必ず有ることを確かめます。結びつきの無い Text CNN の成果物（`text_cnn_train` だけで作ったもの）や、別のランタイムの成果物は拒否します。
- 限界: 学習データのラベルは 2 種類以上にします。確率と正解率の決め方は `text_cnn.py` と同じです。
- 試験: `test_text_cnn_label.py`（6 件。学習と結びつき、予測、評価、結びつきの無い成果物、別のランタイムの成果物、1 ラベルのデータ）と、Go の `text_cnn_label_entry_test.go`。

### Hybrid による判断（U191・実装済み）

- 決めたこと: 判断 Task（text→label）を Hybrid（CNN→GRU）で行う Runtime `hybrid-label` を置きます。学習・予測・評価は `hybrid.py` に任せ、判断 Task の結びつき（`task.json`）を足します。
- 入出力: 学習は `hybrid_train` と同じ要求（`dataset`・`out_dir`・`emb`・`filters`・`hidden`・`epochs`・`lr`・`seed`）。予測は `model_dir` と `text`、評価は `model_dir` と `dataset` です。
- 成果物: Hybrid の成果物と `task.json`（runtime は `hybrid-label`）。
- 結びつき: 予測と評価の前に、`task.json` が必ず有ることを確かめます。結びつきの無い Hybrid の成果物や、別のランタイムの成果物は拒否します。
- 限界: 学習データのラベルは 2 種類以上にします。確率と正解率の決め方は `hybrid.py` と同じです。
- 試験: `test_hybrid_label.py`（6 件。学習と結びつき、予測、評価、結びつきの無い成果物、別のランタイムの成果物、1 ラベルのデータ）と、Go の `hybrid_label_entry_test.go`。

### SSM による判断（U192・実装済み）

- 決めたこと: 判断 Task（text→label）を、ラベルごとの SSM（状態空間モデル）で行う Runtime `ssm-label` を置きます。学習はラベルごとに `ssm_train` を呼び、予測は各ラベルの SSM で文の負の対数尤度の和を比べて、最も小さいラベルを返します。確率はそのソフトマックスです。
- 入出力: 学習は `dataset`（ラベル<TAB>文）・`out_dir`・`dim`・`epochs`・`lr`・`seed`。予測は `text`（2 文字以上）、評価は `dataset`（同じ形式）です。
- 成果物: `ssm_label.json`（形式 `open-llm-learner.ssm-label` 版 1）、ラベルごとの SSM の成果物（`label_0`・`label_1` …）、`task.json`（runtime は `ssm-label`）。
- 語彙に無い文字: 各ラベルの語彙に無い文字は、log(語彙の数+1) の固定の費用として数え、文脈からは外します。語彙の違うラベル同士でも比べられるようにするためです。
- 結びつき: 予測と評価の前に、`task.json` が必ず有ることを確かめます。結びつきの無い SSM の成果物や、別のランタイムの成果物は拒否します。
- 限界: 文は 2 文字以上にします。ラベルごとに別々の語彙を持つため、語彙に無い文字の費用は近似です。
- 試験: `test_ssm_label.py`（8 件。学習と結びつき、予測、評価、語彙に無い文字、1 文字の文、結びつきの無い成果物、別のランタイムの成果物、1 ラベルのデータ）と、Go の `ssm_label_entry_test.go`。

- Go の入口からの往復（U214）: `judgment_roundtrip_test.go` の `TestJudgmentRoundTripOverGo`（学習で判断 Task が書かれ、予測と評価が通る）。
- Go の入口からの往復（U222）: `judgment_report_roundtrip_test.go` の `TestJudgmentReportMatchesEvaluateOverGo`（レポートと評価の正解率・行数が一致し、両方のラベルの指標がある）。
