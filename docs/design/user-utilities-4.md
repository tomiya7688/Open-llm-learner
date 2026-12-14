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
