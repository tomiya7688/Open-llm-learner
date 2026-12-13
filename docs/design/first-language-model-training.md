# 最初の言語モデル学習（Transformer・LSTM）

> 目的: テキストから小さな言語モデルを学習し、成果物を作り、続きを生成・評価できる最初の経路を定める。
> 状態: 実装済み（v0.1.0 の参照MOD。GPU の実機は未確認）
> 最終確認日: 2026-12-06

## 要約

公式の学習MOD `official.train` を追加した。テキスト（UTF-8）から、decoder-only の Transformer・LSTM・GRU・Llama 系・Hybrid（線形状態と注意の交互、U463）を学習し、設定・重み・学習の記録を1つのフォルダに残す。同じ成果物から続きを生成し、検証データの損失と複雑さ（perplexity）を出せる。計算は PyTorch（`trainer.py`）が行い、MOD は進捗の中継と誤りの符号づけを行う。GPU があれば cuda、無ければ cpu で動く。HF の GQA は複製せず KV の頭数のまま取り込む（U472）。保存の前には退避先の空きを確かめ、超える時は止めずに警告する（U474。`CapacityHook`、train への接続は別の単位）。

## 範囲

- 含む: 文字（バイト）単位の語彙、Transformer（因果マスク付き）、LSTM、GRU（`arch` が gru）、Llama 系（`arch` が llama、RMSNorm・RoPE・SwiGLU の因果的な Transformer。llama.cpp が読む構造と同じ名前）、AdamW による学習、既存の成果物からの微調整、検証データでの評価、生成（温度・乱数の種）。
- 重みの書き出し（`export`）: float32 の重みを safetensors 形式（ヘッダーの長さ・JSON のヘッダー・生データ）で書く。外部の読み込みは別の単位。
- 含まない: 大規模な事前学習の本格的な規模（GPU が要る。小さな規模で同じ規則を試験する）。Dataset Contract の全体は Dataset MOD の単位。評価の指標のトークン数は、バイトペア符号化の単位で含めた。全結合への LoRA は `lora_target` の all、GGUF は `export_gguf` で含めた。

## 決めたこと

- 語彙はバイト（0〜255）にする。語彙の学習を要らなくし、どの言語のテキストも扱えるようにするため。
- 計算は PyTorch に任せ、MOD は Go のまま残す。Go の MOD は `trainer.py` を実行ファイルに埋め込み、配布先で別ファイルを要らなくする。
- Python は `OLL_PYTHON` で指定でき、既定は `python3`。
- 学習の損失（学習・検証とも）が有限にならない時は、学習を止めて `lr` を下げるよう知らせる。
- 入力は標準入力の JSON で渡す（長い prompt を、引数の長さの上限に当てないため）。Python は `OLL_PYTHON` で指定でき、既定は `python3`。
- 誤りの符号: 利用者が直せる入力の誤りは `INVALID_INPUT`、Python が起動できない時と PyTorch が無い時は `PYTHON_UNAVAILABLE`（セットアップの案内つき）、学習中の失敗は `TRAIN_FAILED`。
- 乱数は種（`seed`）で固定し、同じ入力から同じ重みが出るようにする（同じ計算装置の範囲）。
- 学習の窓は、正解の末尾が最後の語彙まで届くように取る（末尾の1バイトを捨てない）。
- 再開（`resume: true`）は、同じ out_dir の `checkpoint.pt` から続ける。構造（arch・次元・層・頭・文脈）と学習条件（seed・lr・batch_size）、学習データの大きさが違えば入力の誤りとして止める。steps は延ばして再開できる。チェックポイントが無ければ、最初から学習し、その旨を `resume` の出来事で知らせる。新しく学習（`resume: false`）する時は、前の `checkpoint.pt` を消し、古い状態が混ざらないようにする。乱数とオプティマイザの状態も戻すため、一度に学習した結果と一致する（CPU で確かめた）。

## 動作と入出力

| 動作（capability） | 入力 | 出力 |
| --- | --- | --- |
| `train`（`model.language.train`） | `dataset`（テキストのパス）、`out_dir`、設定（`arch`・`d_model`・`n_layer`・`n_head`・`context`・`steps`・`batch_size`・`lr`・`seed`・`valid_fraction`・`log_every`・`device`・`checkpoint_every`・`resume`・`vocab_merges`（0 から 2000。0 はバイト語彙）・`method`（`adamw` か `sgd`））、任意の `init_model_dir`（微調整の出発点にする既存の成果物のフォルダ）、任意の `dataset_contract`（データ契約）、任意の `lora_rank`（0 は LoRA を使わない）・`lora_target`（head または all、既定 head） | 検証の損失・perplexity・学習の記録 |
| `generate`（`model.language.generate`） | `model_dir`、`prompt`、`max_new_tokens`、`temperature`、`seed`、`device` | `text`（プロンプトを含む全体）、`continuation` |
| `evaluate`（`model.language.evaluate`） | `model_dir`、`dataset`、`device` | `loss`、`perplexity`、`bytes`（バイト数）、`tokens`（統合後の語彙の数）、`chars`（UTF-8 の文字数） |
| `export`（`model.language.export`） | `model_dir`、`out_path`（書き出す `.safetensors` のパス） | `out_path`、`tensors`（テンソル数）、`parameters`、`bytes` |
| `export_manifest`（`model.language.export_manifest`） | `model_dir`、`out_path`（書き出す `manifest.json` のパス） | `out_path`、`files`（記録したファイル数）、`tensors`（テンソル数） |

進捗は `progress` の Core イベントとして届く（学習の step と損失）。

## 使い方（入出力の例）

学習MODへは、標準入力に JSON を渡す形で動作を呼ぶ。動作は `train`・`generate`・`evaluate`・`export`・`export_gguf`・`export_manifest` の六つ。

例（学習）:

```json
{"dataset": "corpus.txt", "out_dir": "model", "arch": "transformer", "d_model": 64, "n_layer": 2,
 "n_head": 4, "context": 64, "steps": 200, "batch_size": 16, "lr": 0.003, "seed": 0, "device": "auto"}
```

例（微調整と LoRA）: 上の入力に `"init_model_dir": "model"`（構造を揃える）と `"lora_rank": 8` を足す。新しい出力先（`out_dir`）を指定する。

例（生成）: `{"model_dir": "model", "prompt": "the ", "max_new_tokens": 80, "temperature": 0.8, "seed": 1}`

例（書き出し）: `{"model_dir": "model", "out_path": "model/model.safetensors"}`

誤りの符号:

| 符号 | 意味 | 利用者の直し方 |
| --- | --- | --- |
| INVALID_INPUT | 入力・成果物の誤り（型、範囲、構造の不一致、データが短い、契約の型違い） | メッセージのとおりに入力を直す |
| PYTHON_UNAVAILABLE | Python か PyTorch が無い | `tools/setup_train_env.sh` で PyTorch を入れる |
| TRAIN_FAILED | 学習中の失敗（損失が有限でない、想定外の例外） | lr を下げる、データを確かめる |

## 成果物のフォルダ

- `config.json`: 形式（`open-llm-learner.language-model` 版 1）、語彙（`byte`・256。`vocab_merges` が 1 以上なら `bpe` と `256 + vocab_merges`）、設定。
- `tokenizer.json`: 形式（`open-llm-learner.tokenizer` 版 1）、語彙の種類（`byte` か `bpe`）、統合の規則（`[a, b]` の列）。バイト語彙では空の列を書く。生成と評価は、ここに書いた規則で符号化・復号する。読み込み時に、形式・版・種類・各規則の番号（それより前に作られた番号だけ）を検査し、壊れていれば INVALID_INPUT で止める。
- `model.pt`: 重み（`state_dict`。読込みは `weights_only`）。
- `train_log.json`: 損失の推移、検証の損失、PyTorch の版、データの大きさ、パラメータ数。
- `model_card.md`: 人が読める説明書。構造・パラメータ数（学習する数）・語彙・データの大きさ・検証の損失と複雑さ（perplexity）・学習の時間と device・データ契約・使い方を日本語で書く。学習の最後に一時ファイル経由で書く。
- `checkpoint.pt`（`checkpoint_every` が 1 以上の時）: 途中の重み・オプティマイザ・step・損失の推移・乱数の状態・構造の要約。一時ファイルから置き換えて保存するため、途中で壊れない。

## 権限

`host.filesystem.read`（学習データ）と `host.filesystem.write`（成果物のフォルダ）を宣言する。

## 試験

