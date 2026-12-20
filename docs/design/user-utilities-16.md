# 利用者の補助機能（第十六陣）: 在庫・通帳・予約などの候補

> 目的: 想定する利用者 P2701〜P2800（第二十七回）の「足りない要素」に挙がった機能のうち、まだ実装が無いものを 25 件の候補として設計する。外部へ通信せず、手元で動く純粋な関数にする。
> 状態: 設計中
> 最終確認日: 2026-12-16

## 要約

- 25 件（U4301〜U4325）は、各節に人物番号を一つ以上の根拠として書きました。根拠の人物は [想定する利用者 P2701〜P2800（第二十七回）](user-personas-27.md) の番号です。
- 実装は `core/cmd/mods/train/` に新しいファイルを一つずつ足す形にします。既存の関数は変えません。画面（gui/learn）への入口は後の作業で足します。
- 既存の実装（core/cmd/mods/train の既存ファイルと関数名）を grep で確かめ、同じファイル名・同じ関数名が既にあるものは選んでいません。

## 全体の方針

- 入力は辞書のリストや文字列だけにし、日付は `YYYY-MM-DD` の文字列で受け取る。現在の日付を関数の中で取らず、引数で渡す（試験を固定するため）。
- 外部への通信と、個人情報の保存はしない。結果は表示用の文字列か辞書で返し、保存は呼び出し側が決める。
- 健康に関わる機能（薬の在庫）は、判断を出さず、在庫と日数の計算だけにする。医療の助言は含めない。

## U4301 薬の在庫の残り日数
- 根拠: P2737、P2743、P2760、P2772、P2800（人物の「薬の残りの日数を知る」）
- 入出力: 在庫の数と一日に使う量を入れると、在庫が足りる日数を切り捨てて返す。
- 実装: `core/cmd/mods/train/medicine_stock.py` に `stock_days_left` を置く。
- 試験: `test_medicine_stock.py` の「在庫が足りる日数を切り捨てて返す」。

## U4302 電気・ガス・水道の前月との差
- 根拠: P2736、P2745、P2757、P2784、P2792（人物の「検針の前月との差を見る」）
- 入出力: 今月と前月の金額を入れると、差と増減の割合（小数第一位）を返す。
- 実装: `core/cmd/mods/train/utility_compare.py` に `compare_months` を置く。
- 試験: `test_utility_compare.py` の「前月との差と割合を小数第一位で返す」。

## U4303 通帳の入出金の月別合計
- 根拠: P2702、P2705、P2750、P2761、P2765、P2798（人物の「入出金を月ごとに集計する」）
- 入出力: 日付と金額の一覧を入れると、月ごとの入金と出金の合計を分けて返す。
- 実装: `core/cmd/mods/train/ledger_month.py` に `monthly_totals` を置く。
- 試験: `test_ledger_month.py` の「月ごとの入金と出金を分けて返す」。

## U4304 献立の材料の買い物リスト
- 根拠: P2726、P2731、P2751、P2777（人物の「献立の材料を一覧にする」）
- 入出力: 献立ごとの材料と量を入れると、同じ材料の量を足して名前順の一覧にする。
- 実装: `core/cmd/mods/train/shopping_merge.py` に `merge_shopping` を置く。
- 試験: `test_shopping_merge.py` の「同じ材料の量を足して名前順に返す」。

## U4305 予約の重なりの確認
- 根拠: P2730、P2732、P2754、P2779、P2796（人物の「予約の重なりを確かめる」）
- 入出力: 施設ごとの予約の時刻（HH:MM）を入れると、時間の重なる予約の組だけを返す。
- 実装: `core/cmd/mods/train/booking_overlap.py` に `find_overlaps` を置く。
- 試験: `test_booking_overlap.py` の「時間の重なる予約の組だけを返す」。

## U4306 行事の出欠の未回答
- 根拠: P2708、P2720、P2762、P2794（人物の「出欠の未回答を確かめる」）
- 入出力: 名簿と回答者の一覧を入れると、未回答の名前だけを名簿の順に返す。
- 実装: `core/cmd/mods/train/rsvp_pending.py` に `pending_rsvp` を置く。
- 試験: `test_rsvp_pending.py` の「未回答の名前だけを名簿の順に返す」。

## U4307 生まれた日からの学年
- 根拠: P2711、P2722、P2799（人物の「生まれた日から学年を知る」）
- 入出力: 生年月日と基準の日付（YYYY-MM-DD）を入れると、四月二日を境にした学年を返す。
- 実装: `core/cmd/mods/train/school_grade.py` に `school_grade` を置く。
- 試験: `test_school_grade.py` の「四月一日と四月二日の生まれで学年の境目を返す」。

