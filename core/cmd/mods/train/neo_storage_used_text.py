# 判断: 使用率は整数切捨てにする。二進の誤差で 29 が 28 にならないよう、数値の表記（str）から十進数に直して割る。総量が 0 以下や使用量が負は ValueError とする。
import math
from decimal import Decimal


# {"責務": "使用量と総量から使用率を日本語の一行にする", "処理": "使用率を十進数で割って整数に切り捨て、100 を超える場合は 100 にして「使用 NN%」を作る", "引数": {"used": "使用量。0 以上の有限な数", "total": "総量。0 より大きい有限な数"}, "戻り値": "「使用 NN%」の形の str", "エラー": {"TypeError": "used または total が数値でない、または bool", "ValueError": "used が負、total が 0 以下、または有限でない"}}
def neo_storage_used_text(used: float, total: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    for name, value in (("used", used), ("total", total)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} は数値で指定してください")
    # 有限な値であることを確認する
    for name, value in (("used", used), ("total", total)):
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError(f"{name} は有限な値である必要があります")
    # 範囲を確認する（総量は 0 で割れないよう 0 より大きいことを求める）
    if used < 0:
        raise ValueError("used は 0 以上である必要があります")
    if total <= 0:
        raise ValueError("total は 0 より大きい必要があります")
    # 数値の表記から十進数に直して割り、整数に切り捨てる
    percent = int(Decimal(str(used)) * 100 / Decimal(str(total)))
    # 総量を超えた場合は 100% で止める
    percent = min(percent, 100)
    return f"使用 {percent}%"
