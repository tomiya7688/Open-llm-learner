# 判断: 秒数は bool・非数・非有限・0 以下を拒否し、丸めは正の値の四捨五入（0.5 は切り上げ）、表記は 3 桁区切りの整数にする。
"""毎秒スループットの表示行を作る純粋関数。"""

import math


# {
#   "責務": "トークン数と処理秒数から「毎秒 N トークン」の表示行を作る",
#   "処理": "tokens を秒数で割り、四捨五入して整数にし、3 桁区切りで一行の文字列に整える",
#   "引数": {
#     "tokens": "処理したトークン数（int、0 以上、bool 不可）",
#     "seconds": "処理にかかった秒数（有限の int または float、0 より大きい、bool 不可）"
#   },
#   "戻り値": "例: 毎秒 1,234 トークン という一行（str）",
#   "エラー": {
#     "TypeError": "tokens が int でない、または seconds が数でない（bool を含む）",
#     "ValueError": "tokens が負、seconds が非有限（inf や nan）、または seconds が 0 以下"
#   }
# }
def throughput_line(tokens: int, seconds: float) -> str:
    # 型を先に検査する（bool は数値とみなさない）
    if isinstance(tokens, bool) or not isinstance(tokens, int):
        raise TypeError("tokens は int である必要があります")
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
        raise TypeError("seconds は数である必要があります")

    # 値の範囲を検査する
    if tokens < 0:
        raise ValueError("tokens は 0 以上である必要があります")
    if not math.isfinite(seconds):
        raise ValueError("seconds は有限の数である必要があります")
    if seconds <= 0:
        raise ValueError("seconds は 0 より大きい必要があります")

    # 非負の値なので floor(x + 0.5) で四捨五入（0.5 は切り上げ）する
    rate = math.floor(tokens / float(seconds) + 0.5)
    return f"毎秒 {rate:,} トークン"
