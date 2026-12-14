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

## U2320 縮尺と印画紙の寸法の換算

- 目的: 縮尺 1:n の分母 n を使って、図上の長さ（mm）と実長（m）を換算し、写真の寸法が印画紙に収まるかを確かめる部品を作ります。印画紙の寸法は利用者が辞書で渡し、表は持ちません。
- 実装は `core/cmd/mods/train/scale_tools.py`、試験は `core/cmd/mods/train/test_scale_tools.py` です。標準ライブラリだけを使い、計算は `Decimal` で行います。
- 入力: `map_to_real(map_length_mm, ratio_n)` と `real_to_map(real_m, ratio_n)` は、正の数の長さと、1 以上の縮尺の分母 n を受けます。`paper_fit(width_mm, height_mm, paper_mm)` は写真の寸法と、`{"width", "height", "name"}` の印画紙の辞書を受けます（`name` は任意です）。
- 出力: `map_to_real` は実長（m、小数第3位、`ROUND_HALF_UP`）と表示文を `{"meters", "display"}` で返します。`real_to_map` は図上の長さ（mm、小数第1位、`ROUND_HALF_UP`）を返します。`paper_fit` は収まるかの真偽、印画紙の名前、表示文を `{"fits", "paper", "display"}` で返し、回転した向きでの収まりも判定します。
- 試験の要点: 縮尺による換算の値と丸め、往復の一致、そのまま収まる場合と回転して収まる場合、収まらない場合、名前の既定値、負・ゼロ・n が 1 未満の縮尺・bool・文字・nan・inf・印画紙の辞書の不備を `ValueError` にすることを確かめます。

## U2322 植栽の株数の計算

- 目的: 面積や縦横の長さと、株間・条間から、格子状に植えられる株数と必要な苗の数を求めます。苗の余裕率は含みません。
- 実装は `core/cmd/mods/train/planting_tools.py`、試験は `core/cmd/mods/train/test_planting_tools.py` です。標準ライブラリだけを使い、計算は `Decimal` で行います。
- 入力: `plant_count_rect(length_m, width_m, spacing_m, row_spacing_m)` は縦横の長さ（株間を取る方向と条間を取る方向）、株間、条間（m、正の数）を受けます。`plant_count(area_m2, spacing_m, row_spacing_m)` は面積（m²）から正方形の圃場とみなし、一辺を面積の平方根として同じ計算をします。
- 出力: どちらも `{"count", "rows", "per_row", "display"}` を返します。株数 `count` は条数 `rows` と 1 条あたりの株数 `per_row` の積で、苗の数は株数と同じ値です。`display` は株数と苗の数を書いた 1 行の文です。
- 端の株: 株は両端に植えます。(長さ÷株間) を切り捨てた数に 1 を足します。条も同じく (幅÷条間) を切り捨てて 1 を足します。
- 検査: 面積・長さ・間隔は正の数だけを受け付けます。株間が長さより大きい、または条間が幅より大きい場合は株が 0 になるため `ValueError` にします。
- 試験の要点: 格子の株数と条数、両端を含む株数、割り切れない長さの切り捨て、小数の入力、面積から求めた正方形と長方形の一致、負・ゼロ、株間や条間が大きすぎる場合、bool・nan・inf・文字の `ValueError`、表示文の株数と余裕率なしの注記を確かめます。

## U2321 度分秒と十進度の換算

