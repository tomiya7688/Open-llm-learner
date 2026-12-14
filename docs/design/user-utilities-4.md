# 関税の計算の確認（U2305）の設計

> 目的: 利用者が入力した課税価格と税率から、関税額と合計、消費税の確認用の額を求める部品を作ります。
> 状態: 実装済み（作業単位 U2305）
> 最終確認日: 2026-12-14

## 要約

- 実装は `core/cmd/mods/train/customs_tools.py`、試験は `core/cmd/mods/train/test_customs_tools.py` です。
- 標準ライブラリだけを使い、計算は `Decimal` で行います。
- 税率は利用者が入力する値です。税率の表は持ちません。
- 関税額と消費税の確認額は、円未満を切り捨てます（`ROUND_DOWN`）。

## 関数

- `customs_duty(taxable_value, duty_rate_percent)`: 課税価格（0 以上）と税率（％、0 以上 100 以下）から、次を返します。
  - `duty`: 関税額（課税価格 × 税率 ÷ 100 の円未満切り捨て）
  - `total`: 課税価格と関税額の合計
  - `display`: 日本語の1行の表示文
- `consumption_tax_on_total(taxable_value, duty, rate_percent)`: 税込み課税価格（課税価格と関税額の合計）に税率を掛けた、消費税の確認用の額を返します。申告の税額そのものではありません。

## 入力の検査

- 課税価格・関税額が負の値の場合は `ValueError` です。
- 税率が 0 未満、または 100 を超える場合は `ValueError` です。
- 数でない値（bool・文字・nan・inf）は `ValueError` です。

## U2317 文字数の制限の確認

- 目的: 文章の各行が一行の文字数の上限以内か、総行数が上限以内かを確かめ、超過した行を利用者に分かる形で示します。
- 実装は `core/cmd/mods/train/line_limit_tools.py`、試験は `core/cmd/mods/train/test_line_limit_tools.py` です。標準ライブラリだけを使います。
- 文字数は `unicodedata.normalize("NFC")` の後の `len` で数えます。結合文字は一字として、全角と半角はどちらも一字として数えます。
- 入力: `check_lines(lines, max_chars, max_lines)` は文字列のリスト（改行で区切った行）と、一行の上限・総行数の上限（どちらも 1 以上の整数）を受けます。`count_chars(text)` は文字列を受けます。
- 出力: `check_lines` は `ok`・`too_long`（`line_no`・`chars`・`over_by` を持つ一覧。`line_no` は 1 始まりです）・`too_many_lines`・`display`（日本語の複数行）を返します。`count_chars` は改行を除いた文字数を返します。空白は数えます。
- 試験の要点: 上限ちょうどは超過にしないこと、超過した行と超過分、総行数の超過、空行を一行として数えること、結合文字と全角・半角の扱い、不正な引数（上限が 1 未満・整数でない、`lines` が文字列など）が `ValueError` になること。

## U2310 記録の定型項目の検査

- 目的: 記録（項目名と値の辞書）が必須項目を満たすか、未知の項目が無いか、記録の列に日付の重複が無いかを確かめます。
- 実装は `core/cmd/mods/train/record_check_tools.py`、試験は `core/cmd/mods/train/test_record_check_tools.py` です。標準ライブラリだけを使います。
- 必須項目の一覧は引数で受け、表は持ちません。

### 入出力

- `check_record(record, required)`: 戻り値は `{"missing", "unknown", "ok", "display"}` です。値が None、空文字、空白だけの必須項目を `missing` に、必須項目に無い項目を `unknown` に入れます。`ok` は両方が空の時に真です。
- `check_records(records, required, date_key="日付")`: 各件の結果を `results` に、同じ日付の記録が二件以上ある日付を `duplicates`（`date` と `indices`）に入れます。日付が空の件は重複の判定から外します。

### 入力の検査

- `required` が空、または項目名として不正な時は `ValueError` です。
- `record` が辞書でない時は `ValueError` です。

### 試験の要点

- 欠けた必須項目、未知の項目、空白だけの値、0 や False は欠けにしないこと。
- 日付の重複（空白の差は同じ日付、`1` と `"1"` は別の日付）。
- 空の `required` と辞書でない `record` が `ValueError` になること。

## U2309 音量の数値の説明

