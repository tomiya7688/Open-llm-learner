# Neo の学習の残り時間を、残りの歩数と一歩の秒数から分単位で求める純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 残りの歩数は 0 以上の int のみ受け付け、負の値は ValueError、float は TypeError にする
# 判断: 一歩の秒数は 0 より大きい有限の int/float のみ受け付け、0 以下・NaN・無限大は ValueError にする
# 判断: 残り分数は「歩数 × 秒数 ÷ 60」を切り上げて返す。残りが 0 歩なら 0 分
# 判断: 計算は float の二進誤差を避けるため、値を str 経由の Decimal で行う
# 判断: bool は数値とみなさず、int/float 以外の型は TypeError にする

import math
from decimal import ROUND_CEILING, Decimal


# {"責務":{"_check_int":"残りの歩数の型と最小値を確かめる"},
#  "処理":["bool を含めて int か確かめ、違えば TypeError にする","0 未満なら ValueError にする"],
#  "引数":{"remaining_steps":"確かめる残りの歩数"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"int でない時（bool を含む）","ValueError":"0 未満の時"},
#  "補足":["eta_minutes から使う"]}
def _check_steps(remaining_steps) -> None:
    # bool は int の一種だが、歩数としては不正なので先に弾く
    if isinstance(remaining_steps, bool) or not isinstance(remaining_steps, int):
        raise TypeError("remaining_steps は int である必要があります")
    if remaining_steps < 0:
        raise ValueError("remaining_steps は 0 以上である必要があります")


# {"責務":{"_check_seconds":"一歩の秒数の型・有限性・正の値を確かめ、Decimal として返す"},
#  "処理":[
#   "bool を含む int/float 以外は TypeError にする",
#   "float の NaN・無限大は ValueError にする",
#   "0 以下は ValueError にする",
#   "str(値) を Decimal にして返す（float の二進誤差を避けるため）"],
#  "引数":{"seconds_per_step":"確かめる一歩の秒数"},
#  "戻り値":"一歩の秒数の Decimal",
#  "副作用":"なし",
#  "エラー":{"TypeError":"int/float 以外（bool を含む）","ValueError":"有限でない、または 0 以下"},
#  "補足":["eta_minutes から使う"]}
def _check_seconds(seconds_per_step) -> Decimal:
    # bool は int の一種だが、秒数としては不正なので先に弾く
    if isinstance(seconds_per_step, bool) or not isinstance(seconds_per_step, (int, float)):
        raise TypeError("seconds_per_step は int か float である必要があります")
    # float の NaN と無限大は比較で素通りしやすいので、先に有限かを確かめる
    if isinstance(seconds_per_step, float) and not math.isfinite(seconds_per_step):
        raise ValueError("seconds_per_step は有限の数である必要があります")
    if seconds_per_step <= 0:
        raise ValueError("seconds_per_step は 0 より大きい必要があります")
    return Decimal(str(seconds_per_step))


# {"責務":{"eta_minutes":"残りの歩数と一歩の秒数から、残りの分数を切り上げで求める"},
#  "処理":[
#   "remaining_steps が bool を除く 0 以上の int か確かめる",
#   "seconds_per_step を _check_seconds で確かめる",
#   "残りが 0 歩なら 0 を返す",
#   "歩数 × 秒数 ÷ 60 を切り上げて返す"],
#  "引数":{"remaining_steps":"残りの歩数（int、0 以上）","seconds_per_step":"一歩の秒数（0 より大きい有限の int/float）"},
#  "戻り値":"残りの分数（int、0 以上。端数は切り上げ）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"引数の型が違う（bool を含む）","ValueError":"remaining_steps が負、または seconds_per_step が 0 以下・有限でない"},
#  "補足":["例: 10 歩 × 6.1 秒は 61 秒なので 2 分","残りが 0 歩なら、秒数の値によらず 0 分"]}
def eta_minutes(remaining_steps: int, seconds_per_step: float) -> int:
    _check_steps(remaining_steps)
    sps = _check_seconds(seconds_per_step)
    # 残りが 0 歩なら、待ち時間はないので 0 分
    if remaining_steps == 0:
        return 0
    # 残りの秒数を分に直し、端数は切り上げる（ROUND_CEILING）
    minutes = (Decimal(remaining_steps) * sps / Decimal(60)).to_integral_value(rounding=ROUND_CEILING)
    return int(minutes)
