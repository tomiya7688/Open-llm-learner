# 判断: 純粋関数。副作用なし。
"""読み上げの速さを「N.N 倍速」の表示文字列にする純粋関数。"""

import math
from decimal import Decimal, ROUND_HALF_UP

# 読み上げの速さの許容範囲（倍）。仕様に範囲の記載が無いため、0.5〜2.0 倍を既定値として採る
VOICE_SPEED_MIN = 0.5
VOICE_SPEED_MAX = 2.0


# {"責務":"読み上げの速さ（倍率）を「N.N 倍速」の表示文字列にする","処理":["speed の型を確かめる（bool を含む）","speed が有限な数で 0.5 以上 2.0 以下か確かめる","小数第1位で四捨五入して「N.N 倍速」の形にする"],"引数":"speed（int または float。0.5 以上 2.0 以下の有限な数、bool 不可）","戻り値":"「N.N 倍速」形式の str","エラー":"int・float 以外（bool を含む）は TypeError、非有限または範囲外は ValueError","補足":"範囲は仕様に記載が無いため 0.5〜2.0 倍を既定値とした"}
def neo_chat_voice_speed_text(speed):
    # bool は int の部分類だが速さとして扱わず拒否する
    if isinstance(speed, bool) or not isinstance(speed, (int, float)):
        raise TypeError("speed は int か float で指定してください")
    # NaN や無限大は範囲の比較が意味を持たないので先に弾く
    if not math.isfinite(speed):
        raise ValueError("speed は有限な数である必要があります")
    if not (VOICE_SPEED_MIN <= speed <= VOICE_SPEED_MAX):
        raise ValueError("speed は 0.5 以上 2.0 以下である必要があります")
    # 小数第1位で四捨五入して表示する
    value = Decimal(str(speed)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return f"{value} 倍速"
