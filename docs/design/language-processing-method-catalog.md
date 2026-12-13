# 言語処理手法カタログ

> 目的: ルール、統計、Transformerなど言語処理手法の分類と選択肢を整理する。
> 状態: ドラフト
> 最終確認日: 2026-12-04

Status: **draft**

Open LLM LearnerはLLM/Transformerだけを言語処理手法として扱いません。

Taskに最も適した方法を選べるよう、複数の方式を同じModel Builderから利用できる設計にします。

## 1. Rule / Template
- keyword rules
- regular expressions
- dictionary lookup
- finite-state rules
- templates
- deterministic parser
- AST rewrite

用途: fixed-format extraction、simple routing、code/config edits、fallback responses。

## 2. Lexical Search / Retrieval
- exact match
- inverted index
- TF-IDF
- BM25-like ranking
- n-gram search

用途: Help search、document lookup、candidate generation、FAQ。

Generatorが不要なら検索結果をそのまま返せます。

## 3. Statistical / Classical ML
- logistic regression
- linear SVM
- Naive Bayes
- decision tree / boosting where appropriate

Feature例: bag-of-words、n-gram、TF-IDF、hand-crafted language features。

用途: classification、intent detection、routing、filter。

## 4. Sequence Tagging
- HMM
- CRF
- neural encoder + CRF

用途: token labeling、entity extraction、field/span extraction。

## 5. N-gram Language Model

用途: autocomplete、constrained local text prediction、baseline、tiny-domain generation。

## 6. CNN for Text

Architecture: token/character representation上の1D convolution + pooling + task head。

用途: classification、short-text intent、character-level pattern tasks。

## 7. RNN / LSTM / GRU

用途: sequence classification、sequence generation、tagging、compact streaming inference。

Transformerとは異なるMemory/Latency特性を持ちます。

## 8. Encoder-Decoder RNN

用途: short transformation、translation-like tasks、constrained generation。

## 9. Transformer Encoder

用途: classification、extraction、ranking、embedding、judgment。

生成LLM以外の重要な主力Recipeです。

## 10. Transformer Encoder-Decoder

用途: rewrite、translation、code/text transform、structured generation。

実装状況: U650 で最小実装（`core/cmd/mods/train/seq2seq.py`）を入れました。入力と出力の対（JSONL の `input`・`output`）から文字単位の小さな Encoder-Decoder を学習し、`model.pt` と `config.json`（語彙・PAD/BOS/EOS）で保存し、貪欲法で上限長つきに生成します（op: `seq2seq_train`・`seq2seq_generate`）。ビーム探索・評価指標・トークナイザ連携・Go 側の入口・GUI 連携は未実装で、U651 以降で扱います。

実装状況（U731）: `seq2seq_generate` に `beam`（1〜8 の整数、既定 1）を足しました。`beam=1` は従来の貪欲法と同じ経路で、範囲外・整数でない値は `ValueError` です。`beam>1` は上位 beam 本の候補を保ち、長さで割った対数確率が最大の候補を選びます。乱数を使わないため、同じ成果物と入力なら結果は同じです。出力は従来と同じ上限長に収まります。試験は `test_seq2seq_beam.py` です。生成の品質（貪欲法との比較）と速度は未測定です。

用途プリセットとの接続（U664）: `seq2seq_train` は任意の入力 `preset`（`translate`・`proofread`・`annotate`）を受け付けます。指定すると、プリセットのうち `d_model`・`n_head`・`n_layer`・`batch_size` を既定値として使い、利用者が明示した値を優先します。`steps` は seq2seq の `epochs` と単位が違うため使わず、`arch`・`context` も seq2seq に対応する入力が無い（最大長は定数 `MAX_LEN`）ため無視します。無視した名前は結果の `preset_ignored` で返します。未知の名前は `ValueError`（INVALID_INPUT）で拒否し、`preset` が無ければ従来どおりです。

## 11. Decoder-only Transformer

用途: open-ended generation、chat、code generation、LLM。

## 12. State Space Model

用途: language modeling、long/streaming sequence processing、stateful inference。

特定実装名はCoreへ固定しません。

## 13. Hybrid Architecture
- attention + recurrent
- attention + state space
- convolution + attention
- neural model + CRF

## 14. Embedding + Retrieval

```text
text
 -> embedding model
 -> vector search
 -> result
```

Taskによっては生成Model不要です。

