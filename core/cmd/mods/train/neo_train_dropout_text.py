# 判断: 純粋関数。副作用なし。
"""ドロップアウトの割合（float）を「脱落 N%」の表示文字列にする純粋関数。"""

import math


_MIN_RATE = 0.0
_MAX_RATE = 0.5


# {"責務":"ドロップアウトの割合を「脱落 N%」の表示文字列にする","処理":["値が数（bool を除く）かを確かめる","0.0 以上 0.5 以下の範囲外や NaN は拒否する","割合を百分率にして「脱落 」と「%」で囲む"],"引数":{"rate":"ドロップアウトの割合（float、0.0 以上 0.5 以下）"},"戻り値":"「脱落 N%」形式の str（百分率、小数は必要な桁だけ）","エラー":"数でない時（bool を含む）は TypeError、範囲外・NaN は ValueError"}
def neo_train_dropout_text(rate):
    # bool は int の一種だが、割合の値としては扱わず拒否する
    if isinstance(rate, bool) or not isinstance(rate, (int, float)):
        raise TypeError("ドロップアウトの割合は float で指定してください")
    # 範囲外と NaN は表示せずに拒否する
    if not (_MIN_RATE <= rate <= _MAX_RATE):
        raise ValueError("ドロップアウトの割合は 0.0 以上 0.5 以下にしてください")
    # 浮動小数の誤差（0.07 × 100 など）を丸めてから表示する
    percent = format(round(float(rate) * 100, 6), "g")
    return f"脱落 {percent}%"
