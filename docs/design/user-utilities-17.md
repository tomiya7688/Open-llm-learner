# 利用者の補助機能（第十七陣）: 年齢・時間・分量などの候補

> 目的: 想定する利用者 P2801〜P2900（第二十八回）の「足りない要素」に挙がった機能のうち、まだ実装が無いものを 25 件の候補として設計する。外部へ通信せず、手元で動く純粋な関数にする。
> 状態: 設計中
> 最終確認日: 2026-12-16

## 要約

- 25 件（U4401〜U4425）は、各節に人物番号を一つ以上の根拠として書きました。根拠の人物は [想定する利用者 P2801〜P2900（第二十八回）](user-personas-28.md) の番号です。
- 実装は `core/cmd/mods/train/` に新しいファイルを一つずつ足す形にします。既存の関数は変えません。画面（gui/learn）への入口は後の作業で足します。
- 既存の実装（core/cmd/mods/train の既存ファイルと関数名、docs/design の同名語）を grep で確かめ、同じファイル名・同じ関数名が既にあるものは選んでいません。

## 全体の方針

- 入力は辞書のリストや文字列だけにし、日付は `YYYY-MM-DD` の文字列で受け取る。現在の日付を関数の中で取らず、引数で渡す（試験を固定するため）。
- 外部への通信と、個人情報の保存はしない。結果は表示用の文字列か辞書で返し、保存は呼び出し側が決める。
- 誤った入力（負の数・空の一覧など）は `ValueError` で拒否し、黙って別の値を返さない。

## U4401 満年齢と数え年を知る
- 根拠（人物番号）: P2801、P2816、P2822、P2887（人物の「満年齢と数え年を知る」）
- 入出力: 生年月日（YYYY-MM-DD）と基準の日を入れると、満年齢と数え年を辞書で返す。基準日が生年月日より前の時は拒否する。
- 実装ファイル: `core/cmd/mods/train/age_count.py`
- 関数名: `age_kazoe`
- 試験名: `test_age_count.py` の「誕生日の前後で満年齢が一つ変わる」

## U4402 摂氏と華氏を換算する
- 根拠（人物番号）: P2822、P2825、P2853、P2899（人物の「摂氏と華氏を換算する」）
- 入出力: 温度（数）と単位（C・F・K）を入れると、他の単位の温度を返す。絶対零度より低い値は拒否する。
- 実装ファイル: `core/cmd/mods/train/temp_convert.py`
- 関数名: `convert_temperature`
- 試験名: `test_temp_convert.py` の「摂氏 0 度と華氏 32 度が一致する」

## U4403 勤務時間の合計を出す
- 根拠（人物番号）: P2827、P2856、P2874、P2885（人物の「勤務時間の合計を出す」）
- 入出力: 出勤と退勤の時刻（HH:MM）の組と休憩の分の一覧を入れると、合計の分を返す。休憩が勤務時間より長い時は拒否する。
- 実装ファイル: `core/cmd/mods/train/work_hours.py`
- 関数名: `total_work_minutes`
- 試験名: `test_work_hours.py` の「日をまたぐ退勤は翌日として計算し、休憩を引く」

## U4404 議事の持ち時間を配分する
- 根拠（人物番号）: P2807、P2856、P2877、P2893（人物の「議事の持ち時間を配分する」）
- 入出力: 総時間（分）と議事ごとの重みを入れると、各議事の分を返す。重みが 0 以下の議事があれば拒否する。
- 実装ファイル: `core/cmd/mods/train/agenda_time.py`
- 関数名: `allocate_minutes`
- 試験名: `test_agenda_time.py` の「合計の分を超えず、余りは先頭から一分ずつ配る」

## U4405 テンポから練習の時間を出す
- 根拠（人物番号）: P2834、P2854、P2863、P2897（人物の「テンポから練習の時間を出す」）
- 入出力: 拍数・テンポ（BPM）・小節数を入れると、かかる秒を返す。テンポは正の数だけ受け付ける。
- 実装ファイル: `core/cmd/mods/train/tempo_bars.py`
- 関数名: `bars_to_seconds`
- 試験名: `test_tempo_bars.py` の「テンポ 120 で四分の四拍子を四小節なら 8 秒」