- Go（`core/cmd/mods/train/main_test.go`）: Transformer と LSTM の学習と成果物、生成の続き、長い prompt（300KB）、入力の誤り（INVALID_INPUT・型の誤りを含む）、オブジェクトでない入力の拒否、Python が無い時の PYTHON_UNAVAILABLE、再開が一度の学習と一致すること、構造の違う再開の拒否、lr の違う再開の拒否、新規の学習で古い checkpoint.pt が消えること、safetensors の書き出し（ヘッダーの型・形・データの範囲と、結果の数）、データ契約が成果物に記録されること、型の違う契約の拒否。LoRA で学習する数が全体より少ないこと・補正を足し込んだ成果物が評価できること、同じ seed と温度で生成が一致し seed を変えると違うこと、学習の記録に device と時間が残ること、評価の予測数。成果物の不整合（構造の違う config.json・model.pt の無い成果物）の拒否、境界値（空のデータ・batch_size 0・steps の上限超え・存在しない成果物）の拒否。学習の試験は PyTorch が無い環境では飛ばす（PYTHON_UNAVAILABLE の試験は飛ばさない）。
- データ契約（`dataset_contract`、任意）: `inputs.text` が `type: string` で、`id` が空でない文字列の契約だけを受け付ける。学習は文章（text）だけを使うため、他の入力は拒否する。受け付けた契約の `id` と入力の名前は、`config.json` の `dataset_contract` と `train_log.json` に記録する。契約が無い学習は、これまでどおり動く。Dataset Contract の全体（Mapping・Preflight・Split）は Dataset MOD の単位であり、ここでは学習の入り口の検査だけを行う。
- LoRA（`lora_rank` が 1 以上）: 低ランクの補正（A・B の二つの行列）を足し、他の重みは固定して、補正だけを学習する。`lora_rank` は d_model 以下。対象は `lora_target` で選ぶ。`head`（既定）は出力層だけ、`all` は出力層と各層の注意の射影（qkv・proj）と全結合（linear1・linear2）。`all` は transformer と llama で使え、lstm は INVALID_INPUT になる。Transformer の注意は、独立の線形層（qkv・proj）で計算するため、補正が注意に効く。旧 Transformer の成果物（`nn.TransformerEncoder` の名前）は、読み込み時に `remap_legacy_state` で今の名前へ読み替える（出力は同じになることを `test_attn_lora.py` で確かめる）。LSTM でも出力層に当てる（LSTM の内部の重みは対象外）。LSTM の LoRA は試験（TestLSTMWithLoRA）で確かめる。保存の前に補正を基の重みへ足し込むので、成果物の形と読み込み側は変わらない。`train_log.json` に学習する数（`trainable_parameters`）を残す。`config.json` に `lora_target` を残す。
- 成果物の整合: `evaluate`・`generate`・`export` の前に、`config.json` の形式と構造、`model.pt` の有無と重みの形を確かめる。合わない時は入力の誤り（INVALID_INPUT）として返す。
- 微調整: `init_model_dir` を渡すと、既存の成果物の重みを出発点にして学習する。構造（arch・次元・層・頭・文脈）が違えば INVALID_INPUT で止める。再開（`resume`）は、途中の状態を優先する。
- LSTM の再開と微調整（`lstm_resume_test.go`）: LSTM でも、途中から再開した学習が一度の学習と一致すること、構造の違う再開が INVALID_INPUT になること、Transformer の構造で LSTM の成果物を微調整しようとすると INVALID_INPUT になることを確かめる。Transformer と同じ粒度に揃えた。
- 生成と評価の境界（`boundary_test.go`）: `max_new_tokens` の範囲外（0・4097）と負の温度は INVALID_INPUT になる。温度 0 の生成は種によらず同じ続きになる。空のデータと存在しないデータの評価は INVALID_INPUT になる。評価の bytes はデータの大きさと一致し、予測数は正になる。
- 不具合の修正: 存在しないデータファイルは、以前は PyTorch の例外として TRAIN_FAILED で返っていた。利用者が直せる入力の誤りなので、`load_tokens` で先に確かめ INVALID_INPUT を返すように直した（境界試験で見つけた）。
- LoRA の境界（`lora_boundary_test.go`）: `lora_rank` が負・d_model 超えの時は INVALID_INPUT になる。LoRA で学習した成果物は、補正を重みに足し込んだ後も評価（損失が正）と生成ができる。
- GGUF の書き出し（`export_gguf`、`gguf_test.go`・`test_gguf.py`）: arch が llama の成果物を、llama.cpp が読む GGUF（版 3、`general.architecture` は llama）へ書く。名前は llama.cpp の名前（token_embd・blk.N.attn_q など）、項目は文脈・次元・層・頭・RoPE・正規化と、GPT-2 形式の語彙（tokens・merges）。他の構造は INVALID_INPUT。公式の読み取り器（gguf パッケージ）で名前・次元・値・項目を元と照らし、さらに llama.cpp の読み込みと対数尤度の照合で確かめる（下の「llama.cpp との照合」）。
- 実装状況（U721）: 対象は引き続き arch が llama だけです。他の arch は理由つきの INVALID_INPUT で拒否し、ファイルは作りません。理由は `trainer.GGUF_UNSUPPORTED_ARCH`（transformer は出力層に bias があり llama.cpp の gpt2 構造に書けない・GELU の近似も未照合、lstm と gru は再帰で対応する構造が無い、hybrid は線形状態の層が無い、moe は expert の並びが未照合）です。transformer を書けるようにするには出力層の bias を持たない構造の追加が要ります。試験は `test_gguf_arch.py`（llama の書き出しと読み戻し、6 種の arch の理由つき拒否）です。
- GRU（`gru_test.go`・`test_gru.py`）: GRU の学習・生成、出力の形、出力層の LoRA の足し込み、all の拒否。
- 他の書き出し形式（`export_manifest`、`manifest_test.go`・`test_manifest.py`）: 成果物の一覧を `manifest.json`（形式 `open-llm-learner.manifest`、版 1）に書く。内容は arch・config（学習の設定）・各ファイルの sha256 と大きさ・テンソルの形と型。純正 Runtime は読込みの前に sha256 を照らし、破損や差し替えを検出する。重みの形式は変えない（重みは safetensors か GGUF の別の書き出しで渡す）。成果物が無い時と書き出し先が無い時は INVALID_INPUT。
- export の試験（`export_header_test.go`）: 書き出した safetensors のヘッダーのテンソル数と、形から数えたパラメータ数が結果と一致する。成果物（config.json・model.pt）が無い書き出しは INVALID_INPUT になる（以前は PyTorch の例外で TRAIN_FAILED だったものを、読込みの前の確かめで直した）。
- 長い学習の保存先（U277 相当、`tools/cloud/checkpoint_store.py`）: `checkpoint.pt` を専用ブランチ `training-checkpoints*` に保存し、別の環境から取り戻す。実測の大きさは 2561 万パラメータで約 307 MB（モデルとオプティマイザの状態を含む）。GitHub の単一ファイル上限を避けるため、約 90 MB ごとに分割し、manifest.json に sha256 を書く。保存のたびに孤立したコミットで置き換え、リモートの現在の版を期待値にした強制 push（force-with-lease）で行う。古い版は残さない。保存する状態は全体（重み・オプティマイザ・乱数・step）で、縮小（fp16 化）はしない。縮小すると再開が一度の学習と一致しなくなるため。試験は `tools/cloud/test_checkpoint_store.py`（往復・分割・古い版の置き換え・main などの拒否・壊れた部分の拒否）と `test_resume_store.py`（保存先を挟んだ再開が一度の学習と一致）。
- 実機の往復（2561 万パラメータの途中の checkpoint、約 307 MB）: `training-checkpoints-long` に 4 部分で保存し、別のフォルダへ取り戻した結果の sha256 は元と一致しました（`33c79537…edb953`）。
- チェックポイントの境界（`checkpoint_boundary_test.go`）: `checkpoint_every` が 0 の時は `checkpoint.pt` を作らない。途中の状態が無いフォルダで `resume` を true にすると、最初からの学習と同じ結果になる。
- Go 側の誤りの変換（`error_mapping_test.go`）: 偽の Python（`OLL_PYTHON`）で、InputError の行は INVALID_INPUT（案内の文つき）、torch が無いのは PYTHON_UNAVAILABLE（セットアップの案内つき）、想定外の失敗は TRAIN_FAILED（最後の行を理由に）、結果の無い成功は TRAIN_FAILED になることを確かめる。PyTorch が無い環境でも動く。
- LSTM の生成と評価（`lstm_generate_test.go`）: LSTM の生成は指定の数（new_tokens）だけ続き、文の先頭にプロンプトを残す。評価の bytes はデータの大きさと一致する。
- 学習データと評価の値（`data_boundary_test.go`）: 評価の perplexity は損失の指数と一致する。UTF-8 でないバイト列も、バイトの語彙としてそのまま学習でき、学習に使ったバイト数が `train_log.json` に残る。LSTM の成果物は同じ構造の LSTM で微調整でき、lr を変えた再開は INVALID_INPUT になる。
- 手動: 小さなテキストで両方の構造を学習し、損失が下がること、生成と評価が通ることを確かめた（CPU）。

### 仕様と試験の対応

表に書いた試験の名前は `tools/cloud/check_design_tests.py` で、試験のファイルに実在するかを検査する（CI と評価で実行する）。

