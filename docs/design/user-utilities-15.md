# 利用者の補助機能（第十五陣）: 服薬・記録・日程などの候補

> 目的: 想定する利用者 P2601〜P2700（第二十六回）の「足りない要素」に挙がった機能のうち、まだ実装が無いものを 25 件の候補として設計する。外部へ通信せず、手元で動く純粋な関数にする。
> 状態: 設計中
> 最終確認日: 2026-12-16

## 要約

- 25 件（U4201〜U4225）は、各節に人物番号を一つ以上の根拠として書きました。根拠の人物は [想定する利用者 P2601〜P2700（第二十六回）](user-personas-26.md) の番号です。
- 実装は `core/cmd/mods/train/` に新しいファイルを一つずつ足す形にします。既存の関数は変えません。画面（gui/learn）への入口は後の作業で足します。
- 既存の実装（core/cmd/mods/train の既存ファイルと gui）を grep で確かめ、既に実装済みのものは選んでいません。

## 全体の方針

- 入力は辞書のリストや文字列だけにし、日付は `YYYY-MM-DD` の文字列で受け取る。現在の日付を関数の中で取らず、引数で渡す（試験を固定するため）。
- 外部への通信と、個人情報の保存はしない。結果は表示用の文字列か辞書で返し、保存は呼び出し側が決める。
- 健康に関わる機能（服薬・血圧）は、判断を出さず、記録と平均・一覧の表示だけにする。医療の助言は含めない。

## U4201 服薬の飲み忘れの確認

- 根拠: P2623、P2624、P2645、P2670（人物の「薬の飲み忘れを確かめる」）
- 入出力: 服薬の時刻の一覧と、飲んだ時刻の一覧を入れると、飲み忘れの時刻の一覧を返す。
- 実装: `core/cmd/mods/train/medication_log.py` に `missed_doses(schedule, taken, today)` を置く。
- 試験: `test_medication_log.py` の「飲み忘れの時刻だけを返す」。

## U4202 血圧・体温の平均と範囲

- 根拠: P2603、P2627、P2648、P2681（人物の「血圧と体温の平均を見る」）
- 入出力: 日付と数値の組を入れると、項目ごとの平均・最高・最低を返す。
- 実装: `core/cmd/mods/train/vital_log.py` に `vital_summary(rows)` を置く。
- 試験: `test_vital_log.py` の「平均・最高・最低を小数第一位で返す」。

## U4203 持ち物の確認表

- 根拠: P2601、P2611、P2649、P2671（人物の「持ち物の確認表を作る」）
- 入出力: 項目の一覧とチェック済みの一覧を入れると、残りの項目を返す。
- 実装: `core/cmd/mods/train/checklist.py` に `unchecked_items(items, checked)` を置く。
- 試験: `test_checklist.py` の「未チェックの項目だけを順に返す」。

## U4204 年賀状・喪中の宛名一覧

- 根拠: P2621、P2625、P2659、P2683、P2691（人物の「年賀状の宛名の一覧を作る」）
- 入出力: 名簿の行と季節を入れると、出す人の一覧を返す。
- 実装: `core/cmd/mods/train/nengajo_list.py` に `nengajo_list(people, season)` を置く。
- 試験: `test_nengajo_list.py` の「喪中の人を除き、宛名の順に並べる」。

## U4205 封筒の宛名の書式

- 根拠: P2618、P2652、P2686（人物の「封筒の宛名を整える」）
- 入出力: 氏名・郵便番号・住所を入れると、封筒の行の配列を返す。
- 実装: `core/cmd/mods/train/envelope_address.py` に `envelope_lines(name, postal, address)` を置く。
- 試験: `test_envelope_address.py` の「郵便番号を三桁のハイフンで整える」。

## U4206 二地点の距離

- 根拠: P2608、P2612、P2646、P2677（人物の「二つの場所の距離を知る」）
- 入出力: 二つの緯度経度を入れると、km の小数を返す。
- 実装: `core/cmd/mods/train/distance_calc.py` に `haversine_km(a, b)` を置く。
- 試験: `test_distance_calc.py` の「既知の二地点の距離が誤差の範囲に入る」。