## U4406 点数から偏差値を出す
- 根拠（人物番号）: P2808、P2819、P2846、P2877（人物の「点数から偏差値を出す」）
- 入出力: 点数の一覧を入れると、平均と標準偏差から各人の偏差値（小数第一位）を返す。標準偏差が 0 の時は 50 を返す。
- 実装ファイル: `core/cmd/mods/train/deviation_score.py`
- 関数名: `deviation_value`
- 試験名: `test_deviation_score.py` の「全員が同じ点数なら偏差値は 50」

## U4407 得票数を集計する
- 根拠（人物番号）: P2816、P2828、P2857、P2886（人物の「得票数を集計する」）
- 入出力: 投票用紙の候補名の一覧と候補の名簿を入れると、候補ごとの得票数と無効票の数を返す。得票の多い順に並べる。
- 実装ファイル: `core/cmd/mods/train/vote_tally.py`
- 関数名: `tally_votes`
- 試験名: `test_vote_tally.py` の「空欄と候補にない名前は無効票として数える」

## U4408 駐車料金を計算する
- 根拠（人物番号）: P2832、P2840、P2865、P2867（人物の「駐車料金を計算する」）
- 入出力: 入庫と出庫の時刻（HH:MM）と料金表（区切りの分ごとの料金と上限）を入れると、料金を返す。日をまたぐ時は翌日として計算する。
- 実装ファイル: `core/cmd/mods/train/parking_fee.py`
- 関数名: `parking_charge`
- 試験名: `test_parking_fee.py` の「区切りごとの料金を足し、上限額で止める」

## U4409 郵送の締切日から逆算する
- 根拠（人物番号）: P2807、P2814、P2815、P2821（人物の「郵送の締切日から逆算する」）
- 入出力: 到着希望日（YYYY-MM-DD）と郵送にかかる日数を入れると、投函の最終日を返す。日数は暦の日で数え、休日は考えない。
- 実装ファイル: `core/cmd/mods/train/mail_deadline.py`
- 関数名: `latest_mail_date`
- 試験名: `test_mail_deadline.py` の「到着希望日から日数分さかのぼる」

## U4410 全員の空き日を合わせる
- 根拠（人物番号）: P2829、P2842、P2889、P2894（人物の「全員の空き日を合わせる」）
- 入出力: 各人の空いている日（YYYY-MM-DD）の一覧を入れると、全員が空いている日を昇順で返す。
- 実装ファイル: `core/cmd/mods/train/date_poll.py`
- 関数名: `common_free_days`
- 試験名: `test_date_poll.py` の「一人でも欠ける日は外す」

## U4411 印刷の用紙の枚数を数える
- 根拠（人物番号）: P2827、P2840、P2855、P2860（人物の「印刷の用紙の枚数を数える」）
- 入出力: 部数・一部の頁数・両面かどうかを入れると、用紙の枚数を返す。部数と頁数は一以上の整数だけ受け付ける。
- 実装ファイル: `core/cmd/mods/train/print_count.py`
- 関数名: `sheets_needed`
- 試験名: `test_print_count.py` の「両面は頁数を二で割って切り上げる」

## U4412 次の受取日を知る
- 根拠（人物番号）: P2823、P2825、P2869、P2895（人物の「次の受取日を知る」）
- 入出力: 基準の日（YYYY-MM-DD）・周期の月数・受取日（日）を入れると、基準の日以降の最初の受取日を返す。
- 実装ファイル: `core/cmd/mods/train/payday_next.py`
- 関数名: `next_payday`
- 試験名: `test_payday_next.py` の「基準の日が受取日当日なら、その日を返す」

## U4413 座席の割り当てを決める
- 根拠（人物番号）: P2828、P2850、P2859、P2860（人物の「座席の割り当てを決める」）
- 入出力: 名前の一覧（重複なし）と座席の数を入れると、名前の順に座席番号を割り当てた表を返す。
- 実装ファイル: `core/cmd/mods/train/seat_plan.py`
- 関数名: `assign_seats`
- 試験名: `test_seat_plan.py` の「座席の数が名前の数より少ない時は拒否する」

