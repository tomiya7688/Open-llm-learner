# 塩水の濃度（U5019）。水の量と目標の塩分の割合から、加える塩の量（グラム）を求める。
# 外部への通信・ファイルの読み書きは行わない。
# {"責務":{"module":"水の量と目標の塩分の割合から、加える塩の量を求める"},
#  "処理":["_check_water_grams: 水の量が数値で有限かつ 0 以上かを確かめる","_check_ratio_percent: 割合が数値で、0 より大きく 25 以下かを確かめる","brine_salt_ratio: 水の重さに割合を掛けて塩の量を求め、小数第一位で丸める"],
#  "補足":"判断（仮）: 水の量は重さ（グラム）として扱い、1 ミリリットルを 1 グラムとみなさない。割合は百分率（パーセント）で、塩の量は水の重さに割合を百で割った値を掛けて求める。割合の上限は 25 パーセントとする。単位はグラム。"}

import math


# {"責務":{"_check_water_grams":"水の量が数値で有限かつ 0 以上かを確かめる"},
#  "処理":["bool を含む数値以外を拒否する","nan や無限大を拒否する","負の値を拒否する"],
#  "引数":{"water_grams":"水の量（グラム）"},
#  "エラー":"数値でない、有限でない、または負の時は ValueError"}
def _check_water_grams(water_grams):
    # bool は数値として扱わない
    if isinstance(water_grams, bool) or not isinstance(water_grams, (int, float)):
        raise ValueError("水の量は数値で指定してください")
    if not math.isfinite(water_grams):
        raise ValueError("水の量は有限の数値で指定してください")
    if water_grams < 0:
        raise ValueError("水の量は 0 以上で指定してください")


# {"責務":{"_check_ratio_percent":"割合が数値で、0 より大きく 25 以下かを確かめる"},
#  "処理":["bool を含む数値以外を拒否する","nan や無限大を拒否する","0 以下、または 25 を超える値を拒否する"],
#  "引数":{"ratio_percent":"目標の塩分の割合（パーセント）"},
#  "エラー":"数値でない、有限でない、0 以下、または 25 を超える時は ValueError"}
def _check_ratio_percent(ratio_percent):
    # bool は数値として扱わない
    if isinstance(ratio_percent, bool) or not isinstance(ratio_percent, (int, float)):
        raise ValueError("割合は数値で指定してください")
    if not math.isfinite(ratio_percent):
        raise ValueError("割合は有限の数値で指定してください")
    if ratio_percent <= 0 or ratio_percent > 25:
        raise ValueError("割合は 0 より大きく 25 以下で指定してください")


# {"責務":{"brine_salt_ratio":"水の量と目標の塩分の割合から、加える塩の量（グラム）を求める"},
#  "処理":["水の量と割合を確かめる","水の重さに割合を百で割った値を掛けて塩の量を求める","小数第一位で丸めて表示の文を作る"],
#  "引数":{"water_grams":"水の量（グラム）、0 以上","ratio_percent":"目標の塩分の割合（パーセント）、0 より大きく 25 以下"},
#  "戻り値":{"salt_grams":"加える塩の量（グラム、小数第一位）","unit":"単位（グラム）","text":"表示の文"},
#  "エラー":"水の量が負、または割合が範囲外の時は ValueError"}
def brine_salt_ratio(water_grams, ratio_percent):
    _check_water_grams(water_grams)
    _check_ratio_percent(ratio_percent)
    # 水の重さに割合を掛けて、塩の量を求める（割合はパーセントなので百で割る）
    salt = round(water_grams * ratio_percent / 100, 1)
    text = "加える塩は " + format(salt, ".1f") + " グラム"
    return {"salt_grams": salt, "unit": "グラム", "text": text}
