# 判断: 割合の積は float の誤差を避けるため、割合を repr の文字列から Decimal にして掛け、床関数で切り捨てる。
import math
from decimal import Decimal


# {"責務": "総件数と学習割合から学習件数を「学習 N 件」の一行にする", "処理": "両引数の型と範囲を確認し、総件数に割合を掛けた値を切り捨てて表示用の文字列にする", "引数": {"total": "総件数。0 以上の int", "ratio": "学習割合。0 以上 1 以下の float（int の 0 と 1 も可）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "total が int でない、または ratio が数値でない（bool を含む）", "ValueError": "total が負、または ratio が有限でない、または 0 未満か 1 を超える"}}
def neo_train_count_text(total: int, ratio: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio は数値で指定してください")
    # 値の範囲を確認する
    if total < 0:
        raise ValueError("total は 0 以上である必要があります")
    ratio_value = float(ratio)
    if not math.isfinite(ratio_value):
        raise ValueError("ratio は有限な値である必要があります")
    if ratio_value < 0 or ratio_value > 1:
        raise ValueError("ratio は 0 以上 1 以下である必要があります")
    # float の誤差を避けるため、repr の文字列から Decimal を作って掛ける
    count = math.floor(Decimal(repr(ratio_value)) * total)
    return f"学習 {count} 件"