| 仕様 | 確かめる試験（`core/cmd/mods/train/`） |
| --- | --- |
| 学習・生成・評価・書き出しの基本 | `TestTrainWritesArtifactForEachArch`・`TestGenerateContinuesPrompt`・`TestExportWritesSafetensors` |
| 誤りの符号（INVALID_INPUT・PYTHON_UNAVAILABLE・TRAIN_FAILED） | `TestInvalidSettingIsInvalidInput`・`TestMissingPythonIsUnavailable`・`error_mapping_test.go`・`error_cases_test.go` |
| 再開（一度の学習と一致・構造と学習条件の拒否・古い checkpoint の削除） | `TestResumeMatchesFreshRun`・`TestResumeRejectsOtherStructure`・`TestResumeRejectsOtherLearningRate`・`TestFreshRunRemovesStaleCheckpoint` |
| 再開（LSTM 側） | `lstm_resume_test.go` |
| チェックポイントの境界 | `checkpoint_boundary_test.go` |
| 微調整（構造の拒否） | `TestFineTuneStartsFromModel`・`TestLSTMFineTuneRejectsOtherArch` |
| データ契約の記録と拒否 | `TestDatasetContractIsRecorded` |
| 成果物の整合 | `TestArtifactMismatchIsInvalidInput` |
| LoRA（学習する数・LSTM・範囲外の拒否・評価と生成・対象 all の学習と生成・lstm の all の拒否・未知の対象の拒否） | `TestLoRATrainsOnlyAdapters`・`TestLSTMWithLoRA`・`lora_boundary_test.go`・`TestLoRATargetAllTrainsAdaptersOnly`・`TestLoRATargetLSTMAllIsInvalid`・`TestLoRATargetUnknownIsInvalid`・`test_lora_target.py` |
| 生成の再現と入力の検査 | `TestGenerateIsReproducible`・`TestGenerateInputIsChecked`・`TestGenerateBoundaries`・`TestGreedyGenerationIsSeedFree` |
| 評価（予測数・bytes と生成の境界） | `TestEvaluateCountsPredictedTokens`・`TestEvaluateBoundaries`・`TestEvaluateOutputMatchesDataset` |
| LSTM の生成と評価 | `TestLSTMGenerateAndEvaluate` |
| GRU の学習と生成・all の拒否 | `TestGRUTrainsAndGenerates`・`TestGRURejectsAllTarget`・`test_gru.py` |
| 一覧（manifest）の書き出し | `TestExportManifestWritesFile`・`test_manifest.py` の 3 件 |
| GGUF の書き出し | `TestExportGGUFWritesFile`・`TestExportGGUFMissingModelIsInvalid`・`TestExportGGUFRejectsOtherArch`・`test_gguf.py` |
| Llama 系の構造（学習・生成・全結合と注意への LoRA・頭の次元の拒否） | `TestLlamaTrainsAndGenerates`・`TestLlamaLoRAAllAdaptersOnly`・`TestLlamaRejectsOddHeadDim`・`test_llama.py` |
| Transformer の注意への LoRA（旧成果物の読替え・出力の一致・補正が注意に効くこと・勾配） | `test_attn_lora.py`（`test_remapped_old_weights_give_the_same_logits` ほか 4 件）・`test_lora_target.py` |
| 前処理の区切り（GPT-2 形式の既知の例・連結の一致） | `test_pre_split.py` |
| 書き出しの整合（ヘッダーとの一致・成果物の無い書き出し） | `TestExportHeaderMatchesResult`・`TestExportWithoutWeightsIsInvalid` |
| 学習の記録（device・時間） | `TestTrainLogRecordsTiming` |
| 長い prompt と境界値 | `TestLargePromptIsAccepted`・`TestWrongTypeIsInvalidInput` |
| バイトペア符号化（0 はバイト語彙・統合で語彙が増える・生成の往復・評価の単位・再開の拒否・作れない数の拒否・生成の語数 0 の拒否） | `TestBPEZeroMergesIsByteVocab`・`TestBPEZeroNewTokensIsInvalid`・`TestBPEMergesAddVocab`・`TestBPEGenerateKeepsPrompt`・`TestBPEEvaluateCountsTokens`・`TestBPEResumeRejectsOtherMerges`・`TestBPEImpossibleMergesIsInvalid`・`TestBPEMissingTokenizerIsInvalid`・`TestBPETokenizerCountMustMatch`・`TestBPEBrokenTokenizerFormatIsInvalid`・`TestBPELongPromptIsAccepted`・`test_bpe.py` |
| 公式カタログの照合（版の記録・arch の食い違いの拒否・未知の id） | `TestCatalogRecipeVersionIsRecorded`・`TestCatalogRecipeWithOtherArchIsInvalid`・`TestUncatalogedRecipeIsNotMatched`・`test_recipe_catalog.py` |

## 学習手法の境界（method）

学習の手順（データの窓・損失・保存・再開・進捗）は共通にし、最適化の手法だけを名前で差し替えられるようにする。

- 入力の `method` で手法を選ぶ。既定は `adamw`（これまでどおり）。もう一つは `sgd`（運動量 0.9 の確率的勾配降下）。
- 境界は Python の `make_optimizer(params, cfg)` の一か所にする。`adamw` と `sgd` の二つを作り、それ以外の名前は `settings` の検査で INVALID_INPUT にする（`make_optimizer` でも同じ誤りを返す）。
- 試験（追加）: 保存の失敗時に既存の checkpoint と一時ファイルを守る（`test_checkpoint_atomic.py`）、評価の正解の数（`test_eval_count.py`）、GPU が無いのに cuda を指定した時の INVALID_INPUT（`TestCudaWithoutGPUIsInvalid`）、書き出しの結果とファイルの一致（`TestExportResultMatchesFile`）。
- 試験: `TestSGDTrainsAndIsFinite`（sgd で学習が有限の損失で終わる）、`TestUnknownMethodIsInvalid`（未知の名前は INVALID_INPUT）、`TestResumeRejectsOtherMethod`（手法の違う再開は INVALID_INPUT）。
- 手法は `arch_signature` に入れる。途中の状態（`checkpoint.pt`）と手法が違う再開は、学習条件の違いとして INVALID_INPUT で止める。
- MOD（Go）は手法の名前を素通しする。手法の意味は Python 側にだけ持つ。

## BPE 語彙（バイトペア符号化）

バイトの語彙は系列が長くなるため、文脈の長さで覚えられる文字数が少ない。そこで、学習データの一部の隣り合う対を統合する（BPE）語彙を選べるようにする。既定は今までどおりのバイト語彙（0〜255）である。

- 入力の `vocab_merges`（0 から 2000 の整数）で統合の数を決める。0 はバイト語彙である。
- 語彙の番号: 0〜255 は今までどおりバイト、`256 + i` は `i` 番目の統合の結果である。語彙の大きさは `256 + vocab_merges`。
- 統合の規則は**学習データの学習用の部分（検証用を除く）だけ**から、頻度の高い対から順に決める。検証データの情報が規則に入らないようにするため。同じデータと同じ数から、同じ規則が出る（決定的）。
- 規則は成果物の `tokenizer.json`（形式・統合の一覧）に保存する。生成と評価は同じ規則で符号化・復号する。
- `arch_signature` に統合の数を入れる。途中の状態（checkpoint）と統合の数が違う再開は、学習条件の違いとして INVALID_INPUT で止める。
- 評価の損失と複雑さ（perplexity）は**統合後の語彙の単位**で数える。バイトあたりの値ではないことを、評価の結果の `tokens` と合わせて示す。
- データから作れる統合の数が `vocab_merges` に届かない時（繰り返しの対が足りない時）は、成果物を残さず INVALID_INPUT で止める。
- 制限: 規則の学習は貪欲法で、大きなデータには向かない（学習に使う量を 200,000 バイトまでに絞る）。学習と符号化は、統合の数だけ列を走査するため、統合を増やすと時間が伸びる。計測では、20,000 バイトを 100 統合で符号化すると約 0.15 秒だった。優先順位の順に縮める方式も試したが、同じ結果で約 0.26 秒と遅かったため採らない。語彙の大きさが大きいほど、小さなデータでは統合が疎になる。

試験: `bpe_test.go`（統合の数 0 は従来と同じ語彙、統合の数を増やすと系列が短くなる、統合の数の違う再開は INVALID_INPUT、生成の文字列が符号化と復号で元に戻る）と `test_bpe.py`（規則の決定性、符号化と復号の往復、対の頻度の順）。

## llama.cpp との照合

`tools/cloud/check_llama_cpp.py` で、llama 構造の成果物を GGUF に書き、llama.cpp の `llama-tokenize` と `llama-perplexity` の結果を、この MOD の符号化と損失と照らします。終了コード 0 は一致です。

- トークン化: 約 1.1 万トークンのコーパスで、llama.cpp の番号と完全に一致します。
- 対数尤度: この MOD が 51.1990、llama.cpp が 51.1989 で一致します（許容 1%）。
- 採点の規則は llama.cpp に合わせます。各 32 トークンの窓の後半（位置 16 以降）だけを採点します（`perplexity.cpp` の `first = n_ctx/2`）。窓の全体を採点すると約 1.5% 高く出ます。以前の未一致は、この採点の範囲の違いが原因でした。

## 制限と残件

- GPU での動作は、この環境（GPU なし）では確かめていない。`tools/setup_train_env.sh` が GPU の有無で版を選ぶ。
- 既定の語彙はバイトのため、系列は文字より長くなる。`vocab_merges` で BPE 語彙を選べるが、規則の学習は貪欲法で小さなデータ向けである。
- Model Recipe との接続は最小限にとどめた。学習の入力に `recipe`（`id` と `settings`）を渡すと、`settings` の値を既定として使い、要求に書いた値が優先する。`settings` の未知のキーと、`id` の無い形は INVALID_INPUT になる。公式カタログとの照合は、言語モデルの id を次のとおり定めて行う（`official-recipe-catalog.md` の「言語モデルの id」）: `small-decoder-generator`（版 1・transformer）と `rnn-gru-lstm`（版 1・lstm）。カタログの id で arch が食い違えば INVALID_INPUT。カタログに無い id は照合せず、版は null になる。
  成果物（`config.json`・`train_log.json`）には使った Recipe の `recipe_id` を残す。利用者が直接の要求で `recipe_id` を書いても記録は変わらない。公式カタログ（`official-recipe-catalog.md`）との照合は、`catalog_match` で行い、成果物の `recipe_catalog`（id と版）に残す。