## U4207 水やり・肥料の次の日

- 根拠: P2610、P2642、P2661、P2676、P2699（人物の「水やりと肥料の日を決める」）
- 入出力: 最後の日付と間隔の日数を入れると、次の日付を返す。
- 実装: `core/cmd/mods/train/watering_log.py` に `next_watering(last, interval_days)` を置く。
- 試験: `test_watering_log.py` の「うるう年をまたぐ日付を正しく返す」。

## U4208 回覧板の回し順

- 根拠: P2629、P2632、P2673（人物の「回覧板の回し順を決める」）
- 入出力: 名前の一覧と開始の人を入れると、回す順の一覧を返す。
- 実装: `core/cmd/mods/train/circulation_order.py` に `circulation_plan(members, start)` を置く。
- 試験: `test_circulation_order.py` の「全員が一回ずつ回り、開始の人から始まる」。

## U4209 賞味期限の確認

- 根拠: P2628、P2658、P2672（人物の「期限が近い食品を確かめる」）
- 入出力: 品名と期限の組を入れると、期限切れと近いものを返す。
- 実装: `core/cmd/mods/train/expiry_check.py` に `expiring_items(items, today, within_days)` を置く。
- 試験: `test_expiry_check.py` の「期限切れと期限が近いものを分けて返す」。

## U4210 寄付・会費の名前ごとの合計

- 根拠: P2619、P2633、P2664、P2693、P2700（人物の「寄付と会費の合計を出す」）
- 入出力: 名前と金額の組を入れると、名前ごとの合計を返す。
- 実装: `core/cmd/mods/train/donation_log.py` に `donation_totals(rows)` を置く。
- 試験: `test_donation_log.py` の「同じ名前の金額を合計し、名前の順に返す」。

## U4211 練習の連続日数

- 根拠: P2607、P2622、P2640、P2651（人物の「練習の連続日数を数える」）
- 入出力: 練習した日付の一覧を入れると、今日までの連続日数を返す。
- 実装: `core/cmd/mods/train/practice_streak.py` に `practice_streak(dates, today)` を置く。
- 試験: `test_practice_streak.py` の「途切れた日の後は数え直す」。

## U4212 通院の予定の一覧

- 根拠: P2630、P2662、P2697（人物の「通院の日を並べる」）
- 入出力: 最初の日付と間隔の週数を入れると、予定の日付の一覧を返す。
- 実装: `core/cmd/mods/train/clinic_schedule.py` に `clinic_visits(start, interval_weeks, count)` を置く。
- 試験: `test_clinic_schedule.py` の「間隔どおりの日付を返す」。

## U4213 検針の使用量

- 根拠: P2609、P2641、P2653、P2679、P2689（人物の「検針の使用量を計算する」）
- 入出力: 日付と数値の組を入れると、期間ごとの使用量を返す。
- 実装: `core/cmd/mods/train/meter_read_log.py` に `usage_between(readings)` を置く。
- 試験: `test_meter_read_log.py` の「前回との差を使用量にし、数値の巻き戻りを見つける」。

## U4214 名札の並び

- 根拠: P2639、P2669、P2688（人物の「名札の一覧を印刷用に並べる」）
- 入出力: 名前の一覧と一枚の枚数を入れると、ページごとの並びを返す。
- 実装: `core/cmd/mods/train/name_label_sheet.py` に `label_sheet(names, per_page)` を置く。
- 試験: `test_name_label_sheet.py` の「ページ分けと空欄の埋め方を検査する」。

## U4215 申込書の空欄確認

- 根拠: P2636、P2666、P2690（人物の「申込書の書き忘れを確かめる」）
- 入出力: 項目と値の組と必須の項目を入れると、空欄の項目名を返す。
- 実装: `core/cmd/mods/train/form_check.py` に `missing_fields(form, required)` を置く。
- 試験: `test_form_check.py` の「空欄の項目名を記入順に返す」。

## U4216 収穫の作物別合計

