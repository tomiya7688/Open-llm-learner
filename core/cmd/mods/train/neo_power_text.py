# 判断: 消費電力は小数第1位へ四捨五入（.5 は切り上げ）して表示する。負または有限でない値は ValueError、型違い（bool を含む）は TypeError とする。
import math
from decimal import Decimal, ROUND_HALF_UP


# {"責務": "消費電力を単位付きの表示文字列にする", "処理": "ワット値が有限かつ 0 以上か確かめ、小数第1位へ四捨五入して「85.0 W」の形にする", "引数": {"watts": "消費電力（ワット）。0 以上の有限な int または float"}, "戻り値": "例 85.0 W の表示用文字列", "エラー": {"TypeError": "watts が数値でない（bool を含む）", "ValueError": "watts が負または有限でない"}}
def power_text(watts: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(watts, bool) or not isinstance(watts, (int, float)):
        raise TypeError("watts は数値で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(watts):
        raise ValueError("watts は有限な値である必要があります")
    if watts < 0:
        raise ValueError("watts は 0 以上である必要があります")
    # 10 進の文字列から切り上げ四捨五入する（二進の誤差で .x5 が下がらないようにする）
    rounded = Decimal(str(watts)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return f"{rounded} W"