- Dataset Contract の全体（Mapping・Preflight・Split）は Dataset MOD の単位であり、ここでは学習の入り口の検査だけを行う。

## 評価の表（eval_table）

- 実装済み: `eval_table` は、同じ生のテキストのデータで複数の成果物（n-gram と神経の言語モデル）を評価し、困惑度の低い順の表と最良の成果物を返します。種類は成果物のファイル（`ngram.json`・`ssm.json`、または `arch` を持つ `config.json`）で見分けます。SSM の困惑度は文字単位のため、表の各行に `unit`（`byte` または `char`）を記録し、単位の違う値を同じ目盛りで比べないことを示します。
- 画像の説明文（U186）: `image_dataset`（{pixels, text} の配列）を渡すと、img2txt の成果物を同じ表に並べます。困惑度は byte あたりで、他の成果物と同じ単位です。画像のデータが無い時は拒否します。
- 限界: 入力は生のテキストと、画像の説明文の二種類です。ラベル付きの判断データは、それぞれの評価（`judgment_report`）を使います。
- 試験: `test_evaltable.py`（実際の GRU と n-gram を並べる試験、SSM の単位を確かめる試験を含む）。

## データの検査（dataset_check）

- 実装済み: `dataset_check` は学習の前にデータの形を確かめます。種類は `text`（生のテキスト）・`labelled`（ラベル<TAB>文）・`images`（画像と説明文の JSON）の三つです。
- 種類は `text`・`labelled`・`images`（画像と説明文）・`image_labelled`（画像とラベル）の四つです。
- 報告: 件数・バイトの種類・壊れた行の番号・重複・ラベルごとの件数・件数が 2 未満のラベルの警告を返します。壊れた画像（チャネルの混在、縦横が 4 の倍数でない）と空のテキストは拒否します。
- 限界: 検査は形と件数だけです。内容の正しさ（ラベルの付け方）は見ません。
- 試験: `test_datacheck.py`。

## 手順の実行器（pipeline_run）

- 実装済み: `pipeline_run` は、op の手順（`spec.steps`）を順に実行する周辺の実行器です。手順の `save_as` で結果を保存し、後の手順の引数に `${名前.キー}` で渡せます（例: n-gram の学習の `out_dir` を評価の表へ渡す）。
- 失敗した手順で止まり、手順ごとの `ok`・結果・失敗の理由を報告します。許されていない op（`pipeline_run` 自身を含む）と、形の誤り（重複した `save_as`・50 件を超える手順）は拒否します。
- 限界: 手順は直列です（並列はありません）。手順を組むのは人か外部のスクリプトで、この実行器は自分で手順を考えません。
- 試験: `test_pipeline.py`（受け渡し・失敗での停止・拒否・実際の n-gram の連結）。

- 評価の表の境界値: `test_evaltable_edges.py`（7 件）。同じ困惑度の並び、空の入力の拒否、成果物でないフォルダの拒否、SSM の単位 char を確かめる。
- 再開と LoRA: `test_resume_lora.py`（2 件）。LoRA の対象を all にした学習を step 3 の checkpoint から再開すると、一度の学習と同じ重みになること、lora_target が違う再開は INVALID_INPUT になることを確かめる。

- GGUF の書き出しの境界: Go の `TestExportGGUFEdgesAreInvalid` で、書き出し先のフォルダが無い・出力先が空・model.pt の無い成果物を INVALID_INPUT で拒否することを確かめる。

- BPE の符号化の高速化: `encode_bpe` は `bpe_fast.py` の連結リストと位置の索引で統合します。結果は規則の順に当てた逐次の結果と一致し、20,000 バイト・100 規則で約 0.17 秒から約 0.014 秒になりました（同じ入力での計測）。試験は `test_bpe_fast.py`（3 件。ランダムな入力での一致、重なる対、空の入力）です。

- BPE の規則の学習: `learn_merges` は対の数えを一度だけ行い、統合で変わった区切りの分だけ差し引いて足します。毎回数え直す基準の方法と同じ規則を返し（試験 `test_bpe_learn.py` の 2 件で確かめる）、20,000 バイト・100 規則で約 0.58 秒から約 0.16 秒になりました（同じ入力での計測）。

## 配信・接続の入口の拒否（Go 入口の試験）

- 実装済み: `entry_reject_test.go`（`TestEntryRejectsBadInputsOverGo`）。Dataset Mapping の宛先の誤りは、Go の入口からエラーになり、出力を書かないことを確かめる。OpenAI 互換ランタイムの外部の接続先は、Go の入口から拒否されることを確かめる。

## 用途プリセットと学習規則（U206・U207）

`core/cmd/mods/train/presets.py` に、用途ごとのプリセット（会話・分類・名前の生成・短いコード）と、学習規則（試す・標準・慎重）を持ちます。op は `preset_list` と `preset_apply` です。

- `preset_apply` は、プリセットと規則を一つの recipe（`{id, settings}`）にまとめます。利用者の値（`overrides`）は、その後に上書きします。
- 作った recipe は、既存の学習の入力 `recipe` にそのまま渡せます。`trainer.settings` で必ず検査します（範囲外・未知のキーは拒否）。
- 試験は `test_presets.py` の 5 件です。全てのプリセット × 規則の組が、学習の検査を通ります。

### 追加のプリセット（U456）

- `character`（口調を学ぶ小さな Transformer）、`calc`（四則演算の式。文脈 24・バイト語彙）、`lora-base`（LoRA の補正が効きやすい小さな汎用の土台）を足しました。
- `lora-base` は `lora_rank` 4 と `lora_target` all（全層の全結合）を既定に持ちます。土台の学習では `overrides` で `lora_rank` を 0 に上書きし、口調を足す時は既定のまま `init_model_dir` に土台を渡します（構造が同じ必要があります）。
- 試験は `test_preset_lora_roundtrip.py` です。三つが全ての規則で検査を通ること、土台の学習の後に LoRA で口調を足すと成果物の形は土台と同じで、口調のデータの損失が下がることを確かめます。

### calc のデータ生成と評価（U457）

- `core/cmd/mods/train/calc_data.py` の `calc_generate` は、`seed`・`count`・`max_digits`（既定 2、1〜6）・`ops` から式と答えを決定的に作り、`out_dir` に `calc-0000.txt` から 200 式ずつ（1 行 1 式、例 `12+34=46`）書きます。引き算は答えが負にならず、割り算は割り切れます（割り算の被除数は商と割る数の積のため、桁数の上限を超えることがあります）。
- `calc_exact_match` は、成果物に式を貪欲（temperature 0）に続けさせ、先頭の数字が答えと完全に一致した割合（`exact_match`）を返します。学習と別の `seed` で評価の式を作ります。`eval_table`（困惑度の表）は変えていません。
- 試験は同じ `test_preset_lora_roundtrip.py` に、生成の決定性・形式・誤りの拒否・一致率の核・小さな学習の評価があります。

## オープンウェイトの取得（U208）

`tools/model_fetch.py` は、Hugging Face のモデルのファイル一覧を読み、`--include` のパターンに合うファイルだけを取得します。

- 接続先は `huggingface.co` の https だけです。テスト用にループバックの http だけ許します。
- ファイル名は、絶対パスや `..` を含むものを拒否します。既存のファイルは上書きしません。
- 各ファイルの sha256 と大きさを `manifest.json` に書きます。token は `fetch` の引数で受け、その要求の中だけで使い、保存しません（U942）。
- 試験は `tools/test_model_fetch.py` の 7 件です（偽の HF をループバックで立てます）。

## 学習率の規則（U209）

設定 `lr_schedule` で、学習率の決め方を選びます。

- `constant`（既定）: 学習率は `lr` のまま変えません。従来と同じです。
- `warmup_cosine`: `warmup_steps` まで直線に上げ、その後は `steps` の終わりまでコサインで `lr` の 10% まで下げます。`warmup_steps` は 0 から `steps` の整数です。
- `linear`: `warmup_steps` まで直線に上げ、`warmup_steps` の後は直線に下げ、最後の step（`steps`）で 0 にします。`warmup_steps` が 0 なら 1 step 目から下げます。
- `step`: `step_size` ごとに `lr` へ `gamma` を掛けます。`step_size` が省略（既定）なら `steps` の 1/3（1 未満にはしません）です。減衰は 1 step 目から数え、`(step - 1) // step_size` 回だけ `gamma` を掛けます。`step_size` は 1 以上の整数、`gamma` は 0 より大きく 1 以下の数で、既定は 0.5 です。`warmup_steps` とは無関係に 1 step 目から減衰するため、ウォームアップの直後に段差が出ることがあります。
- `warmup_steps` の直線の上げ方は、`constant` 以外の規則で共通です。

注意: 学習率の規則（`lr_schedule`・`warmup_steps`）と、減衰を含む規則の全体の反復数（`schedule_steps`）は、チェックポイントの構造の要約（signature）に入れています（U301・U302）。途中で規則や反復数を変えて再開すると、構造の検査で拒否されます。
試験は `test_lr_schedule.py` の 4 件（`warmup_cosine`）と、`test_lr_schedule_rules.py` の 8 件（`linear`・`step` と入力の検査）です。