- 目的: 緯度・経度の度分秒（DMS）と十進度（DD）を相互に換算します。地図の測地系（日本測地系・世界測地系）の変換と平面直角座標は対象外です。
- 実装は `core/cmd/mods/train/coordinate_tools.py`、試験は `core/cmd/mods/train/test_coordinate_tools.py` です。標準ライブラリだけを使い、計算は `Decimal` で行います。
- 入力: `dms_to_decimal(degrees, minutes, seconds, hemisphere)` は度（整数）、分（整数、0〜59）、秒（0 以上 60 未満）、方位 `"N"`・`"S"`・`"E"`・`"W"` を受けます。N・S は緯度（0〜90）、E・W は経度（0〜180）として検査します。`decimal_to_dms(value, kind)` は十進度と `"lat"` または `"lon"` を受けます。
- 出力: `dms_to_decimal` は小数第6位まで `ROUND_HALF_UP` で丸めた十進度を返します。南・西は負の値になります。`decimal_to_dms` は `{"degrees", "minutes", "seconds", "hemisphere", "display"}` を返し、秒は小数第2位まで丸めます。繰り上がり（秒が 60.00 になる場合）は分と度へ送ります。
- 表示文: 方位名と、測地系の変換と平面直角座標が対象外であることの注記を必ず入れます。
- 試験の要点: 既知の値、度分秒と十進度の往復、南・西の符号（0 は負にしない）、緯度・経度の上限と範囲外の `ValueError`、分と秒の範囲、十進度の小数第6位の五の切り上げ、秒の丸めと繰り上がり、bool・文字列・nan・inf の `ValueError`、表示文の注記を確かめます。

## U2401 漆の乾燥の目安の表引き（`core/cmd/mods/train/lacquer_tools.py` を新規）

> 根拠: 想定利用者 P901（漆器の塗師）の「漆の乾燥の日数を表にする」。足りない要素は「漆の乾燥条件の計算」。

- 目的: 温度と湿度から、利用者が用意した表を引いて乾燥の目安（時間）を返す。
- 表は呼び出し側が渡す。モジュールに乾燥の数値は持たない（出典の無い数値を入れない）。
- 関数: `dry_hours(table, temp_c, humidity_pct)`。表は `{湿度: [(温度, 時間), ...]}` の形。
  - 湿度は表にある値のうち最も近いものを使う。温度は前後の二点の直線補間。表の範囲外は例外。
- エラー: 表が空、温度・湿度が数でない、範囲外は `ValueError`。

## U2402 網目の寸法の換算（`core/cmd/mods/train/mesh_tools.py` を新規）

> 根拠: 想定利用者 P（網の製作、行 375）の「網目の寸法の換算」。

- 目的: インチあたりの目数と線の太さから、目の内寸と中心間距離（ピッチ）を求める。
- 関数:
  - `pitch_mm(mesh_per_inch)`: ピッチ = 25.4 / 目数（mm）。
  - `opening_mm(mesh_per_inch, wire_mm)`: 内寸 = ピッチ − 線の太さ。内寸が 0 以下は例外。
  - `mesh_for_opening(opening_mm, wire_mm)`: 目標の内寸から必要な目数を返す（小数第一位で切り上げ）。
  - 注: 目数は切り上げるため、その目数で作った網の内寸は目標をわずかに下回ることがある。
- 単位は mm。インチ入力は呼び出し側で 25.4 を掛けて扱う（モジュールに単位の変換は入れない）。

## U2403 酒の度数の換算と割り水（`core/cmd/mods/train/alcohol_tools.py` を新規）

> 根拠: 想定利用者 P（酒の製造）の「酒の度数の換算」。温度補正は「度数の温度補正」として同じモジュールに入れる。

- 目的: 体積パーセントの混合・割り水の量を計算し、比重計の読みを温度で補正する。
- 関数:
  - `mix_abv(v1_l, abv1, v2_l, abv2)`: 二つを混ぜた後の度数（％）。
  - `water_to_dilute(volume_l, abv_now, abv_target)`: 目標の度数にするために加える水の量（L）。目標が現在より高い時は例外。
  - `correct_reading(reading, temp_c, ref_temp_c, table)`: 温度補正。補正量は呼び出し側が `{温度: 補正}` で渡し、表にない温度は直線補間。
- 度数は体積パーセント（％）。純アルコールの量は `volume * abv / 100` で返す。
- 範囲外（度数 0〜100 の外、体積が負）は例外。

## U2404 農機の燃料の量と作業時間（`core/cmd/mods/train/fuel_tools.py` を新規）