実装状況（U653）：最小実装として `embed_build` と `embed_search`（`core/cmd/mods/train/embed_search.py`）があります。2〜3文字の文字n-gramをハッシュ空間（既定256次元、種つき）に写してL2正規化した決定的な埋め込みを作り、`embed.json` に保存して、質問との内積（コサイン類似度）で上位k件（既定5、上限50）の `{id, score}` を返します。空の文書集合・id重複・textが文字列でない行・kの範囲外・形式や版の違いは拒否します。U801・U802で次を追加しました。(1) npy形式の保存：`embed_build` に `npy` を指定すると `embed.json` に加えて `embed.npy`（float64の2次元配列、`np.save`）を書きます。`load_npy` は `np.load`（`allow_pickle=False`）で読み、`embed.json` の行数・次元・版と照合して、形状違い・dtype違い・非有限値・pickle・壊れた/切れたファイル・版違いを `ValueError` で拒否します。検索は `source: "npy"` で npy から読めます。既存の `embed.json` の経路は変えていません。(2) 近似最近傍探索（ANN）：`ann: true` を指定すると、乱択（種 `ann_seed`）で選んだ約√n個の代表で文書を分割し、質問に近い分割（`ann_nprobe`、既定は分割数の約1/3）の文書だけを候補にして正確な内積で採点します。依存は増やしていません。文書数が200未満なら全件走査のままで、既定（`ann` 未指定）も全件走査です。試験（`test_embed_search_ann.py`・`test_embed_search_npy.py`）では、1000件・60問で上位5件の再現率が0.98（基準0.9以上、種固定）でした。U815で重みを使う埋め込みModelを追加しました。`train_embed_model(pairs, dim, seed, epochs)` は、種つきのランダム射影（dim×256）を初期値に、ハッシュ埋め込みへ対する対照学習（InfoNCE風、同じ対は近く別の対は遠く）を勾配降下で調整して決定的に学習し、`save_embed_model`・`load_embed_model` が `embed_model.npy`（版・形状つきの `embed_model.json` と照合、不一致は `ValueError`）で保存・読み戻します。既定の `embed_text` は変えていません。

## 15. Ranker / Reranker

```text
cheap retrieval
 -> candidate set
 -> small ranker
 -> best result
```

ゲームHelp、検索、Agent tool selection等に使えます。

Agent tool selection の最小実装（U665）は `core/cmd/mods/train/tool_select.py` の `select_tool` です。道具の説明文と質問文を文字 n-gram の埋め込み（embed_search の `embed_text`）にし、コサイン類似度が最も高い道具の名前と score を返します。道具が空、または score が下限（既定 0.05）未満なら選びません（None）。agent_run は `tool_catalog` が渡され道具が選ばれた時だけ、結果に `selected_tool` を添えます（無い時は従来どおり）。U803 で、学習した選択器を追加しました。`train_ranker` が質問と説明文の埋め込みの要素ごとの積と内積を特徴に、正解の道具の softmax 対数損失を勾配降下（種固定で決定的）で学習し、`rerank_tools` が候補を {name, score} の降順に再順位付けします（空の候補・未知の道具名・版や形状の不一致は ValueError。既定の `select_tool` と agent_run は変えません）。U812 で、道具の宣言（params）に合わせて質問文から引数を作る `generate_args` を追加しました（文字列は「」や "" の中身か既定値、整数は質問文の数字、取れない必須引数は ValueError）。U811 で、`select_tool` に `auto_run=True`（既定 False）と `registry` を追加し、選んだ道具の関数を呼んで {tool, args, result} を返します（未登録の道具は ValueError で、既定の戻り値は変わりません）。未実装の範囲は、日本語の形態素を考慮した類似度です。

## 16. Judgment / Scoring

自由文を生成せずchoice、boolean、score、probabilityを返します。

## 17. Distilled Student

Strong Teacherからclassical model、small encoder、RNN、SSM、compact decoder等へTask能力を移せます。

生徒の種類の追加（U658）として、`core/cmd/mods/train/distill.py` の生徒に `gru`・`lstm`（小さな RNN）と `ssm`（`ssm.py` の対角の線形再帰）を足しました。既存の `transformer`・`llama` の挙動は変えていません。未知の種類は拒否します（`distill` は InputError、内部の `_make_student` は ValueError）。`ssm` の生徒の成果物は `config.json` の arch が `ssm` で、`trainer.make_model` が `ssm.SSM` を作るため `trainer.load_model` で読み直せます（U682。`test_distill_ssm_load.py` が、保存・読込み・forward・重みの一致を確かめます）。`SSM.forward` の状態は入力と同じ device・dtype で作ります（U681。`test_ssm_device.py` が CPU の範囲で dtype の一致を確かめ、GPU での確認は未了です）。小さな双方向の符号化器（1 層の Transformer 符号化器）の生徒 `small_encoder` を U816 で足しました（出力の形は既存の生徒と同じです）。その成果物は U901 で `trainer.load_model` から読めるようになりました。`config.json` の arch が `small_encoder` の時、`trainer.make_model` が `distill.SmallEncoder` を作ります。保存前と同じ出力になることと、既存の種類の読込みに回帰が無いこと、壊れた成果物を `InputError` で拒否することは `test_load_small_encoder.py` が確かめます。未実装の範囲は、compact decoder 専用の生徒、古典モデルの生徒です。