- 学習MODの op（U213）: `model_fetch` で、Go の入口から取得を呼べます。本体は `core/cmd/mods/train/model_fetch.py` にあり、`tools/model_fetch.py` は CLI の薄い入口です。試験は `test_model_fetch.py`（7 件）と、Go の空要求の拒否（`TestUntestedOpsRejectEmptyRequestOverGo`）です。

- トークンの入力（U218）: `HF_TOKEN` があればそれを使い、無く端末で実行している時は一度だけ尋ねます（入力は表示せず、保存もしません）。Go の入口から呼ぶ時は端末が無いため、トークンを受け取らず、公開のファイルだけを取得します（U942 で Go の入口は環境変数の `HF_TOKEN` を読まなくなりました）。試験は `test_model_fetch.py` の `TokenTest`（2 件）と、`test_token_once.py`（5 件・U942）です。

## フォルダの学習データ（U229）

- 学習と評価の `dataset` は、一つのテキストファイルか、フォルダのどちらでも指定できます。フォルダは中の `.txt` を再帰的に集め、相対パスの昇順に並べて、改行を挟んで一つの列にします。`.txt` 以外のファイルは無視します。
- `.txt` の無いフォルダ、空のファイルは入力の誤りとして拒否します。
- 試験: `test_dataset_folder.py` の 3 件（連結の順序、フォルダでの学習と評価、`.txt` の無いフォルダの拒否）。
- 限界: 文字コードは UTF-8 だけです。画像や PDF などの読込みは、この経路には含みません。
- 記録（U230）: フォルダを学習データにした時、`train_log.json` の `dataset_files` に、使った `.txt` の相対パスと大きさの一覧を残します。どの文書から学習したかを後から確かめられます。ファイルを指定した時は空の一覧です。
- 他のレシピへの広げ（U231）: 線形分類・Text CNN・CRF・SSM の読込みも、`datasets.open_dataset` を通します。ファイルでもフォルダでも、同じ形で読めます。試験は `test_dataset_folder_recipes.py`。
- 取得の再試行と大きさの上限（U242）: 一つのファイルは既定 20 GiB までです。超えたら途中のファイルを消して拒否します。503 などの一時的な失敗は既定 2 回まで、待ちを 1 秒ずつ増やして再試行します。404 などの恒久的な失敗は再試行しません。試験は `ModelFetchRetryTest`（3 件）です。

## 学習の速さの実測と bf16（U267・U268）

CPU 4 コア・メモリ 15 GB・GPU なしで、約 2561 万パラメータ（d_model 512、8 層、文脈 256、バッチ 16）を測りました。

| 精度 | 一ステップの時間 |
| --- | --- |
| fp32（既定） | 約 2.98 秒 |
| bf16 の自動混合精度 | 約 0.96 秒 |

学習の設定 `precision`（`fp32` が既定、`bf16` を選ぶと自動混合精度）を入れました。損失は fp32 で計算します。試験は `test_precision.py`（2 件）です。

数か月の学習を前提にせず、速さは計測して改善することにしています。残りの改善は、作業表の候補として扱います。

## 推論の KV キャッシュ（U270）

生成は、文脈に収まる間は過去の鍵と値をキャッシュして、一つの語彙ずつ計算します（`TransformerLM.step`）。文脈を超えたら従来の再計算に切り替えます。キャッシュの計算は全体の再計算と同じ値になることを試験で確かめています（`test_kv_cache.py`、3 件）。

U511 で llama（GQA を含む）と hybrid にも広げました。`LlamaLM.step` は新しい位置の RoPE だけを当て、鍵と値を KV の頭数のまま積みます。`HybridLM.step` は、線形状態の層には前の状態（`StateBlock.step` が一回の再帰で更新）、注意の層には鍵と値を渡します。生成（`_sample_ids`）は TransformerLM・LlamaLM・HybridLM でキャッシュを使い、文脈を超えたら再計算に切り替えます。試験は `test_kv_cache.py` に 2 件足しました（逐次計算が forward と一致、貪欲な生成がキャッシュと再計算で同じ続きになること）。評価表（`evaltable.py`）の arch の一覧にも hybrid を加えました（U510）。

実測（CPU 2 スレッド・学習の裏で動いている状態、d_model 256・4 層・200 トークン）: 再計算が約 1.33 秒、キャッシュが約 0.26 秒で、約 5 倍です。文脈を超えた後は速さの利点がありません。

## 推論の高速化の計測（U271）

`speedup.py` は、同じ成果物で三つの生成（再計算・KV キャッシュ・int8 の動的量子化＋キャッシュ）を同じ seed で行い、時間と出力の一致を返します（op: `inference_speed`）。int8 はバイアスも含む全結合だけを量子化します。学習には使いません。試験は `test_speedup.py`（3 件）です。

`torch.compile` は、この CPU（4 コア）の小さなモデルで試しました。通常の実行が一ステップ約 0.0095 秒、コンパイル後が約 0.0108 秒で、効果はありませんでした。コンパイルに約 45 秒かかるため、既定では入れていません。


## 学習の速さと軽さの設定（U272〜U277）

学習には、次の四つの設定を足しました。どれも既定は従来どおりです。

- `threads`（0〜64、既定 0）: CPU のスレッド数を指定します。0 は既定のままです。
- `grad_accum`（1〜1024、既定 1）: 勾配を積む回数です。実効のバッチは `batch_size × grad_accum` になり、メモリを増やさずに大きなバッチと同じ更新ができます。損失は積んだ回数で割ってから逆伝播します。
- `tie_weights`（既定 false）: 埋め込みと出力層で同じ重みを使います。transformer だけで使え、LoRA との併用は入力の誤りです。
- `grad_checkpoint`（既定 false）: transformer の各層の途中結果を保存せず、逆伝播の時に計算し直します。損失と勾配は通常の計算と一致することを試験で確かめています。transformer だけで使えます。

進捗イベントには `tokens_per_second`（一秒あたりの処理トークン数）を足しました。

生成（generate・stream）には `precision`（fp32 か bf16、既定 fp32）を足しました。bf16 の時は自動混合精度で計算し、選ぶ時だけ fp32 に戻します。試験では、bf16 でも要求した個数だけ生成し、最初の一語が fp32 と一致することを確かめています。

### 実測（CPU 4 コア、d_model 256・4 層・文脈 128・バッチ 8、10 ステップ）

計測は `tools/cloud/measure_train_options.py` で行います。各設定を別プロセスで走らせ、一ステップの時間と最大の常駐メモリ（RSS）を出します。この時、同時に走っていた別の学習は止めています（競合すると時間が歪むため）。

| 設定 | 一ステップ（秒） | 最大 RSS（MB） |
| --- | --- | --- |
| threads 1 | 0.415 | 807.8 |
| threads 2 | 0.304 | 814.7 |
| threads 4 | 0.221 | 814.9 |
| threads 4 ＋ grad_checkpoint | 0.316 | 771.8 |

- スレッド数は、この 4 コアでは 4 が最も速くなりました（1 の約 1.9 倍）。
- grad_checkpoint は、時間が約 1.4 倍になる代わりに、RSS が約 43 MB 減りました。このモデルは小さく、RSS の大半は Python と torch 自体の基礎の分なので、減りは小さく見えます。モデルや文脈を大きくするほど効きます（その規模の実測は未実施です）。
- 計測中は、長時間の学習（別プロセス）を一時的に止めました。その時の結果は、競合の影響を含むため採用していません。

### データの読み込みの並列化（U364）

- 実装: `trainer.py` の `read_files_parallel` が、複数ファイルのバイト列を `ThreadPoolExecutor.map` で並列に読みます。`map` は入力の順に結果を返すので、フォルダ読み込みの連結順（相対パスの昇順）は逐次の時と同じです。
- 並列にする範囲: ファイルの読み込み（I/O）だけです。UTF-8 の検査や揃え（`textinput.normalize`）は、読み込み後に入力順で逐次に行うため、拒否の挙動と、先頭側の誤りが先に報告される点は変わりません。
- 並列数: 既定は `min(8, ファイル数)` です。`read_dataset_bytes(path, kinds, workers)` の `workers` で変えられます（1 なら逐次）。既存の呼び出しは変えていません。
- `ngram.read_dataset` は一つのファイルだけを読むため、並列化の対象外です。
- 試験: `test_dataset_read_parallel.py`（並列数を変えても逐次と同じ内容・順序、入力順の保持、UTF-8 でないファイルの拒否）。

### 残っていること

- 大きなモデルでの grad_checkpoint の効果の実測。

## オープンウェイトの取り込み（U260）

