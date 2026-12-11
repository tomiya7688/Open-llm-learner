# 非Transformer Model Recipe

> 追記（U463）: 言語モデルの Hybrid（線形状態と注意の交互）を arch `hybrid` として実装済み。8 節を参照。

> 状態: ドラフト
> 最終確認日: 2026-12-04

Status: **draft**

## 1. 目的

Open LLM LearnerがTransformerを選ぶためだけのUIにならないよう、非Transformer RecipeをFirst-classに追加できる設計を明示します。

## 2. RNN / LSTM / GRU Recipe

Task候補: classification、sequence labeling、short generation、streaming text processing。

Config例: vocabulary/tokenizer、embedding size、recurrent type、hidden size、layers、bidirectional、task head。

## 3. Text CNN Recipe

Task: classification、intent detection、character/short-sequence tasks。

Config: kernel sizes、channels、pooling、embedding、head。

- 往復の試験（U493）: `test_text_cnn_crf_roundtrip.py` で、保存→読込→判定が一致すること（cnn.json の config と重みの形）と、読込み時に構造（畳み込みの本数）・語彙の大きさ・ラベル数が違えば拒否されることを確かめます。既知の問題として、現状の読込みは ValueError ではなく RuntimeError を出すため、この拒否の試験は失敗します。

## 4. CRF / Structured Sequence Recipe

Task: extraction、sequence labeling。

Standalone statistical CRFとNeural Encoder + CRFを別Recipeにできます。

- 往復の試験（U493）: `test_text_cnn_crf_roundtrip.py` で、保存→読込→判定が一致すること（crf.json の config・重みと遷移の形、評価・判断の詳細・予測 op）と、読込み時にラベル数と遷移の表の形が違えば拒否されることを確かめます。既知の問題として、現状の読込みはラベル数と遷移の形を検査せず、拒否せずに読むため、この拒否の試験は失敗します。

## 5. N-gram Recipe

Task: tiny autocomplete、domain prediction、baseline generation。

Weight Artifactはneural tensorである必要はありません。

実装状況: `core/cmd/mods/train/ngram.py` に、学習（数え上げ）・評価（加算スムージングの平均負の対数尤度）・生成（seed で再現）を実装しました。語彙はバイト（256）です。Go の MOD には `ngram_train`・`ngram_generate`・`ngram_evaluate`・`ngram_report`（次のバイトの正解率と、バイトごとの指標・混同表を返す。判断の指標と同じ形）の op を配線し、成果物は `ngram.json`（format `open-llm-learner.ngram`、版 1、文脈は 16 進のキー）として保存します。order は 2〜8、k は正の数です。試験は `test_ngram.py`（6 件）、`test_ngram_ops.py`（4 件）、Go の `TestNgramTrainThenEvaluate` と `TestNgramReportOverGo` です。

## 6. Linear Text Classifier Recipe

実装状況: `core/cmd/mods/train/linear_text.py` に、学習・推論・評価に加え、ラベルごとの指標と混同表を返す `linear_report`（判断の指標と同じ形）を置きました。試験は `test_linear_text.py` の往復試験で確かめます。以下は初版の内容です。文字 n-gram（1〜5、md5 で次元へ写す）とソフトマックス回帰（確率的勾配降下・seed 固定）を実装しました。op は `linear_train`・`linear_predict`・`linear_evaluate`、成果物は `linear.json`（format `open-llm-learner.linear-text`、版 1）です。次元は 16〜65536、学習の回数は 1〜1000 です。試験は `test_linear_text.py`（6 件）と Go の `TestLinearTrainThenPredict` です。ロジスティック回帰は二値の特別な場合として、この実装に含めます。

Task: text_classification。

Input: word/character n-gram、TF-IDF、optional external embedding。

Model: logistic regression、linear SVM等。