- 目的: デシベル値（dB）を、利用者が渡した帯の表で説明文に直し、二つの値の差を求める部品を作ります。帯の表は持たず、引数で受けます。
- 実装は `core/cmd/mods/train/sound_level_tools.py`、試験は `core/cmd/mods/train/test_sound_level_tools.py` です。標準ライブラリだけを使い、計算は `Decimal` で行います。
- 入力: `describe_level(db, bands)` は、有限の数の `db` と、`[{"max_db": 数値, "label": "説明"}]` の帯の表を受けます。`compare_levels(a, b, bands)` は二つの値と同じ表を受けます。
- 出力: `describe_level` は `db`・`label`・`display`（「値 dB: 説明」）を返します。`compare_levels` は `diff_db`（a - b）と、`a`・`b` のそれぞれの `describe_level` の結果を返します。
- 帯の判定: `db` 以下で最初に当たる帯の説明を使います。どの帯にも当たらない値は最後の帯として扱います。
- 試験の要点: 帯の境界（`max_db` ちょうどは同じ帯）、範囲外の最後の帯、空の表・昇順違い・空の説明の `ValueError`、不正な値（bool・文字・nan・inf）の拒否、差の符号を確かめます。

## U2308 季節の菓子の暦

- 目的: 月ごとの旬の語の一覧を利用者が引数で渡し、日付から季節の語を返す部品を用意します。暦の表はこの部品に持たせません。
- 実装は `core/cmd/mods/train/season_tools.py`、試験は `core/cmd/mods/train/test_season_tools.py` です。標準ライブラリの `datetime` だけを使います。
- 入力: 日付は `YYYY-MM-DD` の文字列、暦は `{"1": ["語", ...], ..., "12": [...]}` の dict です。
- `season_word(date_text, calendar)` は、その月の語の一覧（コピー）と、「、」で続けた `display` を含む `{"month", "words", "display"}` を返します。
- `words_for_range(start, end, calendar)` は、期間内の各月の語を初出の順に重複なしで返します。開始が終了より後なら `ValueError` です。
- 試験の要点: 表示文と語の一覧、返り値が暦のコピーであること、うるう日、年をまたぐ期間の重複除去、初出順、暦に無い月・不正な日付・空の暦・開始が後の期間が `ValueError` になることを確かめます。

## U2312 動物の体重の換算

- 目的: ポンド（lb）・斤・キログラム（kg）を相互に換算し、kg の体重を利用者が渡した帯の表で説明する部品を作ります。帯の表は持たず、引数で受けます。
- 実装は `core/cmd/mods/train/animal_weight_tools.py`、試験は `core/cmd/mods/train/test_animal_weight_tools.py` です。標準ライブラリだけを使い、計算は `Decimal` で行います。換算の基準は 1 lb = 0.45359237 kg、1 斤 = 600 g です。
- 入力: `to_kilograms(value, unit)` と `from_kilograms(value, unit)` は、0 以上の数と単位（`"lb"`・`"kin"`・`"kg"`）を受けます。`weight_band(kg, bands)` は `[{"max_kg": 数値, "label": "説明"}]` の帯の表を昇順で受けます。
- 出力: 換算の結果は小数第3位まで `ROUND_HALF_UP` で丸めた `Decimal` です。`weight_band` は最初に当たる帯の `label` を返します。
- 帯の判定: `max_kg` 以下で最初に当たる帯を使います。どの帯にも当たらない値は最後の帯として扱います。
- 試験の要点: lb・斤の往復、丸め（小数第4位が5の時の切り上げ）、未知の単位・負の値・数でない値の `ValueError`、帯の境界（`max_kg` ちょうどは同じ帯）、範囲外の最後の帯、空の帯・昇順違い・空の説明の `ValueError` を確かめます。

## U2311 コード表記の移調

- 目的: 和音の記号（根音と種類）の構成音を並べ、半音数だけ移調した記号を求める部品を作ります。音名の表は `scale_notes` と同じく嬰記号（#）の表記に統一します。
- 実装は `core/cmd/mods/train/chord_tools.py`、試験は `core/cmd/mods/train/test_chord_tools.py` です。標準ライブラリだけを使います。
- 入力: 根音は `C`・`C#`・`D` ... `B` の音名、種類は `""`（長三和音）・`"m"`（短三和音）・`"7"`（属七）・`"maj7"`（長七）・`"m7"`（短七）の文字列です。フラット表記（`Bb` など）と表に無い値は `ValueError` です。
- `chord_notes(root, quality)` は、構成音の音名を根音から順に並べた一覧を返します。
- `transpose_chord(root, quality, semitones)` は、整数の半音数だけ移調した `{"root", "quality", "display"}` を返します。半音数は 12 で割った余りで扱い、負の数も扱います。`display` は根音と種類を続けた文字列（例: `C#m7`）です。
- 試験の要点: 各種類の構成音、B を越える綴り、移調の往復、±12 や範囲外の半音数、フラット表記・未知の音名や種類・整数でない半音数（bool を含む）が `ValueError` になることを確かめます。