- 実装: `open_weights.py`。Hugging Face の Llama 形式（`model_type` が `llama`、`model.safetensors` か `pytorch_model.bin`）を、この MOD の `llama` 構造の成果物（`config.json`・`model.pt`）に読み替えます。op は `import_open_weights` です。
- 写し方: `model.layers.N.*` の名前を `blocks.N.*` に写します。q・k の行は、HF の半分割の RoPE に合わせた並びから、この MOD の隣り合う対の並びに並べ替えます。並べ替えた後の回転は、HF の回転と数値で一致することを試験で確かめています。
- 検査: 語彙・中間次元（4 倍）・頭の割り切れ・RoPE の拡張・`head_dim` のずれを検査し、対応しない場合は理由つきで拒否します。必要な重みや形が違う時も拒否します。
- 微調整: 取り込んだ成果物は `init_model_dir` に渡して学習できます（試験で確認）。
- GQA（U460・U472）: `num_key_value_heads` が頭の数を割り切る Llama 形式を受けます。k・v の重み（`kv × 頭の次元` 行）は、U472 から複製せず、KV の頭数のまま成果物に残します。`config.json` には `n_kv_head`（頭の数と違う時だけ）と元の `source_n_kv_head` を書き、`trainer.py` の LlamaBlock（U470）が `kv_heads` として読みます。q・k の RoPE の並べ替えは頭ごとの操作なので、k は KV の頭ごとに行います。注意の出力は、HF の `repeat_kv` の GQA と、また複製版と数値で一致します（試験: `test_open_weights_gqa_shards.py`）。op の入力 `expand_kv: true` で従来の複製版（多頭・`n_kv_head` なし）も作れます。従来の成果物（複製済みで `n_kv_head` が無いもの）は、これまでどおり多頭注意として読み込めます。
- 分割と重みの共有（U461）: `model.safetensors.index.json` があれば `weight_map` の分割ファイルを集めます。分割ファイルの欠け・index にある重みの欠け・フォルダ外を指すファイル名は理由つきで拒否します。`tie_word_embeddings` が真で `lm_head.weight` が無い時は、埋め込みの複製を head にします。層の重みの形（q・k・v・o・全結合・norm）も検査します。
- 語彙の扱い（U283）: 既定の `tokenizer: "bytes"` は語彙 256 だけを取り込みます。`tokenizer: "ids"` は HF の語彙（例: 32000）を ID のまま取り込み、成果物の `config.json` に `tokenizer: "ids"` を書きます。ids の成果物は、文字列の入出力（`load_merges` を通る生成・評価）を拒否します。ID を直接渡す推論と、HF のトークナイザの変換（BPE・バイトフォールバック）は未対応です。試験は `test_open_weights_ids.py` です。
- 検査の順（U300）: 取り込みは、`tokenizer` の値と HF の設定を、重みを読む前に検査します。Go の入口からの拒否（重みの無いフォルダ・不明な tokenizer・範囲外の語彙）は `open_weights_roundtrip_test.go` で確かめます。
- Go の入口の試験（U308・U309）: 早期終了（patience・eval_every）の学習が止めた段階と最良の段階を返すこと、int8 だけの成果物を generate で読めることを、`early_int8_roundtrip_test.go` で Go の入口から確かめます。
- ID の入出力（U305）: ids の成果物は、要求の `prompt_ids`（語彙の範囲内の整数の列、文脈以内）で生成でき、続きの ID（`continuation_ids`・`ids`）を返します。文字列の `prompt` は拒否します。試験は `test_token_ids.py` です。
- 制限: HF の BPE トークナイザの変換は U307 で対応しました（下の項目を参照）。ID の列を利用者が作って渡す経路も残しています。

## 学習率の探索（U261）

- 実装: `tune.py`。op は `lr_search` です。同じデータ・同じ種・同じ反復数で、候補の学習率ごとに学習し、検証の損失と perplexity の表を返します。
- 並び: 検証の損失の小さい順です。同じ損失なら小さい学習率を先にします。最良の成果物は `out_dir/best` に残します。
- 検査: 候補は 1〜6 個で、各値は 0 より大きく 1 未満、重複は拒否します。反復数は 1〜500 です。
- 早期終了（U281）: `rungs` を 2 以上にすると、段階（rung）ごとに候補の半分を打ち切る逐次半減法で探索します。段階の反復数は最終の半分ずつ小さくします（例: steps 40・rungs 2 なら 20 → 40）。各段階は新しく学習し直すため、途中の再開には依存しません。
- 表: 最終段階まで残った候補を先に、損失の小さい順で並べます。打ち切られた候補は `stopped_early` が真で、学習した反復数（`steps_trained`）を示します。最良は最終段階の生存候補から選びます。
- 制限: 打ち切りは段階の検証の損失だけで決めるため、反復数が少ない段階では遅く伸びる学習率を誤って打ち切ることがあります。段階の数は 1〜4 です（既定 1 は全候補を全反復学習する従来の動作）。

## 入出力の補正層と調整スクリプト（U263）

- 補正層: `core/cmd/mods/train/postprocess.py`。op は `postprocess` です。`mode` が `input` なら入力を NFC・LF に揃え、前後の空白を取ります。`output` なら生成した文字列を、停止文字列（最初の出現で切る）・行末の空白・連続する空行・最大字数で補正し、停止文字列で切ったかを `cut` で返します。
- 規則: 未知の鍵、型や範囲の誤りは拒否します。停止文字列は 16 個まで、最大字数は 100000 までです。
- 調整スクリプト: `tools/cloud/tune_run.py` は、設定ファイル（JSON）の `dataset`・`out_dir`・`lrs` などを読み、学習率の探索（lr_search）を実行して、表と最良の学習率を表示します。必須の鍵が無い設定は拒否します。
- 制限: 補正層は、生成の途中では効きません。生成が終わった文字列にだけ働きます。

## 学習の途中の早期終了（U293）

- 設定: `patience`（既定 0＝早期終了しない）と `eval_every`（既定 50、検証を測る反復の間隔）です。`patience` は 0 以上、`eval_every` は 1 以上の整数に限ります。
- 動き: 検証の損失を `eval_every` 反復ごとに測り、改善しない回数が `patience` に達したら止めます。止めた後は、最良だった段階の重みを成果物にします。
- 記録: 結果の `stopped_early`（早く止まったか）・`best_step`（最良の段階）・`stopped_step`（止めた段階）を返します。
- 再開（U298）: チェックポイントに早期終了の状態（最良の損失・最良の段階・改善しなかった回数・最良の重み）も保存します。再開すると、この状態を引き継ぎ、一度に走らせた場合と同じ段階で止まります。保存は、その反復の検証を済ませた後に行うため、保存時の状態に同じ反復の評価が含まれます。試験は `test_resume_early_stop.py` です。
- 学習率の規則と再開（U301・U302）: `warmup_cosine` などの減衰のある規則は、全体の反復数で減衰の形が決まるため、チェックポイントの構造の要約に反復数を含めます。同じ反復数で再開すれば一度に走らせた結果と一致し、反復数を変えた再開は拒否します。`constant` は、二回に分けた再開でも一致します。試験は `test_resume_schedule.py` です。
- 途中保存からの再開（U725）: `test_resume_schedule_midrun.py` で、`warmup_cosine` と `constant` の両方について、4 反復ごとに保存した step 4 の `checkpoint.pt` が残り、そこから再開した結果が通しの結果と一致することを確かめます。
- 制限: 検証の損失だけで判断します。止めた時点の学習率は、この単位では試験していません。

## 生成の出力に補正層を通す（U291）

- 要求の `postprocess` に補正の規則（`postprocess` と同じ辞書）を付けると、生成の続きを補正してから返します。`text`（前の文脈 + 補正後の続き）と `continuation` は、補正後の文字列になります。
- 規則が不正な時は拒否します。

## 語彙の整合の確認（U296）

- BPE の成果物は、config.json の語彙の大きさと統合の数、tokenizer.json の統合の数が合わない時、読み込みで拒否します。試験 `test_vocab_integrity.py` で、改ざんした成果物が拒否されることを確かめています。

