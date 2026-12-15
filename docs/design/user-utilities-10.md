# 利用者の補助機能（第十陣）と足りない要素の実装

> 目的: 第二十回の想定利用者（P2001〜P2100）の「足りない要素」のうち、この環境で純粋な関数として作れる部分を実装する。外部サービスへの通信、実機、GPU は含めない。
> 状態: 設計中。各項目の実装と試験は、作業単位ごとに小さなモジュールとして追加する。

## 方針

- 入力と出力は標準ライブラリだけで扱える形（文字列、整数の列、辞書）にする。
- 通信・画像の読み込み・ファイルの書き込みは、関数の中では行わない。呼び出し側に渡す。
- 不正な入力は例外または `{"ok": False, "reason": ...}` で返し、黙って既定値にしない。
- 試験は同じモジュール名の `test_*.py` に書く（`python3 -m unittest <module> -q` で通ること）。

## U3501 MusicXML の音符の読み取り（`core/cmd/mods/train/musicxml_read.py`）

> 根拠: P2001〜P2100 の楽譜の読み取り（M17）。入力形式は MusicXML に限る。画像の楽譜は読まない。

- 入力: MusicXML の文字列（part・measure・note）。
- 出力: 音符の列 `{"step", "alter", "octave", "duration", "rest"}`。休符は `rest: True`。
- 不正な XML と必須要素の欠落は `ValueError`。
- 必須要素は part の中の measure。measure が一つも無い part は `ValueError`。measure はあるが音符が無い場合は空の列を返す。

## U3502 書誌検索の要求の組立と応答の解析（`core/cmd/mods/train/crossref_query.py`）

> 根拠: P2001〜P2100 の書誌検索（M15）。通信は行わず、要求の文字列と応答の解析だけを作る。

- `build_query(title, author, rows)`: 検索語の検査（空、長すぎ、制御文字を拒否）と URL の問い合わせ文字列を返す。利用者のメールアドレスは含めない。
- `parse_response(json_text)`: 応答の `message.items` から `{"title", "authors", "year", "doi"}` の列を作る。欠けた項目は空として扱う。

## U3503 二値画像からの EAN-13 行の切り出し（`core/cmd/mods/train/barcode_scan.py`）

> 根拠: P2001〜P2100 のバーコードの読み取り（M16）。画像の読み込みは含めず、輝度の二次元配列を入力にする。

- `otsu_threshold(gray)`: 0〜255 の輝度の二次元配列から大津の閾値を返す。
- `scan_rows(gray)`: 各行を二値化し、EAN-13 の両端のガードが見つかる行を優先して、`barcode_read.read_ean13` に渡せる 0/1 の列を返す。見つからない時は `ok: False`。

## U3504 MoE の GGUF テンソル名と書き出し計画の検査（`core/cmd/mods/train/moe_gguf_plan.py`）

> 根拠: P2001〜P2100 の hybrid・MoE の GGUF 書き出し（M26）。書き出しはせず、名前と形の計画だけを作る。

- `expert_tensor_names(layer, expert_count)`: `moe_stack` の expert の名前を、llama.cpp の MoE の名前（`ffn_gate_exps` など）に対応させた計画を返す。
- `check_plan(plan)`: 形の不一致、同じ名前の重複、欠けた層を検出し、問題の一覧を返す。

## U3505 同時通訳パイプラインの契約と実行器（`core/cmd/mods/train/interp_pipeline.py`）

> 根拠: P2001〜P2100 の同時通訳と音声での対話（M18）。音声認識・翻訳・音声合成の実装は外部サービスに依存するため、段の契約と実行器だけを作る。

- 段は `(name, fn)` の列。`run_pipeline(stages, segments)` は各段の出力を次の段へ渡し、段ごとの時間と件数を返す。
- 段が例外を投げた時は、その区間だけを `error` として記録し、次の区間に進む。

## U3506 振付のステップ列の読み取り（`core/cmd/mods/train/choreo_steps.py`）

> 根拠: P2001〜P2100 の振付・手本（M17）。入力は「1 2 3 4 ターン」のような、数え上げとステップ名の並びのテキストに限る。

- `parse_steps(text)`: 空白区切りの語を、数字（拍）とステップ名に分け、拍の合計と順序を返す。未知の語は `ValueError`。