実装状況（Text CNN）: 4 節の「Text CNN」の系統は `core/cmd/mods/train/text_cnn.py` に実装しました。文字の埋め込み・幅の違う 1 次元畳み込み・最大値プーリング・線形層です。op は `text_cnn_train`・`text_cnn_predict`・`text_cnn_evaluate`、成果物は `cnn.json`（format `open-llm-learner.text-cnn`、版 1）と `cnn.pt` です。語彙の内容の確認（U494）として、`cnn.json` に語彙の一覧（番号の昇順の文字と番号）の SHA-256 を `vocab_sha256` で保存し、読込みで照合します。語彙の大きさが同じでも番号の入れ替えや文字の差し替えがあれば ValueError で拒否します。ハッシュの無い古い成果物は従来どおり読めます。試験は `test_text_cnn.py`（4 件）です。CRF（系列ラベル）は `core/cmd/mods/train/crf.py` に、文字単位の特徴（文字・前後の文字）と線形連鎖の遷移を持つ実装として追加しました。学習は前向き・後ろ向きの周辺確率による対数尤度の勾配、復号は Viterbi です。op は `crf_train`・`crf_predict`・`crf_evaluate`、成果物は `crf.json`（format `open-llm-learner.crf`、版 1）です。試験は `test_crf.py`（4 件）です。状態空間モデル（SSM）は `core/cmd/mods/train/ssm.py` に、対角の線形再帰（`h_t = a ⊙ h_{t-1} + B x_t`、a は sigmoid で 0〜1）と次の文字の予測として追加しました。op は `ssm_train`・`ssm_generate`・`ssm_evaluate`・`ssm_report`、成果物は `ssm.json`（format `open-llm-learner.ssm`、版 1）と `ssm.pt` です。`ssm_evaluate` は文字あたりの平均負の対数尤度と困惑度を返し、`ssm_report` は次の文字の正解率と文字ごとの適合率・再現率・F1・混同表を返します（判断の指標と同じ形）。語彙に無い文字や成果物の無い入力は ValueError にします。試験は `test_ssm.py`（6 件）と Go の `TestSsmTrainThenEvaluateOverGo` です。Hybrid（CNN エンコーダ → GRU → 分類）は `core/cmd/mods/train/hybrid.py` に実装しました。op は `hybrid_train`・`hybrid_predict`・`hybrid_evaluate`、成果物は `hybrid.json`（format `open-llm-learner.hybrid`、版 1）と `hybrid.pt` です。試験は `test_hybrid.py`（2 件）です。これで 4 節の Recipe（Text CNN・CRF・SSM・Hybrid）が揃いました。

- 往復の試験（U492）: `test_linear_text_roundtrip.py` で、学習→保存→読込→判定が一致すること（linear.json の config と重みの形・値、読込んだ分類器の判定と予測 op）と、重みの次元が config と合わない時の拒否を確かめます。

## 7. State Space Language Model Recipe

Task: text_generation、sequence modeling。

Architecture familyはstate_space / recurrent_state等として表現し、特定実装名をCoreへ固定しません。

## 8. Hybrid Recipe

例:
```text
CNN encoder
 -> recurrent layer
 -> classification head
```

または:
```text
state-space blocks
 -> attention blocks
 -> decoder head
```

### 言語モデルの Hybrid（arch `hybrid`、U463）

`official.train` の言語モデルに、線形状態の層と注意の層を交互に重ねた `hybrid` を追加しました。偶数番目（0 始まり）が `StateBlock`（対角の線形再帰と SwiGLU）、奇数番目が `LlamaBlock`（RoPE・GQA の注意）で、最後に出力層（decoder head）を置きます。学習・生成・保存・再開は既存の言語モデルと同じ経路で、成果物の `config.json` に `arch: hybrid` を残します。試験は `test_hybrid_arch.py` です。詳しくは `first-language-model-training.md` の「Hybrid 構造と容量の確認」を参照してください。

## 9. Training API

