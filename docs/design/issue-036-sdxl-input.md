# SDXL 生成の入力検査（Issue #36）

> 状態: 入力検査の部分のみ実装済みです。画像の生成とモデルの読み込みは未対応です。

## 要約

Issue #36 は、外部サービスなしでも最低限の画像生成を使える公式 Reference MOD を提供する Issue です。この文書では、そのうち実行前に行う「入力の検査」を定義します。対象は prompt・幅・高さ・steps・cfg の 5 項目です。検査は `core/cmd/mods/train/image_input_check.py` の `check_input` が担い、操作（assist op）としては `core/cmd/mods/train/assist_ops_issue_bn.py` の `utility_image_input_check` から呼び出します。

この検査は純粋な関数です。画像を生成せず、モデルを読み込まず、外部のランタイムや ComfyUI にも接続しません。そのため、この環境でも試験できます。実機での SDXL 生成は別の段階の作業であり、本文の「未対応」と §25 の手順に従い、未検証として扱います。

## 目的

- SDXL に渡す前に、入力の誤りを安全な範囲へ正規化し、問題を日本語で利用者に示します。
- 範囲外の値で推論を始めて失敗する前に、検査で止められるようにします。
- 検査の規則を一か所に集め、Flow Node や操作の呼び出し元が同じ規則を使えるようにします。

## 対象（Issue #36）

Issue #36 の本文は次のとおりです。

- 目的: 外部サービスなしでも最低限の画像生成能力を取り付けられる公式 Reference MOD を提供する。
- 依存: #15、#8。
- 初期入力: prompt、negative_prompt、width/height、steps、cfg、seed、model reference。
- 出力: image reference。
- 方針: 高度な ControlNet や複雑な Workflow はここへ詰め込まず、ComfyUI へ委譲する。
- 完了条件: SDXL による簡易生成が Flow Node として動く。

本文の実装範囲は次のとおりです。

| 項目 | 本文の扱い | この文書の扱い |
| --- | --- | --- |
| prompt | 初期入力 | 検査する（空と 2000 文字超を判定） |
| negative_prompt | 初期入力 | 対象外（後続の段階で扱う） |
| width / height | 初期入力 | 検査する（範囲・8 の倍数） |
| steps | 初期入力 | 検査する（範囲） |
| cfg | 初期入力 | 検査する（範囲） |
| seed | 初期入力 | 対象外（後続の段階で扱う） |
| model reference | 初期入力 | 対象外（モデルの読み込みは未対応） |
| image reference | 出力 | 対象外（画像は生成しない） |

negative_prompt・seed・model reference は、この段階では検査していません。検査の対象を 5 項目に絞ったのは、生成の前に確かめられる範囲を明確にするためです。

## 仕様

### 検査関数

`check_input(prompt, width, height, steps, cfg)` は次の dict を返します。

- `ok`: 問題が一つも無い時は True、そうでない時は False。
- `problems`: 日本語の問題文のリスト。問題が無い時は空のリスト。
- `normalized`: 正規化した値（`width`・`height`・`steps`・`cfg`）。

### prompt の規則

- 文字列でなければ ValueError にします。
- 前後の空白を除いて 1 文字以上が必要です。空の時は問題として記録します。
- 文字数は 2000 文字以下です。超えた時は問題として記録します（正規化はしません）。

### width と height の規則

- 整数（int）でなければ ValueError にします。bool は整数として扱いません。
- 範囲は 256 以上 2048 以下です。範囲外の時は範囲内に収め、問題として記録します。
- 8 の倍数である必要があります。8 の倍数でない時は、下の 8 の倍数に切り捨て、問題として記録します。
- 処理の順序は「範囲に収める」→「8 の倍数に切り捨てる」です。範囲の両端（256 と 2048）は 8 の倍数なので、切り捨てても下限を割りません。

例: 幅 515 は 512 に切り捨てられ、問題「width は 8 の倍数で指定してください」が記録されます。幅 100 は 256 に収められ、範囲外の問題が記録されます。

### steps の規則

- 整数（int）でなければ ValueError にします。bool は受け付けません。
- 範囲は 1 以上 150 以下です。範囲外の時は範囲内に収め、問題として記録します。

### cfg の規則

- 整数または浮動小数点数でなければ ValueError にします。bool と文字列は受け付けません。
- NaN と無限大は ValueError にします。範囲の比較が成り立たないためです。
- 範囲は 1.0 以上 20.0 以下です。範囲外の時は範囲内に収め、問題として記録します。
- 戻り値は必ず float です。整数で指定された値も float に変換します。

### 操作の規則

`run_image_input_check(params)` は次のように動きます。

- `params` が dict でなければ TypeError にします。
- `prompt`・`width`・`height`・`steps`・`cfg` のいずれかが無ければ、足りない名前を並べた日本語の ValueError にします。
- 揃っていれば `check_input` を呼び、`{"result": 検査結果}` を返します。規則を外れた値は例外にせず、`result` の `problems` に記録します。

