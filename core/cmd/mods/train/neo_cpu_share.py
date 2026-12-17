# Neo の CPU 使用率から、使うコア数を決める純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 使用率は 0〜100 の有限の int/float のみ受け付け、範囲外・NaN・無限大は ValueError にする
# 判断: 使うコア数は「全コア数 × 使用率 ÷ 100」を小数点以下切り捨てし、最低 1・最大は全コア数に収める（0% でも 1 コア）
# 判断: 計算は float の二進誤差を避けるため、値を str 経由の Decimal で行う
# 判断: bool は数値とみなさず、int/float 以外の型は TypeError にする

import math
from decimal import ROUND_FLOOR, Decimal


# {"責務":{"_check_percent":"使用率の型・有限性・範囲を確かめ、Decimal として返す"},
#  "処理":[
#   "bool を含む int/float 以外は TypeError にする",
#   "float の NaN・無限大は ValueError にする",
#   "0 未満または 100 より大きい値は ValueError にする",
#   "str(値) を Decimal にして返す（float の二進誤差を避けるため）"],
#  "引数":{"percent":"確かめる使用率"},
#  "戻り値":"使用率の Decimal",
#  "副作用":"なし",
#  "エラー":{"TypeError":"int/float 以外（bool を含む）","ValueError":"有限でない、または 0〜100 の範囲外"},
#  "補足":["cores_for_share から使う"]}
def _check_percent(percent) -> Decimal:
    # bool は int の一種だが、使用率としては不正なので先に弾く
    if isinstance(percent, bool) or not isinstance(percent, (int, float)):
        raise TypeError("percent は int か float である必要があります")
    # float の NaN と無限大は範囲の比較で素通りしやすいので、先に有限かを確かめる
    if isinstance(percent, float) and not math.isfinite(percent):
        raise ValueError("percent は有限の数である必要があります")
    if percent < 0 or percent > 100:
        raise ValueError("percent は 0 以上 100 以下である必要があります")
    return Decimal(str(percent))


# {"責務":{"cores_for_share":"全コア数と使用率から、使うコア数を決める"},
#  "処理":[
#   "total が bool を除く int で 1 以上か確かめる",
#   "percent を _check_percent で確かめる",
#   "total × percent ÷ 100 を小数点以下切り捨てる",
#   "結果を 1 以上 total 以下に収めて返す"],
#  "引数":{"total":"全コア数（int、1 以上）","percent":"使用率（0〜100 の有限の int/float）"},
#  "戻り値":"使うコア数（int、1 以上 total 以下）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"total か percent の型が違う（bool を含む）","ValueError":"total が 1 未満、または percent が有限でない・0〜100 の範囲外"},
#  "補足":["0% でも最低 1 コアを使う","100% なら全コア数を返す","例: 全 10 コアで 25.0% なら 2（2.5 の切り捨て）"]}
def cores_for_share(total: int, percent: float) -> int:
    # total は bool を除く int のみ受け付ける
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int である必要があります")
    if total < 1:
        raise ValueError("total は 1 以上である必要があります")
    pct = _check_percent(percent)
    # 小数点以下を切り捨てる（ROUND_FLOOR）
    raw = int((Decimal(total) * pct / Decimal(100)).to_integral_value(rounding=ROUND_FLOOR))
    # 最低 1 コア、最大は全コア数に収める
    return min(max(raw, 1), total)
