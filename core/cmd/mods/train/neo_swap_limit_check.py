# 判断: 退避量が上限以下なら「ok」、上限を超えるなら「上限を超える」を返す。同じ値は ok とする。負の値は意味を持たないため ValueError にする。
import math


# {"責務": "非数値・bool・負・有限でない値を拒否する内部確認を行う", "処理": "型を先に確認し、次に有限性と負でないことを確認する", "引数": {"name": "エラー文に出す引数名", "value": "確認する値"}, "戻り値": "なし（問題があれば例外を送出する）", "エラー": {"TypeError": "数値でない、または bool を含む", "ValueError": "有限でない、または負の値"}}
def _require_number(name: str, value) -> None:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} は数値で指定してください")
    # 有限でない値は比較の結果が定まらないため拒否する
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f"{name} は有限な値である必要があります")
    # 容量は負にできない
    if value < 0:
        raise ValueError(f"{name} は 0 以上である必要があります")


# {"責務": "退避量が上限以下かを判定する", "処理": "offload_gb が limit_gb 以下なら「ok」、超えるなら「上限を超える」を返す", "引数": {"offload_gb": "退避量（GB）。0 以上の有限な数", "limit_gb": "上限（GB）。0 以上の有限な数"}, "戻り値": "「ok」または「上限を超える」", "エラー": {"TypeError": "数値でない、または bool を含む", "ValueError": "負または有限でない値"}}
def neo_swap_limit_check(offload_gb: float, limit_gb: float) -> str:
    # 両方の引数を先に確認する
    _require_number("offload_gb", offload_gb)
    _require_number("limit_gb", limit_gb)
    # 退避量が上限以下なら ok にする
    if offload_gb <= limit_gb:
        return "ok"
    return "上限を超える"
