# Neo の比（0 より大きい有限の数）から「1:15」の形の文字列を作る純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 比は bool を除く int か float のみ受け付け、型が違えば TypeError にする
# 判断: 0 以下、NaN、無限大は ValueError にする
# 判断: 整数の値（15.0 や 15）は小数点を付けず「1:15」と書き、それ以外は小数第 1 位に丸めて「1:15.3」と書く
# 判断: 小数第 1 位に丸めて 0.0 になる小さい比（例: 0.04）も、仕様どおり「1:0.0」と書く

from __future__ import annotations

import math


# {"責務":{"ratio_text":"0 より大きい有限の数の比を「1:15」の形の文字列にする"},
#  "処理":["ratio が bool でなく int か float か確かめ、違えば TypeError にする","float なら NaN と無限大を除き、ValueError にする","0 以下なら ValueError にする","整数の値なら小数点なしの整数の文字列にする","それ以外は小数第 1 位に丸めた文字列にする","先頭に「1:」を付けて返す"],
#  "引数":{"ratio":"比の値（0 より大きい有限の数。例: 15.0 は「1:15」）"},
#  "戻り値":"「1:15」の形の文字列（整数なら小数点なし、それ以外は小数第 1 位まで）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"ratio が int でも float でもない時（bool・str を含む）","ValueError":"ratio が 0 以下、NaN、または無限大の時"},
#  "補足":["小数第 2 位以下は書式の丸め（四捨五入に準ずる）に従う"]}
def ratio_text(ratio: float) -> str:
    # 型を先に確かめる（bool は int の一種だが比としては不正なので除く）
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio は数値で指定してください")

    # float の NaN と無限大は比として意味が無いので拒否する
    if isinstance(ratio, float) and not math.isfinite(ratio):
        raise ValueError("ratio は有限の数で指定してください")

    # 0 より大きいことを確かめる
    if ratio <= 0:
        raise ValueError("ratio は 0 より大きい数で指定してください")

    # 整数の値は小数点を付けず、それ以外は小数第 1 位に丸める
    if isinstance(ratio, int) or float(ratio).is_integer():
        text = str(int(ratio))
    else:
        text = format(float(ratio), ".1f")
    return "1:" + text
