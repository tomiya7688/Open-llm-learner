# Neo の学習で、全歩数に対する準備（ウォームアップ）の歩数を求める純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 割合は float の repr による十進数で掛け、浮動小数の誤差で切り捨てが 1 減らないようにする
# 判断: 割合 0 は 0 歩、割合 1 は全歩数を返す
# 判断: bool は整数・数値とみなさず、型違いは TypeError にする

import math
from decimal import Decimal


# {"責務":{"warmup_steps":"全歩数に割合を掛けて切り捨て、準備の歩数を求める"},
#  "処理":["total_steps が bool または int 以外なら TypeError にする","total_steps が 1 未満なら ValueError にする","ratio が bool または int/float 以外なら TypeError にする","ratio が非有限なら ValueError にする","ratio が 0 未満または 1 より大きければ ValueError にする","ratio の十進表記に total_steps を掛けて切り捨てる","結果を total_steps 以下に収めて返す"],
#  "引数":{"total_steps":"全歩数。1 以上の整数","ratio":"準備に当てる割合。0 以上 1 以下の有限な数"},
#  "戻り値":"準備の歩数（0 以上 total_steps 以下の整数）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"total_steps または ratio の型が違う時（bool を含む）","ValueError":"total_steps が 1 未満、ratio が非有限、または 0 から 1 の範囲外の時"},
#  "補足":["ratio は repr の十進数で扱うため、0.29 × 100 は 29 になる"]}
def warmup_steps(total_steps: int, ratio: float) -> int:
    # 全歩数の型と値を確かめる。bool は整数とみなさない
    if isinstance(total_steps, bool) or not isinstance(total_steps, int):
        raise TypeError("total_steps は整数で指定してください")
    if total_steps < 1:
        raise ValueError("total_steps は 1 以上で指定してください")

    # 割合の型と値を確かめる
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio は数値で指定してください")
    if isinstance(ratio, float) and not math.isfinite(ratio):
        raise ValueError("ratio は有限な数で指定してください")
    if ratio < 0 or ratio > 1:
        raise ValueError("ratio は 0 以上 1 以下で指定してください")

    # 十進数のまま掛けて切り捨てる。二進の誤差で 1 歩減るのを避ける
    exact = Decimal(repr(ratio)) * total_steps
    steps = int(exact)

    # 全歩数を超えないように収める
    return min(steps, total_steps)
