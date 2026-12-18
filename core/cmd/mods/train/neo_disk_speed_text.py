# 判断: 速度は int と float の 0 より大きい有限な数だけを受け付け、表示は小数第 1 位に丸める。bool は数値として扱わない。
import math


# {"責務": "ディスクの読み書き速度を日本語の表示文字列にする", "処理": "速度が数値で 0 より大きく有限であることを確かめ、小数第 1 位の MB/秒 表記にする", "引数": {"mb_per_sec": "読み書き速度（MB/秒）。0 より大きい有限な int または float"}, "戻り値": "「NN.N MB/秒」の形の文字列", "エラー": {"TypeError": "mb_per_sec が数値でない（bool を含む）", "ValueError": "mb_per_sec が 0 以下、または有限でない"}}
def neo_disk_speed_text(mb_per_sec: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(mb_per_sec, bool) or not isinstance(mb_per_sec, (int, float)):
        raise TypeError("mb_per_sec は数値で指定してください")
    # 値の範囲を確認する（0 より大きく有限である必要がある）
    if not math.isfinite(mb_per_sec) or mb_per_sec <= 0:
        raise ValueError("mb_per_sec は 0 より大きい有限な値である必要があります")
    # 小数第 1 位に丸めて表示する
    return f"{mb_per_sec:.1f} MB/秒"