`OPS` は `{"utility_image_input_check": run_image_input_check}` の一件だけを持ちます。

### 例外と問題の違い

- **例外（ValueError・TypeError）**: 型が規則に合わない時に使います。例えば文字列の steps や bool の幅です。呼び出し元の入力の作り方が誤っているので、処理を止めます。
- **問題（problems）**: 型は正しいが値が範囲外や倍数でない時に使います。利用者の入力を補正して返し、どこを直せばよいかを示します。

この分け方により、利用者の入力の誤りは画面で説明でき、呼び出し側の実装の誤りは早く見つかります。

### コメント規則

新規・変更した関数の宣言直前には、日本語キー（責務・処理・引数・戻り値・エラー）の有効な JSON 風コメントを一行で書きます。内部の通常コメントも日本語です。規則の詳細は `.claude/cloud-rules/COMMENT_RULES.md` にあります。

## 試験

試験は `core/cmd/mods/train/test_image_input_check.py`（20 件）と `core/cmd/mods/train/test_assist_ops_issue_bn.py`（8 件）にあります。標準ライブラリの unittest を使います。

実行の手順は次のとおりです。

```
cd core/cmd/mods/train && python3 -m unittest test_image_input_check test_assist_ops_issue_bn -q
```

この手順で `OK` と表示されることを、完了の条件とします。モジュールの構文は次の手順で確かめます。

```
cd core/cmd/mods/train && python3 -m py_compile image_input_check.py assist_ops_issue_bn.py
```

### 試験の内容

- 正常な入力が問題無しで通り、値がそのまま正規化されること。
- prompt の空白だけの入力と、2000 文字ちょうど・2001 文字の境界。
- 幅・高さの 8 の倍数への切り捨て（515 → 512、1001 → 1000）と、範囲外の補正（100 → 256、4096 → 2048）。
- 幅・高さの下限と上限のちょうどの値。
- steps の下限 1 と上限 150、範囲外の補正（0 → 1、151 → 150）。
- cfg の下限 1.0 と上限 20.0、範囲外の補正（0.5 → 1.0、25 → 20.0）、整数の cfg が float になること。
- bool・文字列・NaN の型の誤りが ValueError になること。
- 複数の問題が同時に集められること。
- 操作の戻り値が `result` キーだけを持つこと、dict 以外で TypeError になること、足りない項目の名前が ValueError に含まれること。
- `OPS` が `utility_image_input_check` の名前で登録されていること。

### 試験の範囲外

- 実際の SDXL 生成の結果（画像の品質や速度）は試験しません。
- ComfyUI との連携や Flow Node としての動作は試験しません。

## 未対応

次の項目は、この文書の段階では実装していません。

- **画像は生成しません。** `check_input` は検査だけを行い、推論を実行しません。画像の reference も出力しません。
- **モデルは読み込みません。** SDXL のチェックポイントや model reference の解決は行いません。モデルの配置と取得は別の段階で扱います。
- **negative_prompt と seed は検査しません。** 初期入力に含まれますが、この段階では規則を定めていません。
- **Flow Node としての登録はしません。** 操作の登録までで、Flow Node の定義と配線は後続の作業です。
- **ComfyUI へは接続しません。** 高度な ControlNet や複雑な Workflow は、Issue の方針どおり ComfyUI へ委譲します。
- **GPU の利用は確認しません。** 学習・推論のメモリ配分は、実機の段階で別に確認します。

### §25 段階 3: 実機での手動手順（未検証）

次の手順は、実機で SDXL の簡易生成を確かめるための手順です。この文書の作成時点では、実機を使っていないため **未検証** です。実行した時は、結果と日付をこの節に追記します。

1. 検査を通った入力（例: prompt「a red fox」、幅 512、高さ 512、steps 20、cfg 7.0）を用意します。 **未検証**
2. SDXL のモデルの参照を用意し、配置の場所を確かめます。 **未検証**
3. 検査の結果の `normalized` の値をそのまま生成の入力に渡します。 **未検証**
4. 生成が終わったら、画像の reference が返ることを確かめます。 **未検証**
5. 検査で問題が出た入力（例: 幅 515）を渡し、補正後の値で生成されることを確かめます。 **未検証**

手順の 2 と 4 は、モデルの読み込みと画像の出力を含むため、この検査の範囲の外です。実行の前には、GPU の空き容量を確かめ、メモリ不足の時はまずオフロードを検討します。

## 関連

- 作業の手順: `.claude/cloud-rules/WORKFLOW.md`
- コメント規則: `.claude/cloud-rules/COMMENT_RULES.md`
- 設計書の規則: `.claude/cloud-rules/DESIGN_DOCS_RULES.md`
- 対象の実装: `core/cmd/mods/train/image_input_check.py`、`core/cmd/mods/train/assist_ops_issue_bn.py`
- 試験: `core/cmd/mods/train/test_image_input_check.py`、`core/cmd/mods/train/test_assist_ops_issue_bn.py`
