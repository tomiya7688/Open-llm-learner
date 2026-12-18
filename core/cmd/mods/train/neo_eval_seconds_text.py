# 判断: 純粋関数。副作用なし。
# 評価にかかった時間（秒）を「m 分 ss 秒」の文にする。外部への通信・保存は行わない。

import math


# {"責務":"評価にかかった時間（秒）を「m 分 ss 秒」の文にする","処理":"型と値を確かめ、秒を四捨五入して整数にし、分と秒に分けて文を組み立てる","引数":"seconds: float 0 以上（評価にかかった秒数）","戻り値":"「m 分 ss 秒」の文（str）","エラー":"型が違う時（bool と int を含む）は TypeError、負・非有限の値は ValueError"}
def neo_eval_seconds_text(seconds):
    # bool と int は秒数として扱わず、float だけを受け付ける
    if isinstance(seconds, bool) or not isinstance(seconds, float):
        raise TypeError("seconds は float で指定してください")
    # 負の値と、無限大や NaN は時間として扱わない
    if not math.isfinite(seconds) or seconds < 0:
        raise ValueError("seconds は 0 以上の有限な値で指定してください")
    # 小数の秒は四捨五入して、整数の秒にそろえる
    total = int(seconds + 0.5)
    minutes, rest = divmod(total, 60)
    return f"{minutes} 分 {rest:02d} 秒"
