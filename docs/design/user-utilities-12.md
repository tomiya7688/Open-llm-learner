# 利用者の補助機能の配線（第十二陣）

> 目的: 第十一陣（U3601〜U3617）で作った純粋な関数を、学習画面から呼べる op と、画面の入力欄にする。配線が無いと利用者は使えない。
> 状態: 設計中

## 方針

- op は `assist_ops2` と同じ書き方（`_need_*` で検査し、`_call_checked` で ValueError・TypeError を InputError にする）。
- op を置くモジュールは二つに分け、一つのファイルが長くなりすぎないようにする（`assist_ops3.py` は U3601〜U3609、`assist_ops4.py` は U3610〜U3617）。
- `serve_main.LEARN_OPS` と GUI の `UTILITY_OPS`・`UTILITY_FIELDS` に、同じ名前を登録する。

## U3701 U3601〜U3609 の op（`core/cmd/mods/train/assist_ops3.py`）

> 根拠: 勝敗の集計・風向・出席・期間・曲目・番号・歩留まり・練習・修理の 9 関数を、学習画面から呼べるようにする。

- op 名: `utility_win_record`・`utility_wind`・`utility_attendance`・`utility_period_span`・`utility_setlist`・`utility_serial`・`utility_yield`・`utility_sport_pace`・`utility_repair_log`。
- 入力の名前は関数の引数名と揃える。試験で、9 件すべてが OPS に登録され、正常な入力で結果が返ることを確かめる。

## U3702 U3610〜U3617 の op（`core/cmd/mods/train/assist_ops4.py`）

> 根拠: 読書の一覧・額の外寸・観測の記録・校正・工程・発注・売上・注文の 8 関数を、学習画面から呼べるようにする。

- op 名: `utility_reading_list`・`utility_frame_size`・`utility_observation_log`・`utility_proof_log`・`utility_process_log`・`utility_reorder_list`・`utility_sales_period`・`utility_order_slip`。
- 試験で、8 件すべてが OPS に登録され、正常な入力で結果が返ることを確かめる。

## U3703 画面の入力欄（`gui/learn/utility_panel.js`）

> 根拠: 17 件の op を、画面の `UTILITY_OPS`・`UTILITY_TITLES`・`UTILITY_FIELDS`・`BUILDERS` に登録する。

- 入力欄の名前は関数の引数名と同じ。表示名は日本語。
- 試験（tools/gui/test_utility_fields_r12.js）で、17 件すべての定義と欄の型を確かめる。

## U3704 サーバーへの登録（`core/cmd/mods/train/serve_main.py`）

> 根拠: 17 件の op 名を `LEARN_OPS` に足す。試験 `test_serve_ops_pause` の重複確認を通す。

## U3705 第二十二回の想定利用者（P2201〜P2300）

> 根拠: 人物像の要望を増やし、次の候補の根拠にする。年齢は `persona_ages_22.txt` の値をそのまま使う。

## U3706 郵便の重さ区分と料金の目安（`core/cmd/mods/train/postal_weight.py` を新規）

> 根拠: 第二十一回の利用者（人物番号の無い要望）の「郵便物の重さと料金を調べたい」。重さ（グラム）を入力し、定めた区分の名前と料金の目安を返す。料金表は呼び出し側が渡す。関数の中で外部へ問い合わせない。

## U3707 ゴミの収集日の一覧（`core/cmd/mods/train/garbage_schedule.py` を新規）

> 根拠: 第二十一回の利用者の「ゴミの収集日を忘れたくない」。開始日と曜日の並びから、指定した期間の収集日を返す。自治体の規則は呼び出し側が渡す。

## U3708 家計の支払期日の残り日数（`core/cmd/mods/train/bill_due.py` を新規）

> 根拠: 第二十一回の利用者の「支払期日を一覧で見たい」。期日と基準日から、期限切れ・今週・来月の区分に分けて返す。

## U3709 引っ越しの箱の中身の一覧（`core/cmd/mods/train/moving_boxes.py` を新規）

> 根拠: 第二十一回の利用者の「箱ごとの中身と部屋を一覧にしたい」。箱番号・部屋・中身を受け取り、箱番号順と部屋別の表を返す。同じ箱番号の重複は検査して拒否する。

## U3710 貸出の期限と返却予定（`core/cmd/mods/train/rental_due.py` を新規）

> 根拠: 第二十一回の利用者の「貸し出した物の返却期限を管理したい」。貸出日と日数から返却期限を求め、期限切れの一覧を返す。日数が 0 以下や不正な日付は拒否する。

## U3711 Hugging Face からの実取得試験（`core/cmd/mods/train/hf_fetch.py` の実通信版）

> 根拠: huggingface.co へこの環境から 200 で到達できることを確かめた。公開モデルの設定ファイル（config.json）だけを実際に取得し、取得の経路を試験する。利用者のトークンは利用者が入力する。トークンを保存・記録しない。

- 試験: 公開モデル一つの config.json を取得し、JSON として読めることを確かめる。失敗時（404・認証要求）は、原因の文を返す。

## U3712 llama.cpp による GGUF の実読込試験

> 根拠: pypi.org から llama-cpp-python（CPU 版）を取得できることを確かめた。学習・書き出しした GGUF を実際に読み込み、テンソル名と形状が llama.cpp の期待と一致するかを検査する。GPU は使わない（CPU で十分）。

- 試験: 小さなモデルを書き出し、llama-cpp-python で読み込み、トークンを一つ生成できることを確かめる。読めない場合は、どのテンソルが合わないかを一覧にする。
