# マルチモーダル入出力（画像から文章・文章から画像）

> 目的: 画像から文章（img2txt）・文章から画像（txt2img、LLM による画像生成）・判断モデル（Decision/Judgment）の入出力を、既存の Task と Capability に加えるための範囲と段階を定める。
> 状態: ドラフト
> 最終確認日: 2026-12-09
> 関連: [Model Tasks](model-tasks.md)、[Runtime Capability Contract](runtime-capability-contracts.md)、[非Transformerの Recipe](non-transformer-recipes.md)

Status: **draft**

## 1. 要約

現在の学習MODは、文字列の入力から文字列の出力へ進む言語モデル（txt2txt）だけを扱います。本設計は、入力に画像を加える img2txt、LLM が画像生成の指示を作る txt2img、判断結果を返す判断モデルを、Task と Capability の定義として追加します。学習や画像生成の実装は段階を分けて行います。

## 2. 前提と用語

- txt2txt: 文章を入力し、文章を出力する。現在の学習MODが対象。
- img2txt: 画像を入力し、文章を出力する（説明文・質問への回答）。
- txt2img: 文章を入力し、画像を出力する。LLM は画像生成の指示（プロンプトや構図の指定）を作り、画像の生成は別の生成Runtimeが行う。
- 判断モデル（Decision/Judgment）: 文章や画像を入力し、ラベルや判断理由を出力する。`model-tasks.md` の Decision/Judgment の Task 系統に含める。

注意: 依頼に含まれる「jev系」は、判断モデル（Decision/Judgment）を指すものと解釈しています。別の意味であれば、この節を直します。

## 3. 範囲

対象範囲:

- Task に入力種別（text・image）と出力種別（text・image・label）を持たせる定義。
- Capability に、画像の入力や画像の出力を持つかどうかを加える定義。
- 画像の入力は、画像を符号化する部品（画像エンコーダ）を別の部品として持ち、文章の言語モデルへ接続する方式を第一候補とする。

対象外（この段階）:

- 画像生成モデルの学習。
- 動画・音声の入出力。
- 大規模な画像データの取り込みと前処理。

## 4. 試験の方針

- Task の入力種別と Capability の組み合わせが、矛盾する場合（画像入力を持たない Runtime に画像を渡す）は INVALID_INPUT になることを確かめる。
- 判断モデルの出力ラベルが、学習時のラベル集合に含まれることを確かめる。

## 5. 段階

1. Task と Capability に入力種別・出力種別を加え、矛盾の検査を試験する。
2. 判断モデル（ラベル分類）の学習経路を Task へ結ぶ（非Transformerの分類 Recipe を利用）。
3. img2txt の部品（画像エンコーダと接続）を設計し、小さな画像で学習と生成を試す。
4. txt2img は、LLM の指示を外部の生成Runtimeへ渡す接続として設計する。

実装状況（2026-12-09）:

- 段階 1 は実装済み。`judgment.py` の `check_task` が、Task の入力種別（text・image）と出力種別（text・label）を Runtime の Capability と照らし、矛盾を拒否する。op は `task_check`。未知の種別と未知の Runtime も拒否する。
- 段階 2 は実装済み（文章→ラベルの経路）。`judgment_predict` が、線形分類の成果物で予測し、ラベルが学習時のラベル集合（`linear.json` の labels）に含まれることを確かめる。試験は `test_judgment.py`。
- 段階 3（img2txt）は実装済み（小規模）。`img2txt.py` が、画像を 4×4 のパッチに分けて線形に埋め込み、文章の GRU の前に置く。学習は `img2txt_train`、生成は `img2txt_generate`。画像は濃淡の二次元配列（JSON）で受け取り、外部の画像ライブラリに依存しない。試験は `test_img2txt.py` の 5 件。
- 判断 Task の評価（`judgment_evaluate`、`test_judgment.py`）: ラベル付きデータで正解率を返す。Task と Runtime の矛盾を先に拒否する（作業表 U98）。
- 判断の指標の境界値: `test_recipe_edges.py`（6 件のうち判断は 4 件）で、正解率 0 と 1、空の評価の拒否、全件が同じ正解の指標、予測されなかったラベルの適合率を 0 にすることを確かめる。
- 画像入力の判断の境界値: `test_image_label_edges.py`（3 件）で、1 件の拒否、二件・二ラベルの最小の学習、学習と違う大きさの画像の予測を確かめる。
- 純正 Runtime の説明文生成: `runtime_caption`（op）は、manifest の照合を通してから `img2txt_generate` と同じ規則で説明文を返します。試験は `test_runtime_caption.py`（3 件。一致・改ざんの拒否・画素の誤り）です。
- 段階 3 の実装状況: `img2txt_evaluate` で説明文の byte あたりの平均負の対数尤度と困惑度を返します。濃淡（H×W）と色（H×W×3、RGB）の画像に対応します。色と濃淡は一つの学習に混ぜられず、成果物の `channels`（既定 1）で区別します。画像の大きさは 4 の倍数の小さな画像だけで、大きな画像・事前学習済みの画像エンコーダは対象外です。
- 段階 4（txt2img）は、要求の組み立てと検査（`txt2img_request`、試験 4 件）に加え、LLM 自身の画像生成の小規模な経路を実装済み。文章（1〜64 字）と画素（8 段階に量子化した濃淡、最大 64×64）を一つの列にして、自己回帰で次の画素を予測する Transformer を学習する。学習は `txt2img_train`、生成は `txt2img_generate`（温度 0 で決定的、seed で再現）、評価は `txt2img_evaluate`（画素の平均負の対数尤度と困惑度）。列の形式は、語彙 0〜255 が文字のバイト、256 が区切り、257〜264 が画素の 8 段階、語彙の大きさは 265。損失は画素の位置だけで計算する。成果物は `open-llm-learner.txt2img` 版 1（`config.json` と `model.pt`）。試験は `test_txt2img.py`（学習・生成・評価、再現性、不正入力、要求の検査）と Go の `txt2img_test.go` の 2 件。
- 段階 4 の画像の保存: `txt2img_save` が、生成した画素を、濃淡なら PGM（P2・灰色）、色なら PPM（P3・RGB）の画像ファイルとして保存する。外部ライブラリを使わず、一般の画像ビューアで開ける。試験は `test_txt2img.py` の 2 件を追加。
- 段階 4 の限界: 生成する画像は既定で 64 画素（8×8 など）以下です。学習の `max_pixels`（1〜256、既定 64）で上限を広げられ（U225）、上限は config.json に残ります。学習の系列（文・区切り・画素のトークン）は 2048 トークンまでで、超えると学習前に拒否します（計算量の上限）。事前学習済みの画像生成器は対象外です。外部の画像生成 Runtime への実際の接続と、LLM が指示を作る経路（純正 Runtime の生成を使う）は未了です。

## 画像分類の判断（段階 5・実装状況）

- 実装済み: 画像入力・ラベル出力の判断 Task を、`image-label` Runtime（`image_label.py`）で学習・予測・評価します。画像は 4×4 の格子に平均して特徴にするので、大きさが違う画像も同じ長さの特徴になります。濃淡と色は一つの学習に混ぜられません。
- 予測は `runtime_image_label_predict` で、読込み前に `manifest.json` を照合します。
- 画像エンコーダ（U188）: `image_label_train` に `encoder`（`linear` は既定、`vit` は ViT）と `vit_dir` を渡せます。ViT の特徴はトークンの平均で、凍結して学習と予測・評価に同じものを使います。成果物には `encoder`・`vit_dir` を書き、古い成果物は線形として読みます。試験は `test_image_label_vit.py`（4 件）。
- 限界: 格子の平均による線形分類なので、細かい形は捉えられません。ViT の特徴も平均の一つに縮めるため、トークンごとの情報は使いません。
- 試験: `test_image_label.py`（格子の長さ・学習と予測・混在と形式違いの拒否・改ざんの拒否）。

- Go の入口: `TestTaskCheckRejectsImageOnTextRuntimeOverGo` で、画像入力の Task を文章の Runtime（linear-text）に結ぶと拒否され、文章→ラベルは通ることを確かめます。

