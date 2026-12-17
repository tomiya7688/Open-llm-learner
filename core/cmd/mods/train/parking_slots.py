# 駐車場の必要台数を求める（U5313）。一時間あたりの来客数と平均の滞在時間を引数で受け取り、必要な台数（台）を整数で返す。
# 外部への通信・ファイルI/O・保存は行わない。
# 判断: 来客数（台）と滞在時間（分）は整数だけを受け付け、係数 1.2 を含む計算は Fraction で厳密に行う。
# {"責務":{"module":"来客数と滞在時間から同時に止まる台数を求める"},
#  "処理":["来客数と滞在時間の範囲を検査する","来客数 × 滞在時間 ÷ 60 × 1.2 を有理数で求め、切り上げる"],
#  "補足":"1.2 は余裕の係数。浮動小数点の誤差で切り上げがずれないように Fraction を使う。"}
import math
from fractions import Fraction

# 滞在時間の上限（分）。8 時間を超える滞在は想定しない。
_MAX_STAY_MINUTES = 480
# 余裕の係数（1.2 倍）
_MARGIN = Fraction(6, 5)


# {"責務":{"parking_slots":"来客数と滞在時間から同時に止まる台数を求める"},
#  "処理":["来客数が 0 以上の整数か確かめる","滞在時間が 0〜480 分の整数か確かめる","来客数 × 滞在時間 ÷ 60 × 1.2 を切り上げる"],
#  "引数":{"arrivals_per_hour":"一時間あたりの来客数（台・0 以上の整数）","stay_minutes":"平均の滞在時間（分・0〜480 の整数）"},
#  "戻り値":{"slots":"必要な台数（台・整数）"},
#  "エラー":"整数でない、負の値、または滞在時間が 0〜480 分の外の時は ValueError"}
def parking_slots(arrivals_per_hour, stay_minutes):
    # bool は整数として扱わず、拒否する
    if isinstance(arrivals_per_hour, bool) or not isinstance(arrivals_per_hour, int) or arrivals_per_hour < 0:
        raise ValueError("来客数は 0 以上の整数（台）で指定してください")
    if isinstance(stay_minutes, bool) or not isinstance(stay_minutes, int):
        raise ValueError("滞在時間は整数（分）で指定してください")
    if stay_minutes < 0 or stay_minutes > _MAX_STAY_MINUTES:
        raise ValueError("滞在時間は 0〜480 分の範囲で指定してください")
    # 有理数のまま計算し、切り上げて台数にする
    exact = Fraction(arrivals_per_hour * stay_minutes, 60) * _MARGIN
    return math.ceil(exact)


# {"責務":{"parking_label":"必要な台数を表示用の文字列にする"},
#  "処理":["台数を「N台」の形にする"],
#  "引数":{"slots":"必要な台数（台・0 以上の整数）"},
#  "戻り値":{"label":"表示用の文字列（例: 12台）"},
#  "エラー":"整数でない、または負の値の時は ValueError"}
def parking_label(slots):
    # bool は整数として扱わず、拒否する
    if isinstance(slots, bool) or not isinstance(slots, int) or slots < 0:
        raise ValueError("台数は 0 以上の整数（台）で指定してください")
    return f"{slots}台"
