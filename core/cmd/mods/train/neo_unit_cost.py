# Neo の 1 単位（1 歩）の時間と、1 日に進められる歩数を見積もる純粋な関数。読み込みの量・帯域・計算時間から求める。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 1 歩の時間（step_seconds）は bytes_per_step ÷ bandwidth_bytes_per_s + step_compute_s を小数第 4 位に丸めた値とする
# 判断: 丸めた後の 1 歩の時間が 0 以下なら ValueError にする（0 で割らないため）
# 判断: 帯域と計算時間は有限の数だけを受け付け、NaN と無限大は ValueError にする
# 判断: 1 日の歩数（steps_per_day）は 1 日の分数 × 60 ÷ step_seconds を切り捨てた整数とする
# 判断: bool は数値として受け付けない（TypeError にする）

import math

MAX_DAY_MINUTES = 1440


# {"責務":{"_check_int":"整数の引数の型と最小値を確かめる"},
#  "処理":["bool を含めて int か確かめ、違えば TypeError にする","最小値より小さければ ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値","minimum":"許される最小値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）","ValueError":"value が minimum より小さい時"},
#  "補足":["バイト数と分数を確かめるために使う"]}
def _check_int(name: str, value, minimum: int) -> None:
    # bool は int の一種だが、量としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")
    if value < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上で指定してください")


# {"責務":{"_check_number":"数値（int または float）の型と、有限・非負・正の条件を確かめる"},
#  "処理":["bool を含めて int か float か確かめ、違えば TypeError にする","NaN と無限大を ValueError にする","positive が True なら 0 より大きいか、違えば 0 以上か確かめる"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値","positive":"True なら 0 より大きいことを求める"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int・float でない時（bool を含む）","ValueError":"value が NaN・無限大の時、または条件を満たさない時"},
#  "補足":["帯域は positive を True、計算時間は False で使う"]}
def _check_number(name: str, value, positive: bool) -> None:
    # bool は数値として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(name + " は数値で指定してください")

    # NaN と無限大は計算が崩れるので止める
    if not math.isfinite(value):
        raise ValueError(name + " は有限の数で指定してください")

    # 条件（正・非負）を確かめる
    if positive and value <= 0:
        raise ValueError(name + " は 0 より大きい値で指定してください")
    if not positive and value < 0:
        raise ValueError(name + " は 0 以上で指定してください")


# {"責務":{"unit_cost":"1 歩の時間と 1 日の歩数を、読み込み量・帯域・計算時間から見積もる"},
#  "処理":["bytes_per_step が 0 以上の整数か確かめる","bandwidth_bytes_per_s が 0 より大きい有限の数か確かめる","step_compute_s が 0 以上の有限の数か確かめる","day_minutes が 1 以上 1440 以下の整数か確かめる","bytes_per_step ÷ 帯域 + 計算時間を小数第 4 位に丸めて 1 歩の時間にする","1 歩の時間が 0 以下なら ValueError にする","1 日の分数 × 60 ÷ 1 歩の時間を切り捨てて歩数にする"],
#  "引数":{"bytes_per_step":"1 歩で読み込むバイト数（0 以上の整数）","bandwidth_bytes_per_s":"読み込みの帯域（バイト毎秒、0 より大きい）","step_compute_s":"1 歩の計算時間（秒、0 以上）","day_minutes":"1 日として使える分数（1 以上 1440 以下）"},
#  "戻り値":{"step_seconds":"1 歩の時間（秒、小数第 4 位まで）","steps_per_day":"1 日に進められる歩数（整数）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"引数の型が違う時（bool を含む）","ValueError":"値が範囲外の時、NaN・無限大の時、または 1 歩の時間が 0 以下になる時"},
#  "補足":["1 歩の時間を丸めた結果が 0 になる極端に小さい値も ValueError にする"]}
def unit_cost(bytes_per_step: int, bandwidth_bytes_per_s: float, step_compute_s: float, day_minutes: int) -> dict:
    # 各引数の型と範囲を確かめる
    _check_int("bytes_per_step", bytes_per_step, 0)
    _check_number("bandwidth_bytes_per_s", bandwidth_bytes_per_s, True)
    _check_number("step_compute_s", step_compute_s, False)
    _check_int("day_minutes", day_minutes, 1)
    if day_minutes > MAX_DAY_MINUTES:
        raise ValueError("day_minutes は 1440 以下で指定してください")

    # 1 歩の時間を求め、小数第 4 位に丸める
    raw_seconds = bytes_per_step / bandwidth_bytes_per_s + step_compute_s
    step_seconds = round(raw_seconds, 4)

    # 丸めた後に 0 以下になると 1 日の歩数が割れないので止める
    if step_seconds <= 0:
        raise ValueError("1 歩の時間が 0 以下になるため見積もれません")

    # 1 日の分数を秒に直し、1 歩の時間で割って歩数を切り捨てる
    steps_per_day = math.floor(day_minutes * 60 / step_seconds)
    return {"step_seconds": step_seconds, "steps_per_day": steps_per_day}
