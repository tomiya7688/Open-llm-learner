# Neo の RAM 容量（GB）を「RAM 32.0GB」の一行の文字列にする純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 整数の 32 も受け入れ、小数第 1 位に丸めて表示する（bool は数値とみなさない）
# 判断: 0 は正常として「RAM 0.0GB」と表示し、負・NaN・無限大は ValueError にする
# 判断: 丸めは Python の書式指定（float の二進表現に基づく）に従い、独自の丸めはしない

import math


# {"責務":{"ram_line":"RAM 容量（GB）を「RAM 32.0GB」の形式の一行にする"},
#  "処理":["ram_gb が bool なら TypeError にする","ram_gb が int か float か確かめ、違えば TypeError にする","float に変換し、大きすぎて変換できなければ ValueError にする","有限でなければ ValueError にする","0 未満なら ValueError にする","小数第 1 位の「RAM 数値GB」の文字列にして返す"],
#  "引数":{"ram_gb":"RAM 容量（GB）。0 以上の有限な数"},
#  "戻り値":"「RAM 32.0GB」の形式の文字列",
#  "副作用":"なし",
#  "エラー":{"TypeError":"ram_gb が int/float でない時（bool を含む）","ValueError":"負、NaN、無限大、または float に変換できないほど大きい時"},
#  "補足":["表示だけに使い、容量の計算には使わない"]}
def ram_line(ram_gb: float) -> str:
    # bool は int の一種だが、容量としては数値とみなさない
    if isinstance(ram_gb, bool) or not isinstance(ram_gb, (int, float)):
        raise TypeError("ram_gb は数値で指定してください")

    # 表示のために float にそろえる。大きすぎる整数は変換できないので弾く
    try:
        value = float(ram_gb)
    except OverflowError:
        raise ValueError("ram_gb が大きすぎます")

    # 有限で 0 以上の値だけを受け付ける
    if not math.isfinite(value):
        raise ValueError("ram_gb は有限な数で指定してください")
    if value < 0:
        raise ValueError("ram_gb は 0 以上で指定してください")

    return "RAM " + format(value, ".1f") + "GB"
