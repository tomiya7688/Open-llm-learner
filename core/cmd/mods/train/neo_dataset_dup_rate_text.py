# 判断: 小数 1 桁への丸めは四捨五入（.5 は切り上げ）とし、10 進の文字列から計算して浮動小数点の誤差を避ける。型違い（bool を含む）は TypeError、範囲外は ValueError とする。
import math
from decimal import Context, Decimal, ROUND_HALF_UP


# {"責務": "データの重複の割合を表示用の一行にする", "処理": "割合を 100 倍して小数 1 桁に四捨五入し、「重複 NN.N%」の形で返す", "引数": {"dup_rate": "重複の割合。0 以上 1 以下の float（int も可、bool は不可）"}, "戻り値": "表示用の一行文字列（例: 重複 12.3%）", "エラー": {"TypeError": "dup_rate が数値でない（bool を含む）", "ValueError": "dup_rate が有限でない、または 0 未満・1 超過"}}
def neo_dataset_dup_rate_text(dup_rate: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(dup_rate, bool) or not isinstance(dup_rate, (int, float)):
        raise TypeError("dup_rate は数値で指定してください")
    # 値の範囲を確認する
    if isinstance(dup_rate, float) and not math.isfinite(dup_rate):
        raise ValueError("dup_rate は有限な値である必要があります")
    if dup_rate < 0 or dup_rate > 1:
        raise ValueError("dup_rate は 0 以上 1 以下である必要があります")
    # 10 進の文字列から百分率にし、小数 1 桁を四捨五入する（桁数は十分に確保する）
    percent = (Decimal(str(dup_rate)) * 100).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP, context=Context(prec=400)
    )
    return f"重複 {percent}%"
