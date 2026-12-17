# 判断: 割合は 10 進の文字列経由で扱い、.5 は切り上げる。範囲外・非有限は ValueError、型違い（bool を含む）は TypeError とする。
import math
from decimal import Decimal, ROUND_HALF_UP


# {"責務": "割合を整数の百分率の文字列にする", "処理": "ratio を 100 倍し、小数第1位で .5 を切り上げて整数にし「73%」の形で返す", "引数": {"ratio": "割合。0 以上 1 以下の有限な数（int または float）"}, "戻り値": "例 「73%」の文字列", "エラー": {"TypeError": "ratio が数値でない（bool を含む）", "ValueError": "ratio が 0 未満、1 超、または有限でない"}, "補足": "float を repr の 10 進表記から Decimal にして誤差を避ける"}
def neo_percent_round_text(ratio: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio は数値で指定してください")
    # 範囲と有限性を確認する
    if isinstance(ratio, float) and not math.isfinite(ratio):
        raise ValueError("ratio は有限な値である必要があります")
    if ratio < 0 or ratio > 1:
        raise ValueError("ratio は 0 以上 1 以下である必要があります")
    # 10 進表記で 100 倍し、.5 を切り上げて整数にする
    percent = (Decimal(repr(ratio)) * 100).quantize(Decimal(1), rounding=ROUND_HALF_UP)
    return f"{int(percent)}%"