- 判断の評価の Go 入口: `judgment_entry_test.go`（`TestJudgmentEvaluateOverGo`）で、学習した成果物の `judgment_evaluate` が正解率と行数を返すことを確かめる。

## 画像生成の配信（U150・実装済み）

- 実装: `serve_image.py`。`POST /image` の要求（`prompt`・`temperature`・`seed`）を `txt2img_generate` で検査し、生成した画素を行ごとの NDJSON で返します。最初の行は `{"height", "width"}`、続けて `{"row": 番号, "pixels": [...]}`、最後に `{"done": true, "rows": 件数}`。
- 成果物は起動の時点で読み込み、誤りは起動で分かります。要求の誤りは 400 と理由の JSON、`POST /image` 以外は 404 です。配信はループバックだけです。
- 試験: `test_serve_image.py`（2 件）。行の並びが `txt2img_generate` の画素と一致すること、誤りの要求が 400 になること、ループバック以外を拒否することを確かめます。

## 説明文の配信（U151・実装済み）

- 実装: `serve_caption.py`。`POST /caption` の要求（`pixels`・`max_new_tokens`）を `img2txt_generate` で検査して説明文を作り、`{"text": 説明文}` の行と `{"done": true}` の行を NDJSON で返します。
- 説明文の逐次配信（U163）: `img2txt_generate_iter` が byte を一つずつ返し、`POST /caption` は UTF-8 として読めた分を `{"text": ...}` の行で送ります。最初の byte を取るまでは見出しを送らないため、要求の誤りは 400 のままです。`img2txt_generate` は従来どおり一度に返します。試験 `test_serve_caption.py`（行をつなげた結果が生成と一致）。
- 成果物は起動の時点で読み込みます。要求の誤りは 400、`POST /caption` 以外は 404、配信はループバックだけです。
- 試験: `test_serve_caption.py`（2 件）。説明文が `img2txt_generate` と一致すること、誤りの要求が 400 になること、ループバック以外を拒否することを確かめます。

## 画像エンコーダの特徴（vit_features・U184・実装済み）

- 決めたこと: 事前学習済みの ViT を、CPU で、ローカルのフォルダから読んで画像の特徴を返す op `vit_features` を置きます。GPU は使いません。
- 入力: `model_dir`（config.json と重みのフォルダ）と `pixels`（濃淡 H×W、または色 H×W×3、0〜255）。画素数は 512×512 以下です。濃淡は 3 チャネルに複製し、ViT の入力の一辺へ拡大・縮小します。
- 出力: `features`（トークンごとのベクトル）・`tokens`（トークン数）・`dim`（次元）。ViT の最後の隠れ状態をそのまま返します。
- 読込: ネットワークには接続しません（`local_files_only`）。同じフォルダは一度だけ読みます（キャッシュ）。
- 既存の img2txt は変えません。`ImageTextModel` の線形埋め込みは従来どおりで、成果物の互換は保たれます。ViT の特徴を学習の入口へ接続する作業は、次の単位で行います。
- 試験: `test_vit_encoder.py`（小さな ViT を一時フォルダに保存して、形・決定性・濃淡と色・拒否の 6 件）と、Go の `vit_entry_test.go`（不正な要求の拒否）。
- 限界: 実際の事前学習済みの重み（例: `google/vit-base-patch16-224-in21k`、約 345 MB）での確認は、この試験には含めません。試験は小さな ViT で形と契約を確かめます。実際の重みは、利用者がフォルダに置いて `vit_features` を呼びます。

### img2txt への接続（U185・実装済み）

