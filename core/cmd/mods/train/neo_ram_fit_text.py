# 判断: 足りるかどうかは丸める前の差で判定し、表示は差の絶対値を小数1桁に四捨五入する（.5 は切り上げ）。差が 0 以上なら「足りる（余り）」、負なら「不足」とする。bool と非数は TypeError、負または有限でない値は ValueError とする。
import math


# {"責務": "GB 値の型と範囲を検査する（内部用）", "処理": "bool と非数を先に TypeError にし、次に有限でない値と負の値を ValueError にする", "引数": {"value": "検査する GB 値", "label": "エラー文に出す引数名"}, "戻り値": "なし（問題があれば例外を送出する）", "エラー": {"TypeError": "value が数値でない（bool を含む）", "ValueError": "value が負または有限でない"}}
def _check_gb(value, label: str) -> None:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{label} は数値で指定してください")
    # 無限大と NaN は表示できないので先に弾く
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f"{label} は有限な値である必要があります")
    if value < 0:
        raise ValueError(f"{label} は 0 以上である必要があります")


# {"責務": "GB 量を小数1桁の表示文字列にする（内部用）", "処理": "0.5 を足して切り捨てた 10 倍の値から整数部と小数第1位を求め、「X.X GB」の形にする", "引数": {"gb": "0 以上の有限な GB 量"}, "戻り値": "「X.X GB」の形の文字列", "エラー": {}}
def _format_gb(gb: float) -> str:
    # 組み込みの round は偶数丸めになるため使わず、.5 を切り上げる
    tenths = math.floor(gb * 10 + 0.5)
    whole, frac = divmod(tenths, 10)
    return f"{whole}.{frac} GB"


# {"責務": "RAM が足りるかを日本語の一行にする", "処理": "必要量と空き量を検査し、丸める前の差で足りるかを決め、差の絶対値を小数1桁の GB 表示にして一行にする", "引数": {"need_gb": "必要な RAM（GB）。0 以上の有限な数", "free_gb": "空き RAM（GB）。0 以上の有限な数"}, "戻り値": "「RAM が足りる（余り 3.0 GB）」または「RAM が不足（不足 1.5 GB）」の一行", "エラー": {"TypeError": "需要量または空き量が数値でない（bool を含む）", "ValueError": "需要量または空き量が負または有限でない"}}
def ram_fit_text(need_gb: float, free_gb: float) -> str:
    # 両方の引数を先に検査する
    _check_gb(need_gb, "need_gb")
    _check_gb(free_gb, "free_gb")
    # 判定は丸める前の差で行う
    gap = float(free_gb) - float(need_gb)
    amount = _format_gb(abs(gap))
    # 差が 0 以上なら足りると判定する
    if gap >= 0:
        return f"RAM が足りる（余り {amount}）"
    return f"RAM が不足（不足 {amount}）"
