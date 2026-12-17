# Neo の GPU の VRAM 合計と使用上限から、使ってよい MB を決める純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 使用上限は 0〜100 の有限の int/float のみ受け付け、範囲外・NaN・無限大は ValueError にする
# 判断: 使ってよい MB は「VRAM 合計 × 上限 ÷ 100」を小数点以下切り捨てで返す（上限 0% なら 0）
# 判断: 計算は float の二進誤差を避けるため、値を str 経由の Decimal で行う
# 判断: bool は数値とみなさず、int/float 以外の型は TypeError にする

import math
from decimal import ROUND_FLOOR, Decimal


# {"責務":{"_check_percent":"使用上限の型・有限性・範囲を確かめ、Decimal として返す"},
#  "処理":[
#   "bool を含む int/float 以外は TypeError にする",
#   "float の NaN・無限大は ValueError にする",
#   "0 未満または 100 より大きい値は ValueError にする",
#   "str(値) を Decimal にして返す（float の二進誤差を避けるため）"],
#  "引数":{"percent":"確かめる使用上限"},
#  "戻り値":"使用上限の Decimal",
#  "副作用":"なし",
#  "エラー":{"TypeError":"int/float 以外（bool を含む）","ValueError":"有限でない、または 0〜100 の範囲外"},
#  "補足":["vram_cap_mb から使う"]}
def _check_percent(percent) -> Decimal:
    # bool は int の一種だが、使用上限としては不正なので先に弾く
    if isinstance(percent, bool) or not isinstance(percent, (int, float)):
        raise TypeError("percent は int か float である必要があります")
    # float の NaN と無限大は範囲の比較で素通りしやすいので、先に有限かを確かめる
    if isinstance(percent, float) and not math.isfinite(percent):
        raise ValueError("percent は有限の数である必要があります")
    if percent < 0 or percent > 100:
        raise ValueError("percent は 0 以上 100 以下である必要があります")
    return Decimal(str(percent))


# {"責務":{"vram_cap_mb":"VRAM の合計と使用上限から、使ってよい MB を決める"},
#  "処理":[
#   "total_mb が bool を除く int で 1 以上か確かめる",
#   "percent を _check_percent で確かめる",
#   "total_mb × percent ÷ 100 を小数点以下切り捨てて返す"],
#  "引数":{"total_mb":"VRAM の合計 MB（int、1 以上）","percent":"使用上限（0〜100 の有限の int/float）"},
#  "戻り値":"使ってよい MB（int、0 以上 total_mb 以下）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"total_mb か percent の型が違う（bool を含む）","ValueError":"total_mb が 0 以下、または percent が有限でない・0〜100 の範囲外"},
#  "補足":["上限 0% なら 0 を返す","100% なら total_mb を返す","例: 1000 MB の 29.9% は 299 MB"]}
def vram_cap_mb(total_mb: int, percent: float) -> int:
    # total_mb は bool を除く int のみ受け付ける
    if isinstance(total_mb, bool) or not isinstance(total_mb, int):
        raise TypeError("total_mb は int である必要があります")
    if total_mb < 1:
        raise ValueError("total_mb は 1 以上である必要があります")
    pct = _check_percent(percent)
    # 小数点以下を切り捨てる（ROUND_FLOOR）
    return int((Decimal(total_mb) * pct / Decimal(100)).to_integral_value(rounding=ROUND_FLOOR))
