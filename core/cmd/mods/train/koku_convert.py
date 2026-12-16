# 石高の換算（U4812）。石（こく）の数を、一石を 150 キログラムとして 60 キログラム俵の数に換算する。
# 外部への通信・ファイルの読み書き・GPU は使わない。
# 判断: 小数第一位への丸めは四捨五入（ROUND_HALF_UP）とする。Python 標準の偶数丸めを避け、結果を一意にする。
#       負の数と数値でない値は拒否する。
import math
from decimal import Decimal, ROUND_HALF_UP

# 一石の重さ（キログラム）と一俵の重さ（キログラム）
_KOKU_KG = Decimal("150")
_BALE_KG = Decimal("60")
# 丸める桁（小数第一位）
_ONE_PLACE = Decimal("0.1")


# {"責務":{"_to_decimal":"数値を検査し、誤差の少ない Decimal に変換する"},
#  "処理":["bool・文字列・None を拒否する","nan と inf を拒否する","str() を経由して Decimal にする"],
#  "引数":{"value":"検査する値","name":"エラー文に使う項目名"},
#  "戻り値":{"Decimal":"検査済みの値"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _to_decimal(value, name):
    # bool は int の一種だが、数値の指定としては拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数で指定してください")
    return Decimal(str(value))


# {"責務":{"koku_convert":"石の数を 60 キログラム俵の数に換算し、小数第一位に丸める"},
#  "処理":["石の数を検査する","石の数に 150 を掛けて 60 で割る","小数第一位に四捨五入する"],
#  "引数":{"koku":"石（こく）の数（0 以上）"},
#  "戻り値":{"float":"60 キログラム俵の数（小数第一位に丸めた値）"},
#  "副作用":"なし",
#  "エラー":"負の数、または数値でない時は ValueError"}
def koku_convert(koku):
    value = _to_decimal(koku, "石の数")
    if value < 0:
        raise ValueError("石の数は 0 以上で指定してください")
    bales = value * _KOKU_KG / _BALE_KG
    return float(bales.quantize(_ONE_PLACE, rounding=ROUND_HALF_UP))
