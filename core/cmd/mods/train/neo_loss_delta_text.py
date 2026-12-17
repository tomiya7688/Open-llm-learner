# 判断: 差は今回の値から前回の値を引いた値とし、符号付きで小数第3位に丸める。丸めで 0 になる負の値は +0.000 にそろえる。非有限値は ValueError、型違い（bool を含む）は TypeError とする。
import math


# {"責務": "前回と今回の損失の差を符号付きの文字列にする", "処理": "curr から prev を引き、符号付き・小数第3位の文字列にする。丸めた結果が -0.000 の時は +0.000 にそろえる", "引数": {"prev": "前回の損失（float。有限）", "curr": "今回の損失（float。有限）"}, "戻り値": "例 -0.123 や +0.050 の形の文字列", "エラー": {"TypeError": "prev か curr が数値でない（bool を含む）", "ValueError": "prev か curr が有限でない"}}
def loss_delta_text(prev: float, curr: float) -> str:
    # 型と有限性を先に確認する（bool は数値として扱わない）
    for name, value in (("prev", prev), ("curr", curr)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} は数値で指定してください")
        if not math.isfinite(value):
            raise ValueError(f"{name} は有限な値である必要があります")
    # 差を求めて符号付きの小数第3位にする
    delta = float(curr) - float(prev)
    text = f"{delta:+.3f}"
    # 丸めで 0 になった負の値は符号を付けない
    if text == "-0.000":
        text = "+0.000"
    return text
