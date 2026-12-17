# 判断: 秒数は小数第2位で表示する。0 以下と有限でない値は ValueError、型違い（bool を含む）は TypeError とする。
import math


# {"責務": "1 バッチの秒数を一行の日本語にする", "処理": "秒数が 0 より大きいことを確かめ、小数第2位で「0.42 秒/バッチ」の形にする", "引数": {"seconds": "1 バッチの秒数（float。int も可）。0 より大きい有限の値"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "seconds が数値でない（bool を含む）", "ValueError": "seconds が 0 以下、または有限でない"}}
def batch_time_text(seconds: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
        raise TypeError("seconds は数値で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(float(seconds)):
        raise ValueError("seconds は有限な値である必要があります")
    if seconds <= 0:
        raise ValueError("seconds は 0 より大きい必要があります")
    return f"{float(seconds):.2f} 秒/バッチ"
