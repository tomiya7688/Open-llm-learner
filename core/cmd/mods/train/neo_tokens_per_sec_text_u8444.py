# 判断: 毎秒トークン数は小数第 1 位に丸める（書式指定の既定の丸め）。bool は数値として扱わず TypeError とする。
import math


# {"責務": "生成トークン数と経過秒数から毎秒トークン数を日本語の表示にする", "処理": "tokens を seconds で割り、小数第 1 位にそろえて「NN.N トークン/秒」の形にする", "引数": {"tokens": "トークン数。0 以上の int（bool 不可）", "seconds": "経過秒数。0 より大きい有限な数（bool 不可）"}, "戻り値": "「NN.N トークン/秒」形式の str", "エラー": {"TypeError": "tokens が int でない、または seconds が数値でない（bool を含む）", "ValueError": "tokens が負、または seconds が 0 以下、または有限でない"}}
def neo_tokens_per_sec_text_u8444(tokens: int, seconds: float) -> str:
    # 型を先に確認する（bool は int と同じ扱いにしない）
    if isinstance(tokens, bool) or not isinstance(tokens, int):
        raise TypeError("tokens は int で指定してください")
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
        raise TypeError("seconds は数値で指定してください")
    # 値の範囲を確認する
    if tokens < 0:
        raise ValueError("tokens は 0 以上である必要があります")
    if not math.isfinite(seconds):
        raise ValueError("seconds は有限な値である必要があります")
    if seconds <= 0:
        raise ValueError("seconds は 0 より大きい必要があります")
    # 毎秒の数を小数第 1 位で表示する
    rate = tokens / seconds
    return f"{rate:.1f} トークン/秒"
