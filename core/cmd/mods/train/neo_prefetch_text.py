# 判断: 的中率は int と float を受け付け（整数の 0 と 1 も数値として扱う）、有限かつ 0.0〜1.0 の範囲外は ValueError。bool と文字列などは TypeError。表示は小数第 1 位の百分率に丸める。
"""先読みの的中率を、日本語の一行の文字列にするモジュール。外部接続・ファイル書き込み・GUI は行わない。"""

import math


# {"責務": "先読みの的中率を日本語の一行の百分率の文字列にする", "処理": "的中率を 100 倍して小数第 1 位に整形し、「先読みの的中率: X%」の形にする", "引数": "rate: 的中率（int か float、有限かつ 0.0〜1.0）", "戻り値": "「先読みの的中率: 83.3%」の形の str", "エラー": "bool を含む型違いは TypeError。NaN・無限大・0.0 未満・1.0 より大きい値は ValueError", "補足": "外部への接続や書き込みは行わない純粋関数"}
def hit_rate_line(rate: float) -> str:
    # 型の確認：bool は数値として扱わず拒否する
    if isinstance(rate, bool) or not isinstance(rate, (int, float)):
        raise TypeError("rate は int か float である必要があります")
    value = float(rate)
    # 有限かつ 0.0〜1.0 の範囲であることを確かめる
    if not math.isfinite(value) or not (0.0 <= value <= 1.0):
        raise ValueError(f"rate は 0.0 以上 1.0 以下の有限な値である必要があります: {rate!r}")
    return f"先読みの的中率: {value * 100:.1f}%"