- 根拠: P2614、P2647、P2687（人物の「収穫の量を作物ごとに出す」）
- 入出力: 作物と量と日付を入れると、作物ごとの合計と回数を返す。
- 実装: `core/cmd/mods/train/harvest_log.py` に `harvest_by_crop(rows)` を置く。
- 試験: `test_harvest_log.py` の「作物ごとの量と回数を返す」。

## U4217 原稿用紙の字数

- 根拠: P2617、P2626、P2650、P2668（人物の「原稿の字数を数え、枚数を出す」）
- 入出力: 本文と一行の字数と一枚の行数を入れると、字数と枚数を返す。
- 実装: `core/cmd/mods/train/manuscript_count.py` に `manuscript_pages(text, per_line, per_page)` を置く。
- 試験: `test_manuscript_count.py` の「改行と段落の字数を数え、枚数を返す」。

## U4218 祭礼の日程表

- 根拠: P2638、P2656（人物の「祭礼の日程を並べる」）
- 入出力: 年と行事の日付の一覧を入れると、日程表の行を返す。
- 実装: `core/cmd/mods/train/festival_schedule.py` に `festival_days(year, events)` を置く。
- 試験: `test_festival_schedule.py` の「日付順に並べ、曜日を付ける」。

## U4219 会議の決定事項の抜き出し

- 根拠: P2604、P2682、P2694、P2695（人物の「会議の決定事項を抜き出す」）
- 入出力: メモの行の配列と目印の語を入れると、決定の行を返す。
- 実装: `core/cmd/mods/train/decision_extract.py` に `extract_decisions(lines, markers)` を置く。
- 試験: `test_decision_extract.py` の「決定の語を含む行だけを返す」。

## U4220 ペットの体重の増減

- 根拠: P2606、P2634、P2665、P2674（人物の「ペットの体重の変化を見る」）
- 入出力: 日付と体重の組を入れると、前回との増減の行を返す。
- 実装: `core/cmd/mods/train/pet_weight_trend.py` に `weight_trend(rows)` を置く。
- 試験: `test_pet_weight_trend.py` の「前回との差の符号を付けて返す」。

## U4221 作業日報の日ごとの合計

- 根拠: P2602、P2620、P2631、P2654、P2667、P2684（人物の「作業時間を日ごとに集計する」）
- 入出力: 日付と時間の組を入れると、日ごとの合計を返す。
- 実装: `core/cmd/mods/train/daily_report.py` に `daily_totals(rows)` を置く。
- 試験: `test_daily_report.py` の「日付ごとの時間を合計し、日付順に返す」。

## U4222 献立の栄養の目安

- 根拠: P2637、P2657、P2680、P2685（人物の「献立の栄養の目安を出す」）
- 入出力: 食材と量の組と食品の表を入れると、エネルギーの目安と警告を返す。
- 実装: `core/cmd/mods/train/menu_nutrition.py` に `menu_energy(items, table)` を置く。
- 試験: `test_menu_nutrition.py` の「表にない食品は警告として返す」。

## U4223 給食の数の集計

- 根拠: P2605（人物の「給食の数を数える」）
- 入出力: 日ごとの人数と欠席の一覧を入れると、給食の数を返す。
- 実装: `core/cmd/mods/train/lunch_count.py` に `lunch_count(days, absences)` を置く。
- 試験: `test_lunch_count.py` の「欠席を引いた人数を日ごとに返す」。

## U4224 近い誕生日の一覧

- 根拠: P2616、P2644、P2678、P2696（人物の「近い誕生日を知らせる」）
- 入出力: 名前と誕生日の組と今日の日付を入れると、近い順の一覧を返す。
- 実装: `core/cmd/mods/train/birthday_list.py` に `upcoming_birthdays(people, today, within_days)` を置く。
- 試験: `test_birthday_list.py` の「今日からの日数の近い順に返す」。

## U4225 班分けの表

- 根拠: P2615、P2655、P2660、P2698（人物の「班分けの表を作る」）
- 入出力: 名前の一覧と班の人数と乱数の種を入れると、班の一覧を返す。
- 実装: `core/cmd/mods/train/group_split.py` に `split_groups(names, size, seed)` を置く。
- 試験: `test_group_split.py` の「全員が一つの班に入り、班の人数の差が一以下になる」。

