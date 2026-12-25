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

### 入出力キー（U3701 の 9 件）

入力は `req` の辞書のキーです。型は `assist_ops2` の `_need_*` の検査に合わせ、必須は検査で必ず読むキーです。出力は各 op の戻り値の dict のキーです。

#### utility_win_record

| 向き | キー | 型 | 必須・省略可 | 内容 |
| --- | --- | --- | --- | --- |
| 入力 | results | 列（"win"・"loss"・"draw"） | 必須 | 勝敗の列 |
| 出力 | games・wins・losses・draws | 整数 | — | 件数 |
| 出力 | win_rate | 数（％）または None | — | 勝率 |
| 出力 | longest_win_streak | 整数 | — | 最長連勝 |

#### utility_wind

| 向き | キー | 型 | 必須・省略可 | 内容 |
| --- | --- | --- | --- | --- |
| 入力 | deg | 数 | 必須 | 風向の度数（0 が北、時計回り） |
| 入力 | ms | 数 | 必須 | 風速（m/s、0 以上） |
| 出力 | direction | 文字列 | — | 16 方位の名前 |
| 出力 | beaufort | 整数 | — | 風力階級（0〜12） |

#### utility_attendance

| 向き | キー | 型 | 必須・省略可 | 内容 |
| --- | --- | --- | --- | --- |
| 入力 | records | 辞書（名前から出欠の列） | 必須 | 出欠の記録 |
| 出力 | sessions | 整数 | — | 回の数 |
| 出力 | participants | 辞書 | — | 名前ごとの attended と rate |
| 出力 | per_session | 列 | — | 回ごとの出席人数 |

#### utility_period_span

| 向き | キー | 型 | 必須・省略可 | 内容 |
| --- | --- | --- | --- | --- |
| 入力 | start | 文字列（YYYY-MM-DD） | 必須 | 開始日 |
| 入力 | end | 文字列（YYYY-MM-DD） | 必須 | 終了日（開始日以降） |
| 出力 | days・years・months・remainder_days | 整数 | — | 日数と年月日の差 |
| 出力 | start_wareki・end_wareki・text | 文字列 | — | 和暦と表示文 |

#### utility_setlist

| 向き | キー | 型 | 必須・省略可 | 内容 |
| --- | --- | --- | --- | --- |
| 入力 | songs | 列（[曲名, 季節, 分数]） | 必須 | 曲目（季節は春・夏・秋・冬） |
| 出力 | songs | 列 | — | 季節順の曲 |
| 出力 | total_minutes・hours・rest_minutes | 数 | — | 合計時間 |
| 出力 | text | 文字列 | — | 合計の表示文 |
| 出力 | duplicates | 列（文字列） | — | 重複した曲名 |

#### utility_serial

| 向き | キー | 型 | 必須・省略可 | 内容 |
| --- | --- | --- | --- | --- |
| 入力 | items | 列（文字列） | 必須 | 番号（例 "A-0012"） |
| 入力 | width | 整数（1 以上） | 必須 | ゼロ埋めの桁数 |
| 出力 | duplicates | 列 | — | 重複した番号 |
| 出力 | gaps | 列 | — | 欠番 |
| 出力 | next | 文字列 | — | 次の空き番号 |

#### utility_yield

| 向き | キー | 型 | 必須・省略可 | 内容 |
| --- | --- | --- | --- | --- |
| 入力 | items | 列（[投入量, 産出量]、1 行が 1 日） | 必須 | 投入と産出 |
| 出力 | yield_percent | 数（％） | — | 歩留まり |
| 出力 | total_input・total_output | 数 | — | 合計 |
| 出力 | daily_average | 数 | — | 一日の平均 |

#### utility_sport_pace

| 向き | キー | 型 | 必須・省略可 | 内容 |
| --- | --- | --- | --- | --- |
| 入力 | rows | 列（date・event・minutes・meters） | 必須 | 練習の行（meters は省略可） |
| 出力 | by_event | 辞書 | — | 種目ごとの minutes・meters・pace_min_per_100m |
| 出力 | by_week | 辞書 | — | "YYYY-Www" ごとの minutes・meters |

#### utility_repair_log