Training MOD共通APIはTensor neural model、statistical model、index/retrieval modelを扱える必要があります。

Trainingという言葉が不自然な方式はBuild/Fitでも、Model Creation Stageとして扱います。

## 10. Artifact

非Transformer ArtifactもCanonical Artifact、Evaluation metadata、Runtime binding、Exportの共通Lifecycleを使います。

## 11. First reference targets

1. Linear/TF-IDF classifier
2. GRU/LSTM classifier
3. State-space/recurrent language model
4. Transformer classifier
5. LLM

この順でCore/Model BuilderがTransformer固有でないことを早期に検証できます。

## 判断の詳細（非Transformer の分類 Recipe）

- 実装済み: Text CNN（`text_cnn_report`）と Hybrid（`hybrid_report`）は、線形分類の `judgment_report` と同じ形（正解率・ラベル別の適合率・再現率・F1・混同行列）で、判断の詳細を返します。指標の計算は `judgment.report_from` を共有します。
- 試験: `test_text_cnn.py`（`TextCnnReportTest`）と `test_hybrid.py`（`HybridReportTest`）。
- Go の入口からの往復（U211）: `ops_roundtrip_test.go` の `TestRankerRoundTripOverGo`（学習・評価・順位付けで正解が先頭になる）と `TestTextCNNRoundTripOverGo`（学習・予測・評価の行数）。
- 系列ラベル（CRF）は `crf_report` で、文字ごとの判断の詳細を返します（試験は `test_crf.py` の `test_training_round_trip`）。
- 限界: 状態空間モデル（SSM）は、言語モデルとして困惑度で評価します（`ssm_evaluate`、評価表 `eval_table` に載ります）。分類の判断は `ssm_label` の指標（`ssm_label_report`）で見ます。

- N-gram の境界値: `test_recipe_edges.py`（残りの 2 件）で、order は 1 を拒否し 2 を通すこと、同じ seed と同じ表の生成が一致することを確かめる。

- Go の入口からの往復（U217）: `report_roundtrip_test.go` の `TestTextCNNReportOverGo`（ラベル別の指標と行数）と `TestImageLabelReportOverGo`（画像ラベルの学習とレポート）。
- Go の入口からの往復（U219）: `crf_roundtrip_test.go` の `TestCRFRoundTripOverGo`（学習・予測（B I）・評価の文字数）。
- Go の入口からの往復（U220）: `hybrid_roundtrip_test.go` の `TestHybridRoundTripOverGo`（学習・予測（food）・評価の行数）。
- Go の入口からの往復（U221）: `ssm_roundtrip_test.go` の `TestSSMRoundTripOverGo`（学習・生成（6 字）・評価の行数）。

## CRF の境界の試験（U251）

epochs は 1 と 200 を通し、0 と 201 は拒否します。lr は 0・負・真偽値を拒否し、seed は 32 bit の範囲外を拒否します。空の文字列の予測も拒否します。試験は `test_setting_boundaries_are_enforced` と `test_empty_text_is_refused` です。

## SSM の境界の試験（U252）

学習は dim が 4 と 128、epochs が 1 と 50 を通し、範囲外・lr が 0・seed の範囲外を拒否します。生成は max_new_tokens が 1 と 200 を通し、0・201・空の prompt を拒否します。試験は `test_dim_epochs_lr_and_seed_bounds` と `test_generate_bounds_are_enforced` です。


## 文章生成の要否（U350）

- 線形分類（`linear_text`）・Text CNN（`text_cnn`）・CRF（`crf`）は、入力の文字列に対してラベルを返す分類・系列ラベルの Recipe です。次の文字を生成する仕様は持たないため、文章の生成は実装しません。
- 文章を生成するのは、N-gram（`ngram`）と SSM（`ssm`）だけです。
- 判断の結果を文章にしたい時は、判断モデル（judgment）の出力を、呼び出し側の文として組み立てる方針です。この決定を U350 の結果として記録します。