## U2314 粉と水の割合の換算

- 目的: 粉の量を 100％ とした各材料の割合（ベーカーズパーセント）を求め、逆に目標の総量から各材料の量を換算する部品を作ります。
- 実装は `core/cmd/mods/train/baker_ratio_tools.py`、試験は `core/cmd/mods/train/test_baker_ratio_tools.py` です。標準ライブラリだけを使い、計算は `Decimal` で行います。
- 入力: `ratios(flour_g, ingredients)` は正の粉の量（g）と `[{"name", "grams"}]` の材料一覧を受けます。`scale_to_total(percents, total_g)` は `{"粉": 100, "水": 70, ...}` の割合の辞書（粉は必須、割合は正）と正の総量（g）を受けます。
- 出力: `ratios` は `{"flour_percent": 100, "items": [{"name", "percent"}], "display"}` を返します。`scale_to_total` は `{材料名: 量（g）}` の辞書を返します。割合と量は小数第1位まで `ROUND_HALF_UP` で丸めます。
- 試験の要点: 割合の計算と表示文、0.25 の切り上げ、粉の量が 0 以下・材料の量が負・bool や空の材料名などの不正値、総量からの換算の値と合計が総量に近いこと、粉の欠落・割合が 0 以下・総量が 0 以下の `ValueError` を確かめます。

## U2313 板材の取り数の計算

- 目的: 板の長さ・幅と、切り出す部材の長さ・幅、刃の幅（kerf）から、板1枚で取れる個数を求めます。縦横の並べ方の両方を比べ、多い方を選びます。部材ごとの必要数から、必要な板の枚数も概算します。
- 実装は `core/cmd/mods/train/cutting_tools.py`、試験は `core/cmd/mods/train/test_cutting_tools.py` です。標準ライブラリだけを使い、計算は `Decimal` で行います。
- 入力: `cut_yield(board_length, board_width, part_length, part_width, kerf)` は寸法（0 より大きい数）と刃の幅（0 以上）を受けます。`cut_plan(board_length, board_width, parts, kerf)` は `[{"name", "length", "width", "qty"}]` の部材一覧を受けます。
- 出力: `cut_yield` は `{"count", "layout", "remain_length", "remain_width", "display"}` を返します。`layout` は「縦」（部材の長さを板の長さ方向に並べる）か「横」（部材を回す）です。同じ個数の時は「縦」を選びます。`cut_plan` は部材ごとの枚数と合計を返します。
- 概算の扱い: `cut_plan` は部材ごとに板を分け、必要数を最大個数で割って切り上げます。部材をまたいだ余りの配置は最適化しません。表示文にもその旨を入れます。
- 試験の要点: 縦横の選択と同数の時の既定、刃の幅による個数の減少と残りの計算、部材が板より大きい時の個数 0、負・ゼロ・数でない寸法と刃の幅の `ValueError`、計画の枚数の切り上げと合計、数量 0、板より大きい部材に必要数がある時の `ValueError`、概算の表示を確かめます。

## U2316 活字の級数の換算

- 目的: 級（Q）・mm・ポイント（DTP）を相互に換算し、利用者が活字の大きさを読み替えられるようにする部品を作ります。
- 実装は `core/cmd/mods/train/type_size_tools.py`、試験は `core/cmd/mods/train/test_type_size_tools.py` です。標準ライブラリだけを使い、計算は `Decimal` で行います。
- 定数: 1 級 = 0.25 mm、1 ポイント = 0.352778 mm（1/72 インチの定義を小数第6位で丸めた値）です。出典はモジュールの docstring に書きます。
- 入力: `kyu_to_mm(kyu)`・`mm_to_kyu(mm)`・`kyu_to_point(kyu)`・`point_to_kyu(point)` は、正の有限の数（小数可）を受けます。
- 出力: `kyu_to_mm` は `{"mm", "display"}`、`kyu_to_point` は `{"point", "display"}`、`point_to_kyu` と `mm_to_kyu` は `{"kyu", "display"}` を返します。値は小数第2位まで `ROUND_HALF_UP` で丸めます。
- 中間の mm は丸めず、結果だけを丸めます。往復の誤差は 0.01 級の範囲に収まります。
- 試験の要点: 級と mm、級とポイントの往復、既知の値（10 級 = 2.50 mm、10 級 = 7.09 ポイント）、五の切り上げ、定数（1/72 インチとの近さ）、ゼロと負・bool・文字・inf・nan の `ValueError`、表示文を確かめます。