## U3507 MusicXML の音符から ABC 記法への変換（`core/cmd/mods/train/musicxml_to_abc.py`）

> 根拠: U3501 の出力を、既存の `score_transpose` が扱える ABC 記法にする。

- `to_abc(notes)`: 音名・臨時記号・オクターブ・長さを ABC の表記にする。休符は `z`。

## U3508 書誌の応答から BibTeX への変換（`core/cmd/mods/train/crossref_to_bibtex.py`）

> 根拠: U3502 の出力を、既存の `biblio_format` と同じ形の BibTeX にする。

- `to_bibtex(item)`: 鍵を「著者の姓と年」から作り、項目を欠けない形で書く。波括弧の入った値は検査して拒否する。

## U3509 画像から EAN-13 行の読み取りの結合試験（`core/cmd/mods/train/test_barcode_pipeline.py`）

> 根拠: U3503 と既存の `barcode_read` が一連でつながることを確かめる試験。

## U3510 MoE の書き出し計画の検査の拡充（`core/cmd/mods/train/test_moe_gguf_plan.py`）

> 根拠: U3504 の拒否の条件（形の不一致、重複、欠けた層）を、境界の値で確かめる試験。

## U3511 人物像の年齢の照合の自動化（`tools/cloud/check_persona_gaps.py` の拡張）

> 根拠: 人物像の年齢が `persona_ages_*.txt` と一致することを、検査の中で確かめる。年齢の範囲は 10〜80 歳。

## U3512 新しい補助機能の入力欄の検査（`tools/gui/test_utility_fields_r10.js`）

> 根拠: U3501〜U3508 の op を画面に出す時、入力欄の名前と型が `UTILITY_FIELDS` と一致することを確かめる。

## U3513 第十陣の op の配線（`core/cmd/mods/train/assist_ops2.py`・`serve_main.py`）

> 根拠: U3501〜U3508 の純粋関数を、学習画面から呼べる op として登録する。登録が無いと画面からは使えない。

- `assist_ops2.OPS` に次の op を足す: `utility_musicxml_read`・`utility_crossref_query`・`utility_barcode_scan`・`utility_moe_gguf_plan`・`utility_interp_pipeline`・`utility_choreo_steps`・`utility_musicxml_to_abc`・`utility_crossref_to_bibtex`。
- 入力は `_need_str`・`_need_list` などで検査し、不正な入力は `InputError` にする。
- `serve_main.LEARN_OPS` に同じ名前を足す。試験で登録数を確かめる。

## U3514 第十陣の入力欄と画面の試験（`gui/learn/utility_panel.js`・`tools/gui/test_utility_fields_r10.js`）

> 根拠: 画面から上の 8 つの op を呼べるようにし、U3512 の試験の skip を無くす。

- `UTILITY_OPS`・`UTILITY_TITLES`・`UTILITY_FIELDS` に 8 つの op を追加する。入力欄の名前は op の引数名と同じにする。
- `tools/gui/test_utility_fields_r10.js` の skip を外し、8 つすべてが定義されていることを確かめる。

## U3515 人物像の年齢の照合の設計書への反映（`docs/design/user-gaps-m.md`）

> 根拠: U3511 で、年齢の行を持つ回だけを照合の対象にした。その判断と、シード化前の回の扱いを設計書に書く。

- 照合の対象: `persona_ages_*.txt` に行がある回。行が一つも無い回（第 2〜6 回）は対象外とし、要確認にしない。
- 検査の結果の読み方と、要確認の一覧の意味を書く。

## U3516 通訳パイプラインの境界の試験（`core/cmd/mods/train/test_interp_pipeline.py`）

> 根拠: 段が空の時、区間が空の時、段の例外が次の区間に影響しないことを確かめる試験を足す。

## U3517 画像の行の切り出しの境界の試験（`core/cmd/mods/train/test_barcode_scan.py`）

> 根拠: 全部白・全部黒・閾値の境界（同じ輝度）・行が一つの画像で、scan_rows が黙って誤った番号を返さず、`ok: False` を返すことを確かめる。

## U3518 MusicXML の読み取りの不正入力の試験（`core/cmd/mods/train/test_musicxml_read.py`）

> 根拠: 空の文字列、音符の無い part、duration が無い音符（grace を除く）、知らない step の時に、ValueError で止まることを確かめる。