## U4308 写真の撮影日順
- 根拠: P2711、P2728、P2748、P2764、P2778（人物の「写真を撮影日の順に並べる」）
- 入出力: 写真の名前と撮影日の組を入れると、撮影日の順に並べ、同じ日付は名前順にして返す。
- 実装: `core/cmd/mods/train/photo_order.py` に `order_by_date` を置く。
- 試験: `test_photo_order.py` の「同じ日付は名前順にして返す」。

## U4309 法事の日取り
- 根拠: P2716、P2735、P2768、P2783、P2794（人物の「法事の年の日取りを出す」）
- 入出力: 亡くなった日と年数を入れると、その年数後の同じ月日を返す（二月二十九日は二月二十八日）。
- 実装: `core/cmd/mods/train/memorial_date.py` に `next_memorial` を置く。
- 試験: `test_memorial_date.py` の「年数の後の同じ月日を返し、二月二十九日は二月二十八日にする」。

## U4310 介護の記録の日別集計
- 根拠: P2727、P2780（人物の「介護の記録を日ごとに数える」）
- 入出力: 日付と項目の記録の一覧を入れると、日ごとに項目の回数を数えて返す。
- 実装: `core/cmd/mods/train/care_note.py` に `care_summary` を置く。
- 試験: `test_care_note.py` の「日ごとに項目の回数を数えて返す」。

## U4311 作業の工程の順序
- 根拠: P2706、P2723、P2749、P2753、P2797（人物の「作業の順番を前後の関係から並べる」）
- 入出力: 作業と前後の関係を入れると、関係を満たす順番を返す。循環があれば例外にする。
- 実装: `core/cmd/mods/train/step_order.py` に `order_steps` を置く。
- 試験: `test_step_order.py` の「前後の関係を満たす順を返し、循環があれば例外にする」。

## U4312 材料の歩留まりと必要量
- 根拠: P2703、P2718、P2739、P2755、P2766、P2776、P2785（人物の「歩留まりから必要な材料の量を出す」）
- 入出力: 目標の量と歩留まり（0 より大きく 1 以下）を入れると、必要な材料の量を切り上げて返す。
- 実装: `core/cmd/mods/train/yield_calc.py` に `required_input` を置く。
- 試験: `test_yield_calc.py` の「歩留まりが範囲外なら例外にし、切り上げて返す」。

## U4313 布の必要量
- 根拠: P2724、P2769、P2786、P2789（人物の「布の必要な長さを出す」）
- 入出力: 布の幅と作る物の寸法と枚数を入れると、必要な布の長さと切り取る枚数を返す。
- 実装: `core/cmd/mods/train/fabric_cut.py` に `fabric_needed` を置く。
- 試験: `test_fabric_cut.py` の「幅に合わせて切り取る枚数と長さを返す」。

## U4314 当番の回し順
- 根拠: P2733、P2734、P2770、P2771（人物の「当番の順番を決める」）
- 入出力: 名簿と開始の番号を入れると、開始から一周する回し順を返す。
- 実装: `core/cmd/mods/train/duty_rotation.py` に `rotation_order` を置く。
- 試験: `test_duty_rotation.py` の「名簿の順に開始から一周する順を返す」。

## U4315 回覧の既読確認
- 根拠: P2725、P2775（人物の「回覧を読んでいない人を確かめる」）
- 入出力: 名簿と既読の名前を入れると、未読の名前だけを名簿の順に返す。
- 実装: `core/cmd/mods/train/circular_read.py` に `unread_members` を置く。
- 試験: `test_circular_read.py` の「未読の名前だけを名簿の順に返す」。

## U4316 郵便番号の整形
- 根拠: P2715、P2744、P2796（人物の「郵便番号の書式を整える」）
- 入出力: 郵便番号の文字列を入れると、数字七桁の「123-4567」の形に整えて返す。
- 実装: `core/cmd/mods/train/postal_format.py` に `format_postal` を置く。
- 試験: `test_postal_format.py` の「数字七桁以外は例外にする」。

## U4317 会費の未払い一覧
- 根拠: P2719、P2740、P2758、P2791（人物の「会費の未払いを一覧にする」）
- 入出力: 会員と納入済みの一覧を入れると、未納の会員だけを名前順に返す。
- 実装: `core/cmd/mods/train/dues_unpaid.py` に `unpaid_dues` を置く。
- 試験: `test_dues_unpaid.py` の「未納の会員だけを名前順に返す」。