## U2315 電線の太さと許容電流の換算

- 目的: 必要な電流に足りる最も細い電線の太さを、利用者が渡した表から選びます。指定した太さで足りるかも確かめます。表は持たず、許容電流は利用者が入力する参照値です。
- 実装は `core/cmd/mods/train/cable_tools.py`、試験は `core/cmd/mods/train/test_cable_tools.py` です。標準ライブラリだけを使い、計算は `Decimal` で行います。
- 入力: 表は `[{"size_mm2": 数値, "ampacity": 数値}]` の一覧です。並びは昇順でなくてもよく、内部で太さの昇順に並べ直します。
- `choose_cable(required_amps, table)` は、許容電流が必要な電流以上で最も細い太さを `{"size_mm2", "ampacity", "display"}` で返します。どの太さも足りない時は「足りません」と明記した `ValueError` です。
- `check_cable(size_mm2, required_amps, table)` は、指定した太さで足りるかを `{"ok", "ampacity", "display"}` で返します。表に無い太さは `ValueError` です。
- 表示文には「必ず規格の表で確認してください」を入れます。電気工事の判断は利用者の責任です。
- 試験の要点: 最小の選択、許容電流が必要電流と同じ時、足りない時の `ValueError`、表の順不同、必要電流・太さ・許容電流の負やゼロ、空の表、表に無い太さ、表示文の確認の文言を確かめます。

## U2319 時給・残業代の計算

- 目的: 時給と割増の対象時間から残業代の通常分・割増分・合計を求め、月給と所定労働時間から時給を求めます。割増率は利用者が入力し、法定の率は持ちません。
- 実装は `core/cmd/mods/train/wage_tools.py`、試験は `core/cmd/mods/train/test_wage_tools.py` です。標準ライブラリだけを使い、計算は `Decimal` で行います。
- 入力: `overtime_pay(hourly_wage, hours, premium_percent)` は時給（円、0 以上）、割増の対象時間（0 以上）、割増率（％、0 以上 200 以下）を受けます。`hourly_from_monthly(monthly_pay, monthly_hours)` は月給（円、0 以上）と月の所定労働時間（0 より大きい）を受けます。
- 出力: `overtime_pay` は `{"base", "premium", "total", "display"}` を返します。金額は円の整数で、通常分・割増分は円未満を `ROUND_DOWN` で切り捨て、合計は両者の和です。`hourly_from_monthly` は時給（円、切り捨て）を返します。
- 表示文: 割増率は利用者の入力値であること、最新の基準は労働基準の案内で確認することを必ず入れます。
- 試験の要点: 割増分の計算、端数の時間を含む計算、円未満の切り捨てと合計が内訳の和と一致すること、0 時間と 0％、割増率 200％ の上限と 201 の `ValueError`、負の値・bool・nan の `ValueError`、表示文の注意書き、月給からの時給（既知の値と切り捨て）、所定時間 0 と負の値の `ValueError` を確かめます。

## U2318 一般換算（比重・番手・面積）

- 目的: 比重による体積と質量の換算、糸の番手（デニール・テックス・英式綿番手）の換算、面積の単位の換算を行う部品を作ります。換算係数と基準の値は利用者が引数で渡し、表は持ちません。
- 実装は `core/cmd/mods/train/general_conversion_tools.py`、試験は `core/cmd/mods/train/test_general_conversion_tools.py` です。標準ライブラリだけを使い、計算は `Decimal` で行います。
- 入力: `density_to_mass(volume_l, specific_gravity)` と `mass_to_volume(mass_kg, specific_gravity)` は、正の数の体積（L）・質量（kg）と比重（水を 1 とする）を受けます。`denier_to_tex(denier)` と `tex_to_denier(tex)` は正の数を受けます。`cotton_count_to_tex(count)` は英式綿番手（Ne）を受けます。`area_convert(value, from_unit, to_unit, factors)` は、`{"単位名": 1 単位あたりの m² の数値}` の辞書を受けます。
- 出力: 質量と体積は小数第2位まで `ROUND_HALF_UP` で丸めた `{"kg", "display"}` または `{"l", "display"}` を返します。番手の換算は、1 デニール = 1/9 テックス、1 Ne = 590.5 / Ne テックスという定数で行います。`area_convert` は丸めない `Decimal` を返します。
- 試験の要点: 比重による往復、小数第2位の五の切り上げ、デニールとテックスの往復、綿番手の換算、面積の単位の往復と係数の差し替え、負・ゼロ・数でない値・bool・inf・nan の `ValueError`、辞書に無い単位や空の係数の `ValueError` を確かめます。
