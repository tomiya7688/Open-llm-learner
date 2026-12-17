# Neo の実行できる時間帯（枠）を、一日の分に直して長さを求める純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 枠は（開始時, 開始分, 終了時, 終了分）の 4 つの整数の tuple で受け取り、list など他の型は TypeError にする
# 判断: 時は 0〜23、分は 0〜59 の範囲だけを受け付け、外れたら ValueError にする
# 判断: 開始と終了が同じ枠は終日とし、start_min を 0、end_min を 1439 にする（crosses_midnight は False）
# 判断: 終了が開始より前の枠は 0 時をまたぐとみなし、crosses_midnight を True にする
# 判断: 長さは (end − start + 1440) を 1440 で割った余りとする（またぐ枠も、またがない枠も同じ式）

from __future__ import annotations

MINUTES_PER_DAY = 1440


# {"責務":{"_check_range":"時・分の整数の型と範囲を確かめる"},
#  "処理":["bool を含めて int か確かめ、違えば TypeError にする","minimum より小さい、または maximum より大きければ ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値","minimum":"許される最小値","maximum":"許される最大値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）","ValueError":"value が範囲の外の時"},
#  "補足":["時は 0〜23、分は 0〜59 の範囲を確かめるために使う"]}
def _check_range(name: str, value, minimum: int, maximum: int) -> None:
    # bool は int の一種だが、時刻としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")
    if value < minimum or value > maximum:
        raise ValueError(name + " は " + str(minimum) + " 以上 " + str(maximum) + " 以下で指定してください")


# {"責務":{"run_windows":"各枠を一日の分に直し、0 時をまたぐかと長さを求めて返す"},
#  "処理":["windows が配列か確かめる","各枠が 4 要素の tuple か確かめ、各要素の型と範囲を確かめる","開始と終了を一日の分（時 × 60 + 分）に直す","開始と終了が同じなら終日の値にする","終了が開始より前なら 0 時をまたぐとし、長さを求める"],
#  "引数":{"windows":"各枠（開始時, 開始分, 終了時, 終了分）の tuple の配列"},
#  "戻り値":"要素が {start_min・end_min・crosses_midnight・minutes} の辞書の配列。start_min と end_min は 0〜1439 の一日の分",
#  "副作用":"なし（引数の配列は変えない）",
#  "エラー":{"TypeError":"windows が配列でない時、枠が tuple でない時、または要素が整数でない時","ValueError":"枠の要素数が 4 でない時、または時・分が範囲の外の時"},
#  "補足":["空の配列を渡すと空の配列を返す"]}
def run_windows(windows: list[tuple[int, int, int, int]]) -> list[dict]:
    # 枠の配列の型を確かめる
    if not isinstance(windows, list):
        raise TypeError("windows は配列で指定してください")

    result = []
    for index, window in enumerate(windows):
        label = "windows[" + str(index) + "]"

        # 枠は tuple で、要素は 4 つ（開始時・開始分・終了時・終了分）
        if not isinstance(window, tuple):
            raise TypeError(label + " は tuple で指定してください")
        if len(window) != 4:
            raise ValueError(label + " は 4 つの値（開始時, 開始分, 終了時, 終了分）で指定してください")

        start_hour, start_minute, end_hour, end_minute = window
        _check_range(label + "[0]", start_hour, 0, 23)
        _check_range(label + "[1]", start_minute, 0, 59)
        _check_range(label + "[2]", end_hour, 0, 23)
        _check_range(label + "[3]", end_minute, 0, 59)

        # 一日の分に直す
        start_min = start_hour * 60 + start_minute
        end_min = end_hour * 60 + end_minute

        # 開始と終了が同じなら終日
        if start_min == end_min:
            result.append({"start_min": 0, "end_min": MINUTES_PER_DAY - 1, "crosses_midnight": False, "minutes": MINUTES_PER_DAY})
            continue

        # 終了が開始より前なら 0 時をまたぐ
        crosses = end_min < start_min
        minutes = (end_min - start_min + MINUTES_PER_DAY) % MINUTES_PER_DAY
        result.append({"start_min": start_min, "end_min": end_min, "crosses_midnight": crosses, "minutes": minutes})

    return result