| 向き | キー | 型 | 必須・省略可 | 内容 |
| --- | --- | --- | --- | --- |
| 入力 | rows | 列（date・target・content・cost・warranty_until は省略可） | 必須 | 修理の行 |
| 入力 | as_of | 文字列（YYYY-MM-DD） | 必須 | 基準日（今日の日付は使わない） |
| 出力 | by_target | 辞書 | — | 対象ごとの count と cost |
| 出力 | warranty | 辞書 | — | expired・expiring_soon の列 |

## U3702 U3610〜U3617 の op（`core/cmd/mods/train/assist_ops4.py`）

> 根拠: 読書の一覧・額の外寸・観測の記録・校正・工程・発注・売上・注文の 8 関数を、学習画面から呼べるようにする。

- op 名: `utility_reading_list`・`utility_frame_size`・`utility_observation_log`・`utility_proof_log`・`utility_process_log`・`utility_reorder_list`・`utility_sales_period`・`utility_order_slip`。
- 試験で、8 件すべてが OPS に登録され、正常な入力で結果が返ることを確かめる。

### 入出力キー（U3702 の 8 件）

入力は `req` の辞書のキーです。型は `assist_ops2` の `_need_*` の検査に合わせ、必須は検査で必ず読むキーです。出力は各 op の戻り値の dict のキーです。

#### utility_reading_list

| 向き | キー | 型 | 必須・省略可 | 内容 |
| --- | --- | --- | --- | --- |
| 入力 | text | 文字列（CSV、1 行目は見出し） | 必須 | 見出しは「書名」「著者」が必要、「読了日」は省略可 |
| 出力 | duplicate_titles | 列 | — | 重複した書名 |
| 出力 | books | 列（{書名, 著者}） | — | 重複を除いた一覧 |
| 出力 | by_author | 辞書 | — | 著者ごとの件数 |
| 出力 | read_count | 整数 | — | 読了日のある行の数 |

#### utility_frame_size

| 向き | キー | 型 | 必須・省略可 | 内容 |
| --- | --- | --- | --- | --- |
| 入力 | work_w_mm・work_h_mm | 数（mm） | 必須 | 作品の幅と高さ |
| 入力 | mat_mm | 数（mm） | 必須 | マットの幅 |
| 入力 | face_mm | 数（mm） | 必須 | 見付けの幅 |
| 入力 | bar_mm | 数（mm） | 必須 | 材料の長さ |
| 入力 | kerf_mm | 数（mm） | 省略可（省略時 0） | 切断の刃の幅 |
| 出力 | outer_w_mm・outer_h_mm | 数（mm） | — | 額の外寸 |
| 出力 | pieces_mm | 列 | — | 四辺の材料の長さ |
| 出力 | bars・cuts・kerf_loss_mm・bar_layout | — | — | 必要な本数、切断、切り損失、配置 |

#### utility_observation_log

| 向き | キー | 型 | 必須・省略可 | 内容 |
| --- | --- | --- | --- | --- |
| 入力 | rows | 列（[日付, 対象名, 天候]） | 必須 | 観測の行 |
| 入力 | targets | 列（文字列） | 必須 | 確かめたい対象名 |
| 出力 | counts | 辞書 | — | 対象ごとの count と last |
| 出力 | unobserved | 列（文字列） | — | 観測の無い対象名 |

#### utility_proof_log

| 向き | キー | 型 | 必須・省略可 | 内容 |
| --- | --- | --- | --- | --- |
| 入力 | rows | 列（[行番号, 指摘, 状態]） | 必須 | 校正の指摘 |
| 出力 | table | 列（辞書） | — | 行番号順の表 |
| 出力 | open | 列（辞書） | — | 未対応の指摘 |

#### utility_process_log

| 向き | キー | 型 | 必須・省略可 | 内容 |
| --- | --- | --- | --- | --- |
| 入力 | rows | 列（[工程名, 所要時間（分）]） | 必須 | 空の列は不可 |
| 出力 | table | 列（工程名・minutes・share） | — | 工程ごとの表 |
| 出力 | total_minutes | 数 | — | 合計 |
| 出力 | total | 辞書（hours・minutes） | — | 合計の時間 |

#### utility_reorder_list

