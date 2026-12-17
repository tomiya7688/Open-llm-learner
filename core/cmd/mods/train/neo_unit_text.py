# 判断: 秒数は int と float を受け付けて float に直し、有限かつ正でなければ ValueError。歩数は int のみ受け付け、正でなければ ValueError。bool と文字列などは TypeError。表示は小数第 1 位に丸める。
"""一歩の秒数と一日の歩数から、日本語の一行の文字列を作るモジュール。外部接続・ファイル書き込み・GUI は行わない。"""

import math


# {"責務": "一歩の秒数と一日の歩数を日本語の一行の文字列にする", "処理": "秒数を小数第 1 位に整形し、歩数と合わせて「一歩 X 秒、一日 Y 歩」の形にする", "引数": "seconds: 一歩の秒数（int か float、有限かつ正）。steps_per_day: 一日の歩数（int、正）", "戻り値": "「一歩 1.5 秒、一日 57600 歩」の形の str", "エラー": "bool を含む型違いは TypeError。秒数が無限大・NaN・0 以下、歩数が 0 以下の場合は ValueError", "補足": "秒数が極端に小さく表示上 0.0 になる値も正の値として受け付ける"}
def unit_line(seconds: float, steps_per_day: int) -> str:
    # 型の確認：bool は数値として扱わず拒否する
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
        raise TypeError("seconds は int か float である必要があります")
    if isinstance(steps_per_day, bool) or not isinstance(steps_per_day, int):
        raise TypeError("steps_per_day は int である必要があります")
    # 秒数は float に揃えてから、有限かつ正であることを確かめる
    value = float(seconds)
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"seconds は有限かつ正の値である必要があります: {seconds!r}")
    # 歩数は正の整数であることを確かめる
    if steps_per_day <= 0:
        raise ValueError(f"steps_per_day は正の整数である必要があります: {steps_per_day!r}")
    return f"一歩 {value:.1f} 秒、一日 {steps_per_day} 歩"