## U4414 写真の保存容量を見積もる
- 根拠（人物番号）: P2830、P2838、P2844、P2888（人物の「写真の保存容量を見積もる」）
- 入出力: 枚数と一枚あたりの大きさ（MB）を入れると、必要な容量を MB と GB で返す。
- 実装ファイル: `core/cmd/mods/train/photo_size.py`
- 関数名: `storage_estimate`
- 試験名: `test_photo_size.py` の「一枚 MB と枚数を掛け、GB は 1024 で割る」

## U4415 来客の人数に合わせた分量を出す
- 根拠（人物番号）: P2812、P2833、P2841、P2852（人物の「来客の人数に合わせた分量を出す」）
- 入出力: 人数・一人分の量・予備の割合（%）を入れると、必要な分量を返す。予備の割合は 0 以上だけ受け付ける。
- 実装ファイル: `core/cmd/mods/train/serve_count.py`
- 関数名: `servings_needed`
- 試験名: `test_serve_count.py` の「予備の割合は切り上げて足す」

## U4416 定期券・回数券の残り回数を数える
- 根拠（人物番号）: P2837、P2851、P2884、P2892（人物の「定期券・回数券の残り回数を数える」）
- 入出力: 総数と利用した回数を入れると、残りの回数と警告の有無を返す。
- 実装ファイル: `core/cmd/mods/train/pass_left.py`
- 関数名: `rides_left`
- 試験名: `test_pass_left.py` の「利用が総数を超える時は残りを 0 にして警告を返す」

## U4417 棚卸しの数の差を出す
- 根拠（人物番号）: P2814、P2824、P2831、P2848（人物の「棚卸しの数の差を出す」）
- 入出力: 品目ごとの帳簿の数と実数を入れると、差がある品目と差の数を返す。帳簿に無い品目は拒否する。
- 実装ファイル: `core/cmd/mods/train/stock_count.py`
- 関数名: `count_difference`
- 試験名: `test_stock_count.py` の「差がある品目だけを返す」

## U4418 ボランティアの参加時間を合計する
- 根拠（人物番号）: P2806、P2879、P2884、P2891（人物の「ボランティアの参加時間を合計する」）
- 入出力: 日付と参加時間（分）の一覧を入れると、合計の時間（小数第一位）を返す。負の値は拒否する。
- 実装ファイル: `core/cmd/mods/train/volunteer_hours.py`
- 関数名: `total_hours`
- 試験名: `test_volunteer_hours.py` の「分の合計を時間にし、小数第一位で返す」

## U4419 旅程の移動距離を合計する
- 根拠（人物番号）: P2805、P2826、P2843、P2847（人物の「旅程の移動距離を合計する」）
- 入出力: 区間の距離（km）の一覧を入れると、合計の距離を返す。負の距離は拒否する。
- 実装ファイル: `core/cmd/mods/train/trip_legs.py`
- 関数名: `total_distance`
- 試験名: `test_trip_legs.py` の「区間が無い時は 0 を返す」

## U4420 行列の待ち時間の目安を出す
- 根拠（人物番号）: P2858、P2880、P2883、P2892（人物の「行列の待ち時間の目安を出す」）
- 入出力: 前に並ぶ人数・一人あたりの分・窓口の数を入れると、待ち時間の分を返す。窓口は一以上にする。
- 実装ファイル: `core/cmd/mods/train/queue_wait.py`
- 関数名: `wait_minutes`
- 試験名: `test_queue_wait.py` の「窓口の数で割り、切り上げる」

## U4421 写真を縦横比を保って縮める
- 根拠（人物番号）: P2813、P2839、P2873、P2878（人物の「写真を縦横比を保って縮める」）
- 入出力: 元の幅と高さと上限の幅を入れると、縦横比を保った幅と高さを整数で返す。
- 実装ファイル: `core/cmd/mods/train/aspect_fit.py`
- 関数名: `fit_size`
- 試験名: `test_aspect_fit.py` の「上限より小さい時は元の大きさを返す」