| 向き | キー | 型 | 必須・省略可 | 内容 |
| --- | --- | --- | --- | --- |
| 入力 | rows | 列（[品目, 在庫数, 最低在庫, 発注の単位]） | 必須 | 在庫の行 |
| 出力 | items | 列（辞書） | — | 品目・在庫数・最低在庫・発注の単位・発注数 |

#### utility_sales_period

| 向き | キー | 型 | 必須・省略可 | 内容 |
| --- | --- | --- | --- | --- |
| 入力 | rows | 列（[日付, 店, 金額]） | 必須 | 売上の行 |
| 入力 | current | 列（[開始日, 終了日]） | 必須 | 今の期間 |
| 入力 | previous | 列（[開始日, 終了日]） | 必須 | 前の期間 |
| 出力 | items | 列（辞書） | — | 店・current・previous・diff |

#### utility_order_slip

| 向き | キー | 型 | 必須・省略可 | 内容 |
| --- | --- | --- | --- | --- |
| 入力 | rows | 列（[注文の番号, 日付, 品目, 数量]） | 必須 | 注文の行 |
| 出力 | totals | 列（辞書） | — | 日付・品目ごとの数量 |
| 出力 | duplicate_orders | 列（文字列） | — | 重複した注文の番号 |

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

## U3713 チェックポイントの保持数と容量の上限（画面の入力欄）

> 根拠: 利用者が途中保存の数と容量を決められるように、学習画面に上限の入力欄を置く。既存の保持数の関数（U2601 系）を画面から呼ぶ。

## U3714 時間帯の指定（学習の開始と停止の画面）

> 根拠: 利用者が「夜だけ学習する」を選べるように、時間帯の入力欄を学習画面に置く。既存の時間帯の判定を呼ぶ。

## U3715 Ollama への取り込みの手順書き出し

> 根拠: 利用者が学習したモデルを Ollama で使えるように、Modelfile の文面を書き出す。実際の Ollama の起動は利用者の環境で行う。

## U3716 モデルカードの書き出し

> 根拠: 学習したモデルの説明（用途・データ・制限）を、利用者が共有できるように Markdown で書き出す。既存の説明文の関数を呼ぶ。

## U3717 チャット画面の画像の添付と表示

> 根拠: チャット画面で画像を送って質問できるように、添付欄と表示の部品を作る。画像の検査（サイズ・形式）は純粋関数で行う。

## U3718 Hugging Face からの取得の補助スクリプト（利用者のトークン入力）

> 根拠: 利用者が自分のトークンを入れるだけでモデルを取得できるように、取得の補助スクリプトを作る。トークンは環境変数か入力欄からのみ読み、保存しない。

## U3719 学習の自動調整（学習率の候補を比べる）

> 根拠: 一般の利用者は何度も学習できないため、学習率の候補を短く試して選ぶ仕組みを作る。試験は既存の損失の関数を使う。

## U3720 学習途中の検証（予測以外の評価）

> 根拠: 学習の途中で、予測の正しさ以外（同じ入力での安定性・出力の長さ）も確かめる。結果は学習画面に一覧で出す。

## U3721 時間帯外の学習の停止と再開（学習ループへの配線）

> 根拠: 利用者は学習を夜だけ動かしたい。時間帯の判定（U3714）の結果で、学習を止めて次の時間帯で再開する。停止は途中保存の後に行う。

## U3722 他の作業のための VRAM・RAM の退避

> 根拠: 利用者が他のアプリを使う時、学習や推論が使っているメモリを退避できるように、優先度と退避の判定を純粋関数にする。実際の退避は呼び出し側が行う。

## U3723 チャット画面の画像の送信（配線）

> 根拠: U3717 で作った添付の検査を、チャット画面の送信処理に組み込む。拒否された画像は理由を表示する。

## E101 画像から説明文（img2txt）の配線（`utility_img2txt_op`）

> 根拠: 既存の `img2txt_generate(req)`（学習済みの `model_dir` と画素が必要）を、学習画面から呼べる補助 op にする。偽の文を返す placeholder は作らない。

- op 名: `utility_img2txt_op`。検査は `core/cmd/mods/train/wire_img2txt_check.py` の `run(params)` が行い、既存の関数 `img2txt.img2txt_generate` を呼ぶ。
- 登録: `core/cmd/mods/train/assist_ops_image.py`（検査の誤りを `InputError` に変える）。`serve_main.py` の一つの import・登録ブロックと、`LEARN_OPS` の一行。
- 入力（`req` の辞書）:

| 向き | キー | 型 | 必須・省略可 | 内容 |
| --- | --- | --- | --- | --- |
| 入力 | model_dir | 空でない文字列 | 必須 | 学習済みの img2txt の成果物のフォルダ |
| 入力 | pixels | 0〜255 の整数の二次元配列 | 必須 | 濃淡の画像。縦横は 4 の倍数（パッチの大きさ）。行の長さはそろえる |
| 入力 | max_new_tokens | 1 以上の整数 | 必須 | 生成する byte 数（上限 512 は `img2txt_generate` が検査する） |
| 出力 | text | 文字列 | — | 生成した説明文 |

- 学習画面: `gui/learn/utility_panel.js` の `UTILITY_OPS`・`UTILITY_TITLES`・`UTILITY_FIELDS`・`BUILDERS` に登録する。画素は JSON の二次元配列の文字として入力する（ファイルは使わない）。
- 試験: `core/cmd/mods/train/test_wire_img2txt_check.py` は偽のモジュールで `img2txt_generate` を差し替え、学習済みモデルも通信も使わない。`tools/gui/test_utility_panel.js` の `(img2txt)` は入力欄と要求の形を確かめる。
- 状態: 配線済み。学習済みモデルが無い時は `img2txt_generate` の `ValueError` が理由として返る。

## U3724 Hugging Face 取得の CLI（利用者のトークン入力）

> 根拠: U3718 の関数を、コマンドラインから呼べるようにする。トークンは環境変数か対話入力のみで読み、表示や保存をしない。

## 第十陣の配線（十九の op を学習画面の許可リストへ）

> 目的: 純粋な関数を、学習画面から呼べる op として接続する。接続されていない関数は、利用者にとって実装されていないのと同じです。

- 対象は `assist_ops_issue_a` 〜 `assist_ops_issue_h` の八群（計十九の op）です。各群は `OPS` の対応表を持ちます。
- `serve_main.py` は、各群を `trainer.OPS.setdefault` で登録します（既存の登録と同じ形）。
- 同じ `serve_main.py` で、十九の op 名を `LEARN_OPS` に加えます。これにより、学習画面から `POST /ops/<name>` で呼べます。
- 画面の選択欄（`gui/learn/utility_panel.js` の `UTILITY_OPS`）と入力欄への追加は、別の作業単位（候補 G104）で行います。
- 試験は、各群の `test_assist_ops_issue_*.py`（計百十件以上）で、正常系・型の誤り・鍵の欠落・未知の mode を確かめます。

## 第十一陣の配線（八群・十六の op を学習画面の許可リストへ）

> 目的: 研究の Issue（#138・#139・#140・#143・#144・#168・#169・#170）の純粋な関数を、学習画面から呼べる op として接続する。

- 対象は `assist_ops_issue_i` 〜 `assist_ops_issue_p` の八群（計十六の op）です。
- `serve_main.py` は、各群を `trainer.OPS.setdefault` で登録し、十六の op 名を `LEARN_OPS` に加えます。
- 各純粋な関数の仕様・試験・未対応は、それぞれの設計書（issue-138 〜 issue-170）にあります。
- 画面の選択欄と入力欄への追加は、別の作業単位（候補 G104）で行います。

## 第十二陣の配線（七群・十三の op と学習画面の選択欄）

> 目的: 研究の Issue（#147・#148・#149・#150・#151・#152・#155）の純粋な関数を、学習画面から呼べる op として接続し、十九の op を選択欄に出す。

- 対象は `assist_ops_issue_q` 〜 `assist_ops_issue_w` の七群（計十三の op）です。
- `serve_main.py` は、各群を `trainer.OPS.setdefault` で登録し、十三の op 名を `LEARN_OPS` に加えます。
- `gui/learn/utility_panel.js` は、前の単位で配線した十九の op を `UTILITY_OPS`・`UTILITY_TITLES`・`UTILITY_FIELDS`・`BUILDERS` に追加しました。JSON の値は `JSON.parse` で読み、mode を持つ op は選択欄で種類を選びます。
- 試験は `tools/gui/test_utility_panel.js`（42 件、exit 0）と、各群の `test_assist_ops_issue_*.py` です。
