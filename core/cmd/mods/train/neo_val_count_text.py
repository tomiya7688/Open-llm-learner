# 判断: 件数と割合の積は Decimal で計算してから切り捨てる（0.29 のような小数を二進誤差で 28 にしないため）。割合は 0 以上 1 以下の有限な数、件数は 0 以上の int とする。
import math
from decimal import Decimal, ROUND_FLOOR


# {"責務": "検証件数と割合から「検証 N 件」の一行を作る", "処理": "件数に割合を掛けた値を小数の誤差なく切り捨て、「検証 N 件」にする", "引数": {"count": "件数。0 以上の int（bool 不可）", "ratio": "割合。0 以上 1 以下の有限な float または int（bool 不可）"}, "戻り値": "「検証 N 件」の形の文字列", "エラー": {"TypeError": "count が int でない、または ratio が数値でない（bool を含む）", "ValueError": "count が負、ratio が有限でない、または ratio が 0〜1 の範囲外"}}
def val_count_text(count: int, ratio: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio は数値で指定してください")
    # 値の範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    if isinstance(ratio, float) and not math.isfinite(ratio):
        raise ValueError("ratio は有限な値である必要があります")
    if ratio < 0 or ratio > 1:
        raise ValueError("ratio は 0 以上 1 以下である必要があります")
    # float を文字列経由で Decimal にし、10 進数のまま積と切り捨てを行う
    product = Decimal(count) * Decimal(str(ratio))
    value = int(product.to_integral_value(rounding=ROUND_FLOOR))
    return f"検証 {value} 件"