## U4422 写真をアルバムの冊ごとに分ける
- 根拠（人物番号）: P2802、P2812、P2852、P2895（人物の「写真をアルバムの冊ごとに分ける」）
- 入出力: 写真の枚数と一冊の枚数を入れると、冊ごとの枚数の一覧を返す。
- 実装ファイル: `core/cmd/mods/train/album_split.py`
- 関数名: `split_into_albums`
- 試験名: `test_album_split.py` の「最後の冊には余りの枚数が入る」

## U4423 鉢の用土の量を計算する
- 根拠（人物番号）: P2810、P2848、P2858、P2889（人物の「鉢の用土の量を計算する」）
- 入出力: 鉢の直径（cm）・深さ（cm）・本数を入れると、必要な用土の量（リットル、小数第一位）を返す。
- 実装ファイル: `core/cmd/mods/train/soil_volume.py`
- 関数名: `soil_liters`
- 試験名: `test_soil_volume.py` の「円柱の体積を求め、リットルで返す」

## U4424 週の予定を曜日ごとに並べる
- 根拠（人物番号）: P2815、P2820、P2863、P2866（人物の「週の予定を曜日ごとに並べる」）
- 入出力: 予定の名前と曜日（月〜日）の組を入れると、曜日ごとの予定の一覧を返す。曜日の表記が違う時は拒否する。
- 実装ファイル: `core/cmd/mods/train/week_plan.py`
- 関数名: `plan_by_weekday`
- 試験名: `test_week_plan.py` の「月曜から日曜の順に並べる」

## U4425 ケーキを人数に合わせて切り分ける
- 根拠（人物番号）: P2845、P2854、P2890、P2894（人物の「ケーキを人数に合わせて切り分ける」）
- 入出力: 人数を入れると、一切れごとの角度（度）の一覧を返す。余りは先頭の切れに一度ずつ配る。
- 実装ファイル: `core/cmd/mods/train/cake_slices.py`
- 関数名: `slice_angles`
- 試験名: `test_cake_slices.py` の「角度は整数で、合計が 360 度になる」

## 追補: 資源制約・データ配分・評価の分割（R01〜R11）

> 目的: Issue #166・#158・#164・#145・#154 の要望のうち、既存に無い純粋な関数を追加する。
> 状態: 設計中（各節の実装は作業表の ID で管理する）

### 共通の約束

- 各関数は標準ライブラリだけで書き、外部へ接続しない。型が違えば `TypeError`、値が範囲外なら `ValueError` を出す。
- 操作（op）の登録と画面への配線は、この陣の次の単位で行う。

### 17.1 資源交換契約の検査（R01・#166）

- 関数: `check_resource_contract(max_time_s: float, max_ram_gb: float, max_vram_gb: float, target_accuracy: float) -> list[str]`。
- 規則: 時間・メモリは 0 より大きいこと。`target_accuracy` は 0〜1。問題の説明文の一覧を返す（問題が無ければ空）。

### 17.2 ハードウェア区分（R02・#158）

- 関数: `classify_hardware(vram_gb: float, ram_gb: float, has_gpu: bool) -> str`。
- 区分: `storage_only`（GPU も RAM も 4 GB 未満）、`low_ram`（RAM 8 GB 未満）、`gaming`（VRAM 8〜24 GB）、`workstation`（VRAM 24 GB 超）、`cpu_only`（GPU 無し）。判定の優先順位は `storage_only`→`cpu_only`→`low_ram`→`workstation`→`gaming`。

### 17.3 プリセット推薦（R03・#164）

- 関数: `recommend_preset(tier: str, goal: str) -> str`。`tier` は 17.2 の区分、`goal` は `chat`・`translate`・`proofread`・`classify` のいずれか。
- 規則: 区分ごとに小さいモデルのプリセット名を返す（例: `cpu_only` と `storage_only` は `ngram`、`gaming` は `small_transformer`）。未知の区分・目的は `ValueError`。