- HF の BPE トークナイザ（U307）: `hf_tokenizer.py` は HF の tokenizer.json（BPE の vocab と merges、`<0xXX>` のバイトフォールバック）を読み、文字列を ID の列にします。文字を全体で一列にしてから統合するため、語をまたいだ統合も優先度どおりに行われます。復号はバイトの列を UTF-8 として戻します。試験は `test_hf_tokenizer.py` の 3 件です。統合はヒープと連結リストで行い、語の長さに対して概ね線形の計算量です（素朴な統合と同じ結果になることを試験で確かめています）。ID の生成への接続は、後続の U312・U313 で実装済みです（下記）。
- tokenize / detokenize の op（U311）: 成果物のフォルダの `tokenizer.json` を使い、文字列を ID の列にしたり、ID の列を文字列に戻したりします（`tokenize`・`detokenize`）。Go の入口から往復を確かめる試験（`TestTokenizeOverGo`）と、Python の試験 `test_tokenize_ops.py` があります。ID の生成（`prompt_ids`）の前段として使えます。文字列から直接生成する経路は U312 で接続済みです（下記）。
- 文字列の prompt での生成（U312）: `tokenizer` が `ids` の成果物でも、`prompt`（文字列）を渡せば、フォルダの `tokenizer.json` で ID にして生成し、続きを文字列で返します（`generate` のみ）。`stream`（段階応答）は U552 で `POST /package` の `stream: true` に対応しました（`serve_package.py` の `_ids_stream`。HF の tokenizer で復号し、前回の結果の続きになった時だけ増えた分を返す）。試験は `test_serve_package_ids_stream.py` の `test_ids_stream_matches_plain_response`（拒否されていたことを先に確かめて直した）です。文脈より長い prompt は拒否します。
- stream での文字列の prompt（U313）: HF 語彙の成果物では、`stream` でも文字列の prompt を渡せます。増えた文字列は、UTF-8 の途中で切れていない分だけ送ります。本文は `generate` の続き（`continuation`）と一致します（試験 `test_stream_text_prompt.py`）。
- データ読み込みの先読み（U323）: 実測の結果、対応しない（効果が無い）。バッチの作成は 1 回あたり約 0.04 ミリ秒で、一ステップの約 2,800 ミリ秒（25.6M のモデル、CPU）に比べて無視できるため、別スレッドで先読みしても速くならない。作業表からは完了（対応しない）へ移す。
- 学習データの種類の絞り込み（U314）: フォルダの学習データは、既定では `.txt`・Markdown・主なコードを読みます。`dataset_kinds`（`text`・`markdown`・`code` の配列）を渡すと、その種類のファイルだけを読みます。知らない種類や配列でない指定は拒否します（試験 `test_dataset_kinds.py`）。
- 評価の固定表（U315）: `bench_table` は、学習に入れていない固定の文章で、バイトの語彙の成果物の損失と困惑度を測ります。文章の sha256 を一緒に返すため、同じ成果物と同じ文章なら同じ値になることを確かめられます（試験 `test_bench_table.py`）。生成の一致率のベンチマークは `benchmark_suite`（U316）で実装済みです（下記の評価の結果の項を参照）。
- 評価の比較表（benchcompare）: `compare_benchmarks` は、同じ固定の文章で複数のバイトの成果物（`model_dirs`、1 から 8 件・重複なし）の困惑度を `bench_table` で測り、困惑度の低い順の `rows` と最良の成果物 `best` を返す。同点は入力の順を保つ。成果物の評価に失敗した時は、そのフォルダ名を付けて入力の誤りとして伝える。試験は `test_benchcompare.py` の 5 件。
- 評価の結果（benchmark_suite）は、モデルのフォルダの `bench_history.jsonl` に1行ずつ追記し、合否・困惑度・再現率・データの指紋を読み戻せるようにします（benchhistory）。
- トークナイザの往復検査（tokenizer_roundtrip）は、データの非空の行を符号化して復号し、元に戻らない行を数えて報告します。語彙に無い文字の行は不一致として扱い、学習前に tokenizer の抜けを見つけられるようにします。
- 比較表（compare_benchmarks）の結果は、`benchcsv.write_csv` で CSV ファイルに書き出せます。見出しは `rank,model_dir,perplexity,loss,count,dataset_sha256` で、困惑度と損失は丸めずに書きます。既存のファイルは上書きせず、拡張子が .csv でない場合や親フォルダが無い場合は入力の誤りとして拒否します。
- trainer の op に tokenizer_roundtrip（tokenizer.json の往復検査）と benchcsv_export（比較表の CSV 書き出し、既存ファイルは上書きしない）を追加しました。Go の入口は埋め込みの trainer.py を一時ファイルから起動し、本体が 1 引数の上限（128KiB）を超えても動くようにしています。
- 評価の履歴の操作（benchhistory_ops）は、benchmark_history_append と benchmark_history_read の入口と、評価のまとめ実行の履歴つき版（suite_with_history）を提供します。読み戻しの件数は 1 から benchhistory の LIMIT_MAX（100）です。
- 評価のまとめ実行（benchsuite・U324）: `benchmark_suite` は、固定の文章の困惑度と、固定の文頭の再現率（期待があれば一致率）を一つの報告にまとめ、閾値（`thresholds`）との比較で合否（`pass`）と項目ごとの結果を返す。閾値は未知の項目・型の誤り・範囲外を拒否する。期待の一致率の閾値は、期待の続きが無いと拒否する。試験は `test_benchsuite.py` の 3 件。
- 生成の再現率と一致率（U316）: `generation_agreement` は、固定の文頭の一覧ごとに温度 0 で二回生成し、同じ続きになった割合（再現率）を返します。期待の続き（`expected`）を渡すと、それとの一致率も返します。試験は `test_bench_table.py` の `GenerationAgreementTest` です。
- llama.cpp との照合（U320）: ビルドした `llama-tokenize` と `llama-perplexity` で `tools/cloud/check_llama_cpp.py` を実行した。トークン数は一致（この MOD 10945 個 / llama.cpp 10945 個）、損失は一致（51.1990 / 51.1989）。検査の結果は exit 0。今回は小さな llama 構造の成果物で確かめた。

## 成果物の保存を一時ファイルから置き換える（U373）

成果物（model.pt・config.json・ngram_label.json・quant.json・package.json など）を直接書くと、途中で落ちた時に壊れたファイルが残ります。そこで `core/cmd/mods/train/atomic_io.py` に共通関数を置き、同じフォルダの一時ファイルへ書いてから `os.replace` で本来の名前へ置き換えます。失敗時は一時ファイルを消して例外をそのまま返し、既存の成果物には触れません。

- `atomic_write` は bytes または書き込み関数を受け取り、`atomic_write_json` と `atomic_torch_save` はその薄い包みです。
- ngram_label・image_label・package・quantize・prune の保存箇所を置き換えました。出力の形式・ファイル名・内容（indent・sort_keys・ensure_ascii を含む）は変えていません。
- 試験は `core/cmd/mods/train/test_atomic_io.py` の `test_bytes_written_without_temp`、`test_failure_keeps_existing`、`test_failure_without_existing`、`test_json_same_as_json_dump`、`test_torch_save_roundtrip` です。

### 組の保存（U430）

`atomic_io.atomic_write_group` と `atomic_save_model_pair` で、`model.pt` と `config.json`（学習の最終保存では `tokenizer.json` も）を一組として置き換えます。成果物の形式・ファイル名・読み込み側は変えていません。

- 全ファイルを先に一時ファイルへ書き切ります。書き込み中の失敗では既存の組に触れません。
- 置き換えの前に既存のファイルをハードリンク（できなければコピー）で退避し、順に `os.replace` します。順序は `tokenizer.json`、`model.pt`、`config.json` で、読み込み側が最初に見る `config.json` を最後に置きます。
- 置き換えの途中で例外が出たら、置き換え済みを退避から戻し、元に無かったファイルは消します。読める組（旧または新）だけが残ります。
- 適用先は `trainer.py` の最終保存と `image_label.py` です。他の保存（ngram_label・package・quantize・prune など）は単一ファイルの `atomic_write` のままです。
- 試験は `test_atomic_pair.py` です（正常・置き換えの直前の停止・model.pt の後の停止・書き込み中の停止・初回保存の停止）。

世代つきの保存と読込み（U517）: `atomic_save_model_pair(..., generation=True)` は `model-<世代>.pt` を先に書き、`config.json` に `generation` を入れて組を置き換え、古い世代の重みを消します。読込み側は `atomic_io.resolve_model_pair` で `config.json` が指す世代の重みだけを読むため、rename の途中で kill されても新旧は混ざりません。世代の無い既存の成果物は従来どおり `model.pt` を読みます。既定の保存（`generation` 偽）は変えておらず、読込みの適用先は `image_label.py` と `img2txt.py` です。`trainer.py` の学習の最終保存にも適用しました（U547）。`model-<世代>.pt` と従来の `model.pt` を同じ内容で書くため、`model.pt` を直接読む既存の読込みも変わりません。試験は `test_atomic_generation.py` と `test_generation_save.py`。

## チェックポイントの保持上限（U441）

定期保存（`checkpoint_every`）が積み上がって保存先を埋めないよう、世代ファイルの数・合計容量・空きに上限を設けます。実装は `core/cmd/mods/train/checkpoint_retention.py`、呼び出しは `trainer.py` の `save_periodic_checkpoint` です。

### 保存の形

- 定期保存は `checkpoint-step<8桁の反復数>.pt`（世代ファイル）として書き、同じ実体を `checkpoint.pt`（最新、再開に使う）へハードリンクで置き換えます。リンクできない場所ではコピーです。容量は同じ実体を一度だけ数えます。
- 一時停止（`pause_file`）の保存は従来どおり `checkpoint.pt` だけに書き、世代ファイルは作りません。`save_checkpoint` と再開の動きは変えていません。
- 新しく学習する時（`resume` が偽）は、前の学習の `checkpoint.pt` と世代ファイルを消します。

### 設定（`settings()` で検査）

| 名前 | 既定 | 意味 |
| --- | --- | --- |
| `checkpoint_keep_last` | 3 | 残す最新の世代の個数。1 以上の整数。0 は無制限ではなく拒否します。 |
| `checkpoint_max_bytes` | 0 | 保存先の checkpoint の合計容量の上限。0 は上限なし。0 以上の整数。 |
| `checkpoint_keep_best` | 真 | 損失が最良の世代を消しません。真偽のみ。 |
| `checkpoint_min_free_bytes` | 0 | 保存の直前に必要な保存先の空き。0 は検査なし。0 以上の整数。 |

### 消す順序

1. 個数が `checkpoint_keep_last` を超える、または合計が `checkpoint_max_bytes` を超える間、反復数の古い順に消します。
2. 最新の世代と、`checkpoint_keep_best` が真の時の最良（検証の損失が最小の世代、同値なら新しい方。検証の損失が無い時は学習の記録 `curve` の最後の損失。U548）は消しません。損失が分からない世代（再開前のもの）は最良の候補にしません。
3. 消せるものが尽きても超える時は、警告を結果の `checkpoint_warnings` と進捗の `checkpoint_warning` に残し、学習と保存は続けます。同じ警告は繰り返しません。最良を守るため個数が上限を一つ超えることがあります。
4. 消す対象は名前が `^checkpoint-step\d{8}\.pt$` に完全一致する通常ファイルだけです。見知らぬファイル・似た名前・フォルダ・`checkpoint.pt`・`model.pt` は消しません。

