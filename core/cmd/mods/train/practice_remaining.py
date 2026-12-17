# 練習の残り時間と達成率を求める（U5320）。目標の時間と練習した時間から残りと達成率を出す。
# 判断: 目標の上限は一日の分数 1440 とし、練習の時間は 0 以上（上限なし）とする。表示は分とパーセントの形。
# {"責務":{"module":"目標と練習の時間（分）から残りの時間と達成率を求める"},
#  "処理":["_check_minutes: 整数の範囲を検査する","practice_remaining: 残り = 目標−練習（0 未満なら 0）、達成率を小数第一位に四捨五入して上限 100 にする"],
#  "補足":"計算は Decimal で行い、外部への通信・保存は行わない。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_minutes":"分の入力が整数で範囲内か検査する"},
#  "処理":["bool と非整数を拒否する","下限と上限の範囲を検査する"],
#  "引数":{"value":"検査する値","name":"項目名（エラー文に使う）","low":"下限","high":"上限（None なら上限なし）"},
#  "戻り値":{"int":"検査を通った整数"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def _check_minutes(value, name, low, high):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name}は整数の分で指定してください")
    if value < low or (high is not None and value > high):
        raise ValueError(f"{name}は{low}以上の範囲で指定してください")
    return value


# {"責務":{"practice_remaining":"目標と練習の時間から残りの時間と達成率を求める"},
#  "処理":["目標と練習の時間を検査する","残り = 目標−練習 を求め、0 未満なら 0 にする","達成率 = 練習÷目標×100 を小数第一位に四捨五入し、上限を 100 にする","表示用の文字列を作る"],
#  "引数":{"target_min":"目標の時間（分、1〜1440）","practiced_min":"練習した時間（分、0 以上）"},
#  "戻り値":{"残り分":"残りの時間（分、整数）","達成率":"達成率（パーセント、小数第一位、上限 100）","表示":"例: 「残り 30 分、達成率 50.0%」"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def practice_remaining(target_min, practiced_min):
    target_min = _check_minutes(target_min, "目標の時間", 1, 1440)
    practiced_min = _check_minutes(practiced_min, "練習した時間", 0, None)

    # 残りは 0 未満にしない
    remaining = max(target_min - practiced_min, 0)
    # 達成率を小数第一位に四捨五入し、上限は 100
    rate = (Decimal(practiced_min) / Decimal(target_min) * 100).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    rate = min(rate, Decimal(100))

    return {
        "残り分": remaining,
        "達成率": float(rate),
        "表示": f"残り {remaining} 分、達成率 {rate}%",
    }