- 決めたこと: `img2txt_train` に `encoder`（`linear` は既定、`vit` は ViT を使う）と `vit_dir` を足します。`vit` の時、ViT は凍結し、画像の特徴を学習の前に一度だけ求めます。学習するのは文章側（埋め込み・GRU・出力層）と、特徴を d_model に写す線形の部分だけです。
- 成果物: `config.json` に `encoder`・`vit_dir`・`vit_dim` を書きます。`model.pt` には ViT の重みを入れません。`encoder` の無い古い成果物は線形として読みます（既存の成果物は変わりません）。
- 生成と評価: 同じ入力の作り方（`image_input`）を使うので、学習と生成・評価の並びが一致します。
- 拒否: `encoder` が linear と vit 以外、`vit` で `vit_dir` が無い、成果物の `encoder` が不正（書き換えられた時）は ValueError（INVALID_INPUT）です。
- 試験: `test_img2txt_vit.py`（5 件。成果物の情報、凍結（model.pt に ViT が無い）、生成と評価、拒否、書き換えられた成果物の拒否）。既存の `test_img2txt`・`test_image_label_edges`・`test_runtime_caption`・`test_serve_caption`（19 件）も通ります。
- 限界: 事前学習済みの実重み（約 345 MB）での学習は、この試験では行いません。小さな ViT で契約を確かめます。ViT の特徴の作り方（大きさの拡大・縮小、0〜1 の正規化）は `vit_encoder` に従います。

### 実重みでの確認（U187・実施済み）

- 対象: `google/vit-base-patch16-224-in21k`（約 345 MB）を、この環境の CPU で読み、32×32 の濃淡の画像を `vit_features` に渡しました。
- 結果: トークン数 197（224÷16 の二乗に CLS の 1 を足した値）、次元 768。値の平均は -0.016956、絶対値の最大は 1.222033 で、NaN はありません。
- 再現: `OPEN_LLM_VIT_DIR=<重みのフォルダ> python3 tools/cloud/check_vit_real.py`。フォルダが無い時は「未実施」と出して終了コード 2 を返します（成功扱いにしない）。
- 重みはリポジトリに入れません。取得は利用者の環境で行います。

## img2txt の実行経路の試験（U245）

Go の入口から、成果物の無い `img2txt_generate` を呼ぶと、エラーで止まり本文を返さないことを確かめます（`TestImg2txtMissingModelIsRefusedOverGo`）。学習・生成の往復は `TestImg2txtRoundTripOverGo` が確かめています。

## 画像の判断 Task の拒否の拡充（U253）

出力が label 以外の画像 Task、別の Runtime（linear-text）に結ばれた成果物は拒否します。成果物のフォルダが無い・読めない時は、ファイルのエラーではなく入力の誤り（ValueError）にします。これは試験で見つけた修正です。試験は `test_image_task_rejects_other_outputs_and_runtimes`（`test_judgment_image.py`）です。

## txt2img の学習データのフォルダ（U244）

txt2img の学習データは、JSON の配列（`{text, pixels}` の行）に加えて、フォルダでも渡せます。フォルダには、`名前.txt`（説明文）と `名前.pgm`（画像）の組を置きます。組は名前の昇順に、JSON の行と同じ規則で読まれます。画像は ASCII の PGM（P2・maxval 255）だけを受け付け、コメント（`#` から行末まで）は UTF-8 でも読み飛ばします。

拒否する場合: 説明文に対応する画像が無い、画像が P2 でない、maxval が 255 でない、画素の数が縦 × 横と合わない、組が一つも無いフォルダ。試験は `test_txt2img_folder.py`（JSON の行と同じ内容になること、学習が通ること、不正な組の拒否）。

## img2txt の成果物の image_size（U476・実装済み）

`img2txt_train` は、学習データの画像がすべて同じ大きさの正方形（縦横が等しい）の時、その一辺（画素）を成果物の `config.json` に `image_size` として書きます。大きさが揃わない・正方形でない時は書きません。読込み（`_load`）は `image_size` を使わないため、従来の成果物（`image_size` 無し）はそのまま使えます。配信の `capabilities` は、既存の検査（整数・0 より大きく 256 以下・patch の倍数）を通った時だけ `image_size` を返し、無い・不正な時は従来どおり省きます（画面は 32×32）。試験は `test_img2txt_image_size.py`（4 件。書込み・書かない場合・capabilities への反映と従来の成果物）です。`image_label.py` は対象外で、変更していません。