### 17.4 再計算か保存かの選択（R04・#169）

- 関数: `choose_storage_strategy(size_bytes: int, recompute_s: float, load_s_per_gb: float) -> str`。
- 規則: 読込時間（`size_bytes / 1e9 * load_s_per_gb`）が再計算時間より短ければ `store`、そうでなければ `recompute`。同じ時間なら `store`。

### 17.5 学習データの汚染検査（R05・#145）

- 関数: `find_eval_overlap(train_lines: list[str], eval_lines: list[str]) -> list[int]`。評価データの行番号（0 始まり）のうち、学習データに同じ行（前後の空白を除いて比べる）があるものを返す。

### 17.6 データ配分（R06・#145）

- 関数: `plan_data_mix(weights: dict[str, float], total: int) -> dict[str, int]`。重みに比例して件数を配り、合計が `total` になるよう最大剰余法で調整する。重みの合計が 0 なら `ValueError`。

### 17.7 推論時の打ち切り（R07・#154）

- 関数: `should_stop_inference(tokens_used: int, budget: int, confidence: float, threshold: float) -> bool`。予算に達したら `True`。予算内でも `confidence >= threshold` なら `True`。
- 不正: `budget` が 1 未満、`confidence` と `threshold` が 0〜1 の外なら `ValueError`。

### 17.8 資源計画の要約（R08・#158）

- 関数: `summarize_resource_plan(tier: str, preset: str, contract_problems: list[str]) -> str`。区分・プリセット・契約の問題数を日本語 1 段落にする。問題が無ければ「契約に問題はありません。」。

### 17.9 行の長さによる絞り込み（R09・#145）

- 関数: `filter_lines_by_length(lines: list[str], min_chars: int, max_chars: int) -> list[str]`。文字数が範囲内の行だけを残す。`min_chars > max_chars` や負の値は `ValueError`。

### 17.10 固定シードの評価分割（R10）

- 関数: `split_eval_fixed_seed(lines: list[str], ratio: float, seed: int) -> tuple[list[str], list[str]]`。`ratio` は 0〜1 の評価側の割合。同じ入力と seed なら常に同じ分割。`random.Random(seed)` を使う。

### 17.11 学習の残り時間（R11）

- 関数: `estimate_eta(done_steps: int, total_steps: int, elapsed_s: float) -> float | None`。残り秒数。`done_steps` が 0 なら `None`。`done_steps > total_steps` や負の値は `ValueError`。

### 学習経過の要約（R12）

- 関数: `summarize_loss(values: list[float]) -> dict`。`{"count", "min", "max", "last"}` を返す。空なら `count` が 0 で他は `None`。
- 不正: 数値でない（bool 含む）要素は `TypeError`、`nan` は `ValueError`。

### 保存名の安全検査（R13）

- 関数: `check_output_name(name: str) -> str | None`。問題があれば日本語の説明文、無ければ `None`。
- 規則: 空、120 文字超、`/` `\` `:` `*` `?` `"` `<` `>` `|` を含む、先頭または末尾が `.` または空白、は問題。
- 不正: `str` 以外は `TypeError`。

### 学習結果の比較（R14）

- 関数: `compare_runs(a: dict, b: dict, metric: str, lower_is_better: bool) -> str`。両方に `metric` があれば、良い方を日本語で一文にする。片方でも無ければ `ValueError`。
- 規則: 同じ値なら「差はありません。」。

### 言語コードの検査（R15）

- 関数: `check_lang_code(code: str) -> bool`。`^[a-z]{2,3}(-[A-Za-z0-9]{2,8})?$` に一致すれば `True`。
- 不正: `str` 以外は `TypeError`。

### 17.6 補足: 件数配分の実装先

- 既存の `data_mix.py`（`allocate(total, weights)`）は別の仕様で追跡済みのため、変更しません。
- R06 の `plan_data_mix` は別ファイル `data_mix_plan.py` に実装します（最大剰余法、`Fraction` による厳密計算、同じ剰余は重みの大きい順、名前の昇順）。
