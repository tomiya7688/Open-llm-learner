# 割合と幅から、『[####------]』の形の進捗の棒を作る純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 割合は int か float（bool を除く）で、有限かつ 0 以上 100 以下だけを受け付ける。#の数は四捨五入（0.5 は切り上げ）し、width と同じ長さの棒にする。

from __future__ import annotations

import math
from decimal import Decimal, ROUND_HALF_UP


# 棒の塗りつぶし文字と空き文字
FILL_CHAR = "#"
EMPTY_CHAR = "-"


# {"責務":{"percent_bar":"割合と幅から、#と-で作った進捗の棒の文字列を作る"},"処理":["percent が int か float（bool を除く）か確かめ、違えば TypeError にする","percent が有限で 0 以上 100 以下か確かめ、違えば ValueError にする","width が int（bool を除く）か確かめ、違えば TypeError にする","width が 1 以上か確かめ、違えば ValueError にする","percent * width / 100 を小数第 1 位で四捨五入（0.5 は切り上げ）して # の数にする","# の数と -（width から # を引いた数）を並べ、[ ] で囲んで返す"],"引数":{"percent":"割合（有限な数で 0 以上 100 以下）","width":"棒の長さ（1 以上の int）"},"戻り値":{"bar":"例『[####------]』の形の文字列（中身の長さは width）"},"副作用":"なし","エラー":{"TypeError":"percent または width が数・int でない時（bool を含む）","ValueError":"percent が NaN・無限大・0 未満・100 超の時、または width が 1 未満の時"},"補足":["例: (40, 10) は『[####------]』になる"]}
def percent_bar(percent: float, width: int) -> str:
    # 割合の型を確かめる（bool は数値とみなさない）
    if isinstance(percent, bool) or not isinstance(percent, (int, float)):
        raise TypeError("percent は数で指定してください")

    # 割合が有限で 0〜100 の範囲か確かめる
    if not math.isfinite(percent):
        raise ValueError("percent は有限な数で指定してください")
    if percent < 0 or percent > 100:
        raise ValueError("percent は 0 以上 100 以下で指定してください")

    # 幅の型と範囲を確かめる
    if isinstance(width, bool) or not isinstance(width, int):
        raise TypeError("width は整数で指定してください")
    if width < 1:
        raise ValueError("width は 1 以上で指定してください")

    # 二進の誤差を避けるため、文字列から Decimal を作って # の数を求める
    exact = Decimal(str(percent)) * Decimal(width) / Decimal(100)
    # 小数第 1 位で四捨五入し（0.5 は切り上げ）、# の数にする
    filled = int(exact.quantize(Decimal("1"), rounding=ROUND_HALF_UP))

    # 割合の上限は width に対応するので、念のため範囲内に収める
    filled = max(0, min(width, filled))

    # # と - を並べ、角括弧で囲んで返す
    return "[" + FILL_CHAR * filled + EMPTY_CHAR * (width - filled) + "]"
