#!/usr/bin/env python3
# 梅シロップに必要な砂糖の量を求める純粋な計算。外部接続・ファイル入出力・GPU は使わない。
# 設計書に具体値が無いため、次の値を仮に決めた（後で設計書へ反映する）。
#   - 砂糖の割合: 五割から十割までを、十分の一の整数（5 から 10）で受け取る
#   - 梅の重さ: 1 g 以上 100000 g 以下の整数（グラム）
#   - 砂糖の量は梅の重さに割合を掛けて十で割り、切り捨てで整数グラムにする
# {"責務":{"plum_syrup_sugar":"梅の重さと砂糖の割合から、砂糖の量（グラム）を求める"},
#  "処理":["入力を検査する","梅の重さに割合を掛けて十で割り、切り捨てで整数グラムにする","表示用の文字列を作る"],
#  "引数":[],"戻り値":[],"副作用":{}}

# 砂糖の割合（十分の一の単位）の許容範囲。5 は五割、10 は十割
RATIO_MIN_TENTHS = 5
RATIO_MAX_TENTHS = 10
# 梅の重さ（グラム）の許容範囲
PLUM_MIN_GRAMS = 1
PLUM_MAX_GRAMS = 100000


# {"責務":{"_check_int_in_range":"値が範囲内の整数であることを検査する"},"処理":["bool を除外して int か確かめる","範囲内か確かめる"],"引数":{"name":"引数名（エラー文に使う）","value":"検査する値","low":"許容の下限","high":"許容の上限"},"戻り値":{"なし":"検査に通れば何も返さない"},"副作用":{},"エラー":{"ValueError":"整数でない、または範囲外の時"},"補足":["真偽値は整数として扱わない"]}
def _check_int_in_range(name, value, low, high):
    # 真偽値は int の部分型なので、先に除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")
    if not (low <= value <= high):
        raise ValueError(f"{name} は {low} 以上 {high} 以下で指定してください")


# {"責務":{"plum_syrup_sugar":"梅の重さと砂糖の割合から、砂糖の量（グラム）を求める"},"処理":["梅の重さを検査する","砂糖の割合を検査する","梅の重さに割合を掛けて十で割り、切り捨てで整数グラムにする","表示用の文字列を作る"],"引数":{"plum_grams":"梅の重さ（グラム、1 以上 100000 以下の整数）","ratio_tenths":"砂糖の割合（十分の一の単位、5 から 10 の整数。5 は五割、10 は十割）"},"戻り値":{"sugar_grams":"砂糖の量（グラム、整数）","display":"表示用の文字列"},"副作用":{},"エラー":{"ValueError":"梅の重さまたは砂糖の割合が整数でない、または範囲外の時"},"補足":["整数の割り算（//）で切り捨てるため、浮動小数点の誤差は入らない"]}
def plum_syrup_sugar(plum_grams, ratio_tenths):
    # 梅の重さと割合が正しい整数かを先に確かめる
    _check_int_in_range("plum_grams", plum_grams, PLUM_MIN_GRAMS, PLUM_MAX_GRAMS)
    _check_int_in_range("ratio_tenths", ratio_tenths, RATIO_MIN_TENTHS, RATIO_MAX_TENTHS)
    # 梅の重さに割合を掛けて十で割り、切り捨てで整数グラムにする
    sugar_grams = plum_grams * ratio_tenths // 10
    # 表示用の文字列を作る
    display = f"砂糖 {sugar_grams} グラム（梅 {plum_grams} グラム）"
    return {"sugar_grams": sugar_grams, "display": display}