> 根拠: 想定利用者 P950（農機の整備係）の「農機の燃料の量の換算」。

- 目的: 面積と作業能率から作業時間を出し、出力と燃料消費率から燃料の量を求める。
- 関数:
  - `work_hours(area_ha, rate_ha_per_h)`: 作業時間（時間）。能率は 0 より大きいこと。
  - `fuel_liters(power_kw, hours, sfc_g_per_kwh, density_kg_per_l)`: 燃料の量（L）= 出力 × 時間 × 燃料消費率 ÷ 1000 ÷ 密度。
  - `fuel_for_area(area_ha, rate_ha_per_h, power_kw, sfc_g_per_kwh, density_kg_per_l)`: 上の二つを続けて使う。
- 燃料消費率と密度は呼び出し側が機器の表示値で渡す（モジュールに既定値を入れない）。

## U2405 音声の時間と区切り（`core/cmd/mods/train/audio_time_tools.py` を新規）

> 根拠: 想定利用者 P（録音・音声の作業）の「音声の時間の換算」。

- 目的: 無圧縮（PCM）の音声のバイト数と時間を相互に換算し、指定の秒数で区切る位置を出す。
- 関数:
  - `duration_s(samples, sample_rate)`: 標本数から秒。
  - `pcm_bytes(seconds, sample_rate, channels, bits)`: 秒からバイト数（bits は 8・16・24・32 のみ）。
  - `seconds_from_bytes(nbytes, sample_rate, channels, bits)`: 逆換算。
  - `split_points(total_s, step_s)`: 区切りの開始秒の一覧（最後の端数も含む）。
- 圧縮形式（MP3 など）は対象外。呼び出し側で PCM に直してから渡す。

## U2406 星の等級と明るさの比（`core/cmd/mods/train/star_tools.py` を新規）

> 根拠: 想定利用者 P（天体観測の愛好家）の「星の等級の換算」。

- 目的: 等級差と明るさの比を相互に換算する。
- 関数:
  - `brightness_ratio(mag_bright, mag_dim)`: 明るい側 ÷ 暗い側の比。等級の差 `m2 − m1` に対し `10^(0.4 × (m2 − m1))`。
  - `magnitude_diff(ratio)`: 比から等級差 `−2.5 × log10(ratio)`。比は 0 より大きいこと。
  - `flux_ratio_from_mags(m1, m2)`: 二つの等級から比。
- 等級は見かけの等級の数値のみ。大気や距離の補正は対象外。

## U2407 計算系の試験の拡充（`core/cmd/mods/train/test_calc_tools.py` と `test_weight_length_tools.py` を拡充）

> 根拠: 既存の計算系の関数（U2201・U2303）に対し、境界値と不正入力の試験が不足しているため。新しい機能は足さない。

- 対象: `calc_tools` と `weight_length_tools` の既存関数。
- 追加する試験: 0・負の値・非常に大きい値・小数の丸め・単位の往復一致。
- 既存の関数の仕様は変えない。失敗する試験が見つかった時は、仕様との差を報告し、修正は別の単位にする。

## U2805・U2806 補助機能の画面と、ブラウザでの確認

> 要約: 学習画面に「補助機能」の節を置き、12 個の補助機能の op を画面から呼べるようにした。入力の検査は `gui/learn/utility_panel.js`（純粋な部分）で行い、実行は既存の `callOp` を使う。

- 画面: 補助機能の選択欄、選んだ op の入力欄、実行ボタン、状態の文、結果欄。誤った入力は、該当の欄に `aria-invalid` を付け、送らずに文言を出す。
- 試験: `tools/gui/test_utility_panel.js`（node。12 個の正常系、空入力の拒否、型と範囲の誤り、未知の op 名）。
- ブラウザの確認: `tools/gui/utility_panel_browser_check.js`。学習画面を Playwright で開き、`/ops/` への通信だけを応答で差し替えて、入力・実行・結果欄の表示を確かめる。確認結果は、空入力で文言が出ること、正しい入力で結果欄に応答が出ることの二点。
