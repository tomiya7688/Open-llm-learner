# テンポから練習の時間を求める（U4405）。テンポ（BPM）・一小節の拍数・小節数から、かかる秒を求める。
# 外部への通信・保存は行わない。拍は四分音符を単位とし、テンポは一分あたりの拍数とする。
# {"責務":{"module":"テンポと拍子・小節数から、練習にかかる秒を求める"},
#  "処理":["_check_positive_number: テンポが 0 より大きい有限の数か検査する","_check_count: 拍数と小節数が整数の条件を満たすか検査する","bars_to_seconds: 総拍数を求め、テンポで秒に換算する"],
#  "補足":"例: テンポ 120、四分の四拍子（一小節 4 拍）を 4 小節なら、16 拍で 8 秒。"}

import math


# {"責務":{"_check_positive_number":"テンポが 0 より大きい有限の数か検査する"},
#  "引数":{"bpm":"テンポ（一分あたりの拍数）"},
#  "エラー":"数でない、bool、nan、無限大、または 0 以下の時は ValueError"}
def _check_positive_number(bpm):
    if isinstance(bpm, bool) or not isinstance(bpm, (int, float)):
        raise ValueError("テンポは数で指定してください")
    if math.isnan(bpm) or math.isinf(bpm):
        raise ValueError("テンポは有限の数で指定してください")
    if bpm <= 0:
        raise ValueError("テンポは正の数で指定してください")


# {"責務":{"_check_count":"拍数または小節数が整数の条件を満たすか検査する"},
#  "引数":{"value":"検査する値","minimum":"許す最小の値","name":"エラーに出す項目名"},
#  "エラー":"整数でない、bool、または最小値より小さい時は ValueError"}
def _check_count(value, minimum, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(name + "は整数で指定してください")
    if value < minimum:
        raise ValueError(name + "は " + str(minimum) + " 以上で指定してください")


# {"責務":{"bars_to_seconds":"テンポと一小節の拍数、小節数から、かかる秒を求める"},
#  "処理":["テンポ・一小節の拍数・小節数を検査する","小節数と一小節の拍数から総拍数を求める","総拍数をテンポで割り、秒に換算する"],
#  "引数":{"bpm":"テンポ（正の数）","beats_per_bar":"一小節の拍数（1 以上の整数）","bars":"小節数（0 以上の整数）"},
#  "戻り値":{"秒":"かかる秒（float）"},
#  "エラー":"テンポが正の数でない、拍数または小節数が不正な時は ValueError"}
def bars_to_seconds(bpm, beats_per_bar, bars):
    _check_positive_number(bpm)
    _check_count(beats_per_bar, 1, "一小節の拍数")
    _check_count(bars, 0, "小節数")

    # 総拍数を求め、一分（60 秒）あたりのテンポで秒に換算する
    total_beats = beats_per_bar * bars
    return total_beats * 60 / bpm
