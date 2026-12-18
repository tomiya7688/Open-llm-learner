# 判断: 純粋関数。副作用なし。
"""待ち時間（ミリ秒）を表示文字列にする純粋関数。"""

from decimal import Decimal, ROUND_HALF_UP


# {"責務":"待ち時間（ミリ秒）を「N 秒」の表示文字列にする","処理":"ミリ秒を秒に換算し小数第1位で四捨五入して「N 秒」の形にする","引数":"ms（int、0以上のミリ秒）","戻り値":"「N 秒」形式の str（小数第1位まで）","エラー":"int 以外（bool を含む）は TypeError、0未満は ValueError"}
def neo_agent_backoff_ms_text(ms):
    # bool は int の部分類だが数値として扱わず拒否する
    if isinstance(ms, bool) or not isinstance(ms, int):
        raise TypeError("ms は int である必要があります")
    if ms < 0:
        raise ValueError("ms は 0 以上である必要があります")
    # 小数第1位で四捨五入する（0.05 は 0.1 になる）
    seconds = (Decimal(ms) / Decimal(1000)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return f"{seconds} 秒"
