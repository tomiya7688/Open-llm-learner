# 判断: 費用は電力量（kWh）に単価 31 円/kWh を掛けて求める。時間は 0 以上の入力として検証するが、仕様表に費用の式の指定がないため費用の計算には使わない。小数 1 桁は四捨五入（.5 は切り上げ）にする。
import math
from decimal import Decimal, ROUND_HALF_UP

# 単価（円/kWh）。仕様で固定する定数
_PRICE_YEN_PER_KWH = 31


# {"責務": "実行の時間と電力量から費用の目安を日本語の文字列にする", "処理": "kwh に単価 31 円/kWh を掛け、小数 1 桁に四捨五入して「約 N.N 円」の形にする", "引数": {"hours": "時間（時間。float か int で 0 以上。検証のみで計算には使わない）", "kwh": "電力量（kWh。float か int で 0 以上）"}, "戻り値": "例 約 3.1 円 の形の文字列", "エラー": {"TypeError": "hours または kwh が数値でない（bool を含む）", "ValueError": "hours または kwh が負または有限でない"}}
def neo_cost_estimate_text(hours: float, kwh: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(hours, bool) or not isinstance(hours, (int, float)):
        raise TypeError("hours は数値で指定してください")
    if isinstance(kwh, bool) or not isinstance(kwh, (int, float)):
        raise TypeError("kwh は数値で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(hours) or hours < 0:
        raise ValueError("hours は 0 以上の有限な値である必要があります")
    if not math.isfinite(kwh) or kwh < 0:
        raise ValueError("kwh は 0 以上の有限な値である必要があります")
    # 10 進数で掛けて小数 1 桁に切り上げ寄りの四捨五入をする（浮動小数の誤差を避ける）
    cost = (Decimal(repr(float(kwh))) * _PRICE_YEN_PER_KWH).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP
    )
    return f"約 {cost} 円"
