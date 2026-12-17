# 判断: 差の割合は 10 進数で計算し、整数に四捨五入する（.5 は絶対値を大きくする向き）。丸めて 0 になった時は「±0%」にする。基準が 0 以下と非有限な値は ValueError、型違い（bool を含む）は TypeError とする。
import math
from decimal import Decimal, ROUND_HALF_UP


# {"責務": "基準値と比較値の差の割合を符号付きの整数の百分率の文字列にする", "処理": "(value - base) / base を百分率にし、整数に四捨五入して「+12%」「-5%」の形で返す。丸めた結果が 0 なら「±0%」", "引数": {"base": "基準値。0 より大きい有限な数（int または float）", "value": "比較値。有限な数（int または float）"}, "戻り値": "例 「+12%」「-5%」「±0%」の文字列", "エラー": {"TypeError": "base または value が数値でない（bool を含む）", "ValueError": "base が 0 以下、または base・value が有限でない"}, "補足": "repr の 10 進表記から Decimal にして誤差を避ける"}
def neo_throughput_compare_text(base: float, value: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(base, bool) or not isinstance(base, (int, float)):
        raise TypeError("base は数値で指定してください")
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("value は数値で指定してください")
    # 有限性と基準の正値を確認する（0 除算を防ぐ）
    if isinstance(base, float) and not math.isfinite(base):
        raise ValueError("base は有限な値である必要があります")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("value は有限な値である必要があります")
    if base <= 0:
        raise ValueError("base は 0 より大きい必要があります")
    # 差の割合を 10 進数で求め、整数に四捨五入する（絶対値が大きくなる向きに丸める）
    b = Decimal(repr(base))
    v = Decimal(repr(value))
    percent = ((v - b) / b * 100).quantize(Decimal(1), rounding=ROUND_HALF_UP)
    if percent == 0:
        return "±0%"
    sign = "+" if percent > 0 else "-"
    return f"{sign}{abs(int(percent))}%"
