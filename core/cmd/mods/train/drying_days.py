# 素焼きの乾燥日数（U4815）。土の厚さ（ミリメートル）と季節の区分から、乾燥にかかる日数（切り上げ）を求める。
# 外部への通信・ファイルの読み書き・GPU は使わない。
# 判断: 季節ごとの係数（一ミリメートルあたりの日数）は仮に 春 1.2・夏 0.8・秋 1.0・冬 2.0 とする。
#       設計書に値が無いため、実運用の値に合わせて差し替えること。係数の掛け算は Decimal で行い、
#       浮動小数の誤差で日数が一つ増えないようにする。未知の季節と厚さ 0 以下は ValueError とする。
import math
from decimal import Decimal, ROUND_CEILING

# 季節ごとの係数（一ミリメートルあたりの乾燥日数）。仮の値
_SEASON_COEFFICIENT = {
    "春": Decimal("1.2"),
    "夏": Decimal("0.8"),
    "秋": Decimal("1.0"),
    "冬": Decimal("2.0"),
}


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


# {"責務":{"drying_days":"土の厚さと季節から、乾燥にかかる日数を切り上げで求める"},
#  "処理":["季節の区分が表にあるか確かめる","厚さを検査し、0 より大きいか確かめる","厚さに季節の係数を掛けて切り上げる"],
#  "引数":{"thickness_mm":"土の厚さ（ミリメートル、0 より大きい）","season":"季節の区分（春・夏・秋・冬のいずれか）"},
#  "戻り値":{"int":"乾燥にかかる日数（切り上げ）"},
#  "副作用":"なし",
#  "エラー":"未知の季節、厚さが 0 以下、または数値でない時は ValueError"}
def drying_days(thickness_mm, season):
    # 季節は表にあるものだけを受け付ける
    if not isinstance(season, str) or season not in _SEASON_COEFFICIENT:
        raise ValueError("季節は 春・夏・秋・冬 のいずれかで指定してください")
    thickness = _to_decimal(thickness_mm, "土の厚さ")
    if thickness <= 0:
        raise ValueError("土の厚さは 0 より大きい値で指定してください")
    days = (thickness * _SEASON_COEFFICIENT[season]).to_integral_value(rounding=ROUND_CEILING)
    return int(days)