## U4318 道具の貸出と返却期限
- 根拠: P2759、P2767（人物の「貸した物の返却期限を確かめる」）
- 入出力: 貸出の日付と期限の日数と基準の日付を入れると、期限を過ぎた貸出だけを返す。
- 実装: `core/cmd/mods/train/loan_return.py` に `overdue_loans` を置く。
- 試験: `test_loan_return.py` の「期限を過ぎた貸出だけを返す」。

## U4319 総当たり戦の勝敗表
- 根拠: P2710、P2722、P2799（人物の「総当たり戦の勝敗を表にする」）
- 入出力: 対戦の結果を入れると、勝ち点の高い順に並べた勝敗の表を返す。
- 実装: `core/cmd/mods/train/round_robin.py` に `round_robin_table` を置く。
- 試験: `test_round_robin.py` の「勝ち点の高い順に並べて返す」。

## U4320 漢字の画数の合計
- 根拠: P2709、P2795（人物の「漢字の画数を数える」）
- 入出力: 文字の列と画数の表を入れると、画数の合計を返す。表にない文字は例外にする。
- 実装: `core/cmd/mods/train/kanji_strokes.py` に `total_strokes` を置く。
- 試験: `test_kanji_strokes.py` の「表にない文字は例外にする」。

## U4321 俳句の音数の確認
- 根拠: P2714、P2717、P2781（人物の「俳句の音数が五七五かを確かめる」）
- 入出力: 三句の仮名を入れると、各句の音数と五七五かの判定を返す。拗音と促音は一音と数える。
- 実装: `core/cmd/mods/train/haiku_count.py` に `check_575` を置く。
- 試験: `test_haiku_count.py` の「拗音と促音を一音と数える」。

## U4322 点数の平均と分布
- 根拠: P2712、P2729、P2782、P2788、P2790（人物の「点数の平均と分布を見る」）
- 入出力: 点数の一覧を入れると、平均（小数第一位）と最高・最低と区分ごとの人数を返す。
- 実装: `core/cmd/mods/train/score_stats.py` に `score_summary` を置く。
- 試験: `test_score_stats.py` の「空の一覧は例外にし、平均と分布を返す」。

## U4323 希釈の計算
- 根拠: P2713、P2746、P2773、P2787（人物の「薄める液の量を計算する」）
- 入出力: 原液の濃度と目標の濃度と全体の量を入れると、原液の量と水の量を返す。
- 実装: `core/cmd/mods/train/dilution_calc.py` に `dilution_amount` を置く。
- 試験: `test_dilution_calc.py` の「目標の濃度が元の濃度を超えたら例外にする」。

## U4324 荷物の重量と積載
- 根拠: P2701、P2721、P2747、P2763、P2793（人物の「荷物の重さの合計と積み込みを確かめる」）
- 入出力: 荷物の重さの一覧と上限を入れると、合計と上限内に積める荷物を先頭から返す。
- 実装: `core/cmd/mods/train/load_sum.py` に `load_plan` を置く。
- 試験: `test_load_sum.py` の「上限を超えない範囲で先頭から積む」。

## U4325 乗り継ぎの待ち時間
- 根拠: P2707、P2756、P2774（人物の「乗り換えの待ち時間を出す」）
- 入出力: 到着と出発の時刻（HH:MM）を入れると、待ち時間の分を返す。日をまたぐ時刻は翌日として計算する。
- 実装: `core/cmd/mods/train/transfer_wait.py` に `transfer_wait` を置く。
- 試験: `test_transfer_wait.py` の「日をまたぐ時刻は翌日として計算する」。

## 追補 第二陣: 画像名・検索語・退避・規則表・文字化け・生成文の長さ・保持方針・校正の優先順位

> 目的: 利用者の要望のうち、まだ候補に無いものを純粋な関数と操作として実装し、学習画面・補助機能画面から使えるようにする。
> 状態: 設計中（各節の実装は作業表の ID で管理する）

### 共通の約束

- 各関数は標準ライブラリだけで書き、外部へ接続しない。入力が不正なら `ValueError` を出す。
- 操作（op）は `assist_ops9.py` の形式に合わせ、学習画面の許可リスト（LEARN_OPS）に登録する。
- 試験は `test_<名前>.py` で、正常系・境界値・不正入力を含める。

### 画像生成の出力ファイル名の重複回避（N03）