### 空き下限

保存の直前に `shutil.disk_usage` で空きを取り、下限未満なら守るもの以外の古い世代を消して（消した大きさを空きに足して見積もる）から書きます。それでも足りなければ警告を残して保存を続けます。空きを取れない時は検査を省き、その旨の警告を残します。

### 試験

`core/cmd/mods/train/test_checkpoint_retention.py`: 個数上限・容量上限・最良の保持・最新の保持・見知らぬファイルを消さない・消せない時の警告・ハードリンクの容量・空き下限（`disk_usage` をモック）・設定の拒否・小さな学習での保持と継続。

### 未確定

- 解決済み（U548）: 最良は検証の損失で決めます。`patience` が 0 でも、定期保存のたびに検証の損失を測って記録します（`patience` で同じ反復を測った時は再利用します）。検証の損失が有限でない時だけ、従来の学習の損失で代えます。試験は `test_best_by_validation.py`。
- 一時停止の保存は世代に数えません。

### 実装状況（U571）

分厚い検証を `core/cmd/mods/train/thick_validation.py` に足しました。損失だけに頼らず、(1) 学習と検証の損失の差（`generalization_gap`。上限 `max_gap` を超えたら不合格）、(2) 固定プロンプトの生成サンプル（種を `seed + 位置` で固定し、同じ入力なら同じ出力）、(3) 用途の規則チェック（長さ・必須語・禁止語・同じ文字の繰り返し）を一つの報告（`thick_validate`）にまとめます。生成は呼び出し側が渡す関数で行います。`save_periodic_checkpoint` に任意の `thick` 引数を足し、渡した時だけ保存後に報告を `thick_validation` として出し、不合格の理由を警告に残します（既定は None で従来と同じ。学習は止めません）。試験は `test_thick_validation.py`。最良の判定への組み込みは未実装です。

### 実装状況（U583・U582・U585 のうち U582）

学習の要求に `thick_validation`（`prompts`・`max_new_tokens`・`seed`・`max_gap`・`rules`）を明示した時だけ、`trainer.make_thick_hook` が分厚い検証の関数を作り、定期保存の `save_periodic_checkpoint` に `thick` として渡します。検証の損失は保存時の値、学習の損失は曲線の最後の値を使い、生成は固定の種（温度 0.8）で行います。省略した時は `thick` を渡さず、従来と同じです。設定の誤りは学習の前に INVALID_INPUT で拒否します。曲線に損失がまだ無い時（`log_every` より前）は報告を見送ります。最良の判定・早期停止への組み込みは、この設計書の範囲では報告と警告までとし、未実装のままです。試験は `test_thick_validation.py` の `test_train_passes_thick`。

## 生成のサンプリング設定（U458）

`generate`・`runtime_generate_stream`（`generate_text_iter`）と `ngram_generate` に、次の任意の入力を足しました。どれも既定は「使わない」で、省略した時の出力は従来と同じです（従来の選び方を写した基準との一致を試験で確かめます）。

| 名前 | 既定 | 範囲 | 意味 |
| --- | --- | --- | --- |
| `top_k` | 0 | 0 以上の整数 | 確率の高い上位 k 個だけから選びます。0 は使いません。 |
| `top_p` | 1.0 | 0 より大きく 1 以下 | 確率の降順で累積が `top_p` に届くまでの値だけから選びます（最上位は必ず残します）。1 は使いません。 |
| `repetition_penalty` | 1.0 | 0 より大きく 10 以下 | 履歴（プロンプトを含む）にある値を出にくくします。1 は使いません。 |

- 範囲外・型違い・非有限は `INVALID_INPUT`（n-gram は `ValueError`）です。
- 適用の順序は、罰則、`top_k`、`top_p`、温度つきの確率の順です。罰則は logit が正なら割り、負なら掛けます。n-gram は確率を罰則で割ります。
- 温度 0 は絞った後の最大値です。`top_k=1` は罰則が 1 の時に温度 0 と一致します。n-gram は `top_k=1`（または極小の `top_p`）が貪欲法になり、seed に依らず同じ列です。
- 同じ seed なら同じ列が出ます。
- 実装: `trainer.py` の `sampling_options`・`_filter_logits`・`_sample_ids`、`ngram.py` の `check_sampling`・`_shape_weights`・`generate_iter`。
- 試験: `core/cmd/mods/train/test_sampling_options.py`。

## 学習規則の設定（U459）

学習の入力に次の任意の設定を足しました（`settings()` で検査します）。既定は従来の固定値と同じで、既定の学習と従来値を明示した学習の重みが一致することを試験で確かめます。

| 名前 | 既定 | 範囲 | 意味 |
| --- | --- | --- | --- |
| `weight_decay` | 省略（`adamw` は 0.01、`sgd` は 0） | 0 以上 1 以下 | オプティマイザの重み減衰。省略は手法ごとの従来値です。指定すると両方の手法に効きます。 |
| `grad_clip` | 1.0 | 0 以上の有限な数 | 勾配のノルムの上限。0 は切り詰めません。 |
| `label_smoothing` | 0.0 | 0 以上 1 未満 | 学習の損失の正解ラベルの平滑化。検証・評価の損失には使いません（比較できる値を保つため）。 |

- 範囲外・型違い・`None`・非有限は `INVALID_INPUT` です。
- 実装: `trainer.py` の `DEFAULTS`・`settings`・`make_optimizer`・`train`。
- 試験: `core/cmd/mods/train/test_train_rule_options.py`。

## GQA の構造（U470）

`LlamaBlock(d, heads, kv_heads=None)` は、K・V の頭数（`kv_heads`）を Q の頭数（`heads`）と分けて持てます。K・V の線形層の出力は `kv_heads × 頭の次元` で、注意を計算する前に各 KV 頭を `heads ÷ kv_heads` 回ずつ並べて Q の頭数に合わせます（HF の `repeat_kv` と同じ並びなので、取り込みで複製した多頭の重みと数値が一致します）。

- 設定: 学習の入力に `n_kv_head`（`arch` が `llama` の時だけ）を足せます。1 以上で `n_head` を割り切る整数でなければ、入力の誤りです（Q の頭数が K・V の整数倍である必要があります）。
- 既定: 省略すると `n_kv_head = n_head`（従来の多頭注意）です。省略時は設定にも `config.json` にも `n_kv_head` を書かないので、従来の成果物の読込みと学習結果は変わりません。指定した時だけ `config.json` に残り、再開の署名と微調整の構造照合にも入ります。
- GGUF: `export_gguf` は `llama.attention.head_count_kv` に `n_kv_head`（無ければ `n_head`）を書き、K・V のテンソルの形も `kv_heads × 頭の次元` になります。
- 試験: `test_gqa_structure.py`（`n_kv_head < n_head` の順伝播、既定値で従来と同じ形・出力、複製した多頭との一致、整数倍でない設定の拒否、`head_count_kv` の書き出し）。
- HF 取り込み（U472）: `open_weights.py` は GQA を複製せず `n_kv_head` を成果物に書きます（上の「GQA（U460・U472）」）。

## Hybrid 構造と容量の確認（U463・U474）

- Hybrid（`arch: "hybrid"`、U463）: 偶数番目の層を線形状態（`StateBlock`: 対角の線形再帰 `h_t = a ⊙ h_{t-1} + u_t`、`a` は sigmoid で 0 から 1、ゲートと SwiGLU の全結合）、奇数番目の層を注意（`LlamaBlock`: RoPE・GQA）にします。層が 1 つなら線形状態だけです。因果的で、位置は状態の減衰と RoPE が担います。設計は `non-transformer-recipes.md` の Hybrid の節です。
- 設定: `d_model` が `n_head` で割り切れ、頭の次元が偶数であること。`n_kv_head` は注意の層に効きます。LoRA は出力層（`lora_target: head`）だけで、`all` は拒否します。再開の署名（`arch_signature`）は `arch: hybrid` と既存の項目で、既存の arch の署名は変えません。
- 未対応: GGUF の書き出しは llama だけです。
- 試験: `test_hybrid_arch.py`（層の交互・因果性・GQA・設定の拒否・学習と生成と保存・再開が中断なしと一致・署名）。
- 容量の確認（U474）: `spill.py` の `CapacityHook(cfg, default_dir)` は、保存（チェックポイント・成果物）の直前に `before_save(kind, need_bytes)` で書く先を決めます。退避先の専用サブフォルダに収まれば退避先、上限か空きを超える時・退避先が無い時・書けない時・設定が誤りの時は、止めずに既存の保存先を返し、その旨を警告に入れます（同じ警告は繰り返さない）。試験は `test_capacity_hook.py` です。`train()` の保存処理への組み込みは、まだ行っていません。

### 分厚い検証の最良判定への接続（U718・実装済み）

学習の要求に `thick_best: true` を明示し、かつ `thick_validation` がある時だけ、`save_periodic_checkpoint` が不合格の報告を受けた反復の損失を無限大にし、最良の候補から外します（次回以降の世代の保持判定に効きます）。既定（無効）・報告が無い時は従来どおりです。早期停止の判定への接続は未実装です。試験は `test_thick_best.py`。