## 18. Composite Processing

一つの手法で全部を担当する必要はありません。

```text
Regex
 -> Classifier
 -> BM25 Retrieval
 -> Ranker
 -> Template
```

でもAI Packageとして成立します。

検索段の差し替え（U666）として、`core/cmd/mods/train/retrieval_stage.py` の `search_stage(kind, index_dir, query, k)` を実装しました。kind は `bm25`（本章）か `embed`（14番の埋め込み検索）を選べ、どちらも `{id, score}` の一覧で返します。kind が未知、query が空、k が 1〜50 の範囲外、index_dir が無い場合は拒否します。BM25 の件数上限は 20 のため、k がそれを超える分は丸めます。結果は得点の降順に並び、同点は id の昇順（文字列の順）にします（U678）。同点が切り口をまたぐ時は、bm25 は 20 件、embed は 50 件の候補の中で選びます。検索段の kind は設定から選べます（U814）。`resolve_kind(spec)` が `kind` を読み、無ければ既定の bm25、未知なら ValueError で拒否し、`search_stage_from_spec` が選んだ方式で検索します。

合成処理の実行（U654）として、`core/cmd/mods/train/composite.py` の `run_composite(spec, query)` と op `composite_run` を実装しました。spec は `stages`（`rule`・`bm25`・`ranker`・`template` の並び）で、各段の出力を次の段へ渡します。rule 段は規則が一致して `reply` があればそこで止め、後の段は実行しません。bm25 段が候補を作り、ranker 段が並べ替え、template 段が `{query}`・`{top}`・`{count}` を文字列置換します。stages が空、未知の kind、候補の無い ranker、空の query は ValueError で拒否します。bm25 段は `search_kind`（`bm25` か `embed`、既定は bm25、未知は ValueError）で検索方式を選べます（U814）。embed を選んだ時の候補は文書の id です。未実装の範囲は、分類段です。

合成処理の成果物の保存と読込み（U655）として、`save_composite(model_dir, spec)` と `load_composite(model_dir)` を実装しました。`model_dir/pipeline.json` に版（`format_version`）と spec の全文を書き、規則・索引・ranker のフォルダは保存時に `model_dir/parts/` へ同梱（コピー）し、pipeline.json のパスを model_dir からの相対パスにします（U813）。読込み時は相対パスを model_dir 基準で解き、`..` を含むパスや成果物の外を指すパスは ValueError で拒否します。同梱前の成果物の絶対パスは従来どおり読めます。保存時と読込み時に、同じ検査（空の段、未知の kind、段の順序、段の `ref` が自分自身を指す循環、参照先フォルダの有無）を行い、pipeline.json が無い、JSON が壊れている、版が違う場合も ValueError で拒否します。op `composite_run` は `spec` の代わりに `model_dir` を受け付け、どちらも無ければ拒否します。

## 19. Recommendation principle

Taskに対して小さく単純な方式から検討します。

```text
Rule / Search
 -> Classical ML
 -> Small neural model
 -> Transformer
 -> LLM
```

ただしQualityや柔軟性要求によって途中を飛ばして構いません。

## 20. Official support

設計・Schema・UIは最初から特定Familyに閉じません。

少なくともRule/Template、Retrieval、Classical classifier、Transformer task model、non-Transformer neural model、LLMの複数経路をE2Eで証明することを目標にします。

### CLI の op 登録（U717・実装済み）

`core/cmd/mods/train/main.go` の op 表に regrowth・embed_build・embed_search・composite_run・seq2seq_train・seq2seq_generate を登録しました（`trainer.OPS` に存在するものだけ）。`op_entry_reject_test.go` の空要求の拒否の一覧にこの 6 op を加え、`test_main_ops_table.py` で表と `trainer.OPS` の対応を確かめます。Go の拒否の試験は実行して通過しましたが、各 op の実データでの CLI 経由の実行は未確認です。