- 関数: `dedupe_image_filename(existing: list[str], base: str, ext: str) -> str`
- 規則: `base.ext` が空いていればそれを返す。塞がっていれば `base-2.ext`, `base-3.ext` の順に最初の空き名を返す。
- 不正: `base` が空、または `/` `\` を含む場合は `ValueError`。`ext` は `.` で始まる英数字だけ許す。

### 検索語の重複除去（S02）

- 関数: `dedupe_search_terms(terms: list[str]) -> list[str]`
- 規則: 各語を S01 の `normalize_term` で正規化し、初出の順序を保って重複を除く。空になる語は除く。
- 不正: 入力が文字列の列でない場合は `TypeError`。

### 退避計画の読取り操作と画面表示（K01）

- 操作: `utility_evacuation_plan_op(params)`。引数は E07 の `plan_evacuation` と同じ項目。退避対象の一覧と合計バイト数を返す。
- 画面: 学習画面の退避欄に、件数と合計バイト数を表示する。表示用の文字列は純粋な関数で作る。

### 規則表の検査操作と画面（X03）

- 関数: `check_rule_rows(rows: list[dict]) -> list[str]`。問題のある行の説明文の一覧を返す（問題が無ければ空）。
- 操作: `utility_rule_table_check_op(params)`。画面に検査結果を一覧で出す。

### 学習データの文字化け検査（Q101）

- 関数: `find_bad_text(lines: list[str]) -> list[dict]`。各要素は `{"line": 行番号, "reason": 理由}`。
- 規則: 制御文字（タブ・改行・復帰を除く U+0000〜U+001F と U+007F）、置換文字 U+FFFD を検出する。

### 生成文の長さの分布（Q102）

- 関数: `length_histogram(texts: list[str], bin_size: int) -> dict`。キーは区間の下限、値は件数。
- 不正: `bin_size` が 1 未満なら `ValueError`。

### チェックポイントの保持方針（Q103）

- 関数: `plan_checkpoint_keep(sizes: dict[str, int], max_count: int, max_bytes: int) -> dict`。新しいものから残し、`keep` と `delete` の一覧を返す。
- 不正: 上限が 0 未満なら `ValueError`。

### 校正ルールの優先順位（Q104）

- 関数: `resolve_proofread_rules(matches: list[dict]) -> list[dict]`。各要素は `{"start", "end", "priority", "rule"}`。重なるものは優先度の高い方を残し、同じ優先度なら先に書かれた方を残す。
- 不正: `start` が `end` より大きい要素は `ValueError`。

## 16.9 第三陣: 容量の制約がある利用者の補助（Q105〜Q110）

> 目的: 記憶領域や保存容量に余裕が少ない利用者が、学習結果の保存と点検を自分で行えるようにする。すべて純粋な関数で、外部へ接続しない。

### チェックポイントの一覧（容量順）（Q105）

- 関数: `list_checkpoints_by_size(sizes: dict[str, int]) -> list[tuple[str, int]]`。大きいものから並べ、同じ大きさは名前の昇順。
- 不正: 値が 0 未満または int でなければ `ValueError`。

### 保存先の空き容量の警告（Q106）

- 関数: `storage_space_warning(free_bytes: int, needed_bytes: int, margin: float = 0.1) -> str | None`。`free_bytes < needed_bytes * (1 + margin)` なら日本語の警告文、足りていれば `None`。
- 不正: 値が 0 未満、`margin` が 0 未満なら `ValueError`。

### 保持方針の説明文（Q107）

- 関数: `explain_keep_plan(plan: dict) -> str`。`plan_checkpoint_keep` の結果（keep・delete）を、残す件数と消す件数を含む日本語 1 段落にする。
- 不正: `keep` または `delete` の欠落は `ValueError`。

### 学習結果の点検レポート（Q108）

- 関数: `build_check_report(bad_text: list[dict], length_hist: dict) -> str`。Q101 の文字化け検査の結果と、Q102 の長さの分布を、見出し付きの日本語の一覧にまとめる。
- 不正: 型が違えば `TypeError`。

### 規則表の並び替え（Q109）

- 関数: `sort_rule_rows(rows: list[dict], key: str) -> list[dict]`。`key` は `rule_kind` または `target` のみ。同じ値の中では入力の順を保つ。
- 不正: 許されない `key` は `ValueError`。

### 文字化けの修復の選択（Q110）

- 関数: `repair_bad_text(lines: list[str], mode: str) -> list[str]`。`mode` は `remove`（制御文字と U+FFFD を取り除く）か `replace`（U+FFFD を `?` に置き換え、制御文字は取り除く）。
- 不正: `mode` が二つ以外なら `ValueError`。
