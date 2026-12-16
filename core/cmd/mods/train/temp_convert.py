# 温度の単位を換算する（U4402）。摂氏（C）・華氏（F）・ケルビン（K）の相互換算を行う。
# 外部への通信・保存は行わない。計算は float で行い、丸めはしない。
# {"責務":{"module":"摂氏・華氏・ケルビンの温度を換算し、絶対零度より低い値を拒否する"},
#  "処理":["_check_number: 数値（bool と nan・無限大を除く）を検査する","_check_unit: 単位が C・F・K のいずれかか検査する","convert_temperature: 絶対零度を確かめ、他の二つの単位の温度を求める"],
#  "補足":"絶対零度は摂氏 -273.15 度、華氏 -459.67 度、ケルビン 0 K。"}

# 単位ごとの絶対零度（その単位での下限）
_ABSOLUTE_ZERO = {"C": -273.15, "F": -459.67, "K": 0.0}


# {"責務":{"_check_number":"温度が有限の実数か検査する"},
#  "引数":{"value":"検査する値"},
#  "エラー":"数でない、bool、nan、無限大の時は ValueError"}
def _check_number(value):
    # bool は int の一種なので、温度としては拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("温度は数で指定してください")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError("温度は有限の数で指定してください")


# {"責務":{"_check_unit":"単位が C・F・K のいずれかか検査する"},
#  "引数":{"unit":"単位の文字列"},
#  "エラー":"C・F・K 以外の時は ValueError"}
def _check_unit(unit):
    if unit not in _ABSOLUTE_ZERO:
        raise ValueError("単位は C・F・K のいずれかで指定してください")


# {"責務":{"convert_temperature":"指定した単位の温度を、他の二つの単位の温度に換算する"},
#  "処理":["温度と単位を検査する","絶対零度より低ければ拒否する","摂氏を基準にして、華氏とケルビンを求める"],
#  "引数":{"value":"温度（数）","unit":"単位（C・F・K のいずれか）"},
#  "戻り値":{"辞書":"単位をキーにして、入力と異なる二つの単位の温度を入れた辞書（float）"},
#  "エラー":"温度が数でない、単位が不正、または絶対零度より低い時は ValueError"}
def convert_temperature(value, unit):
    _check_number(value)
    _check_unit(unit)

    # 絶対零度より低い値は物理的にありえないので拒否する
    if value < _ABSOLUTE_ZERO[unit]:
        raise ValueError("絶対零度より低い温度は指定できません")

    # 入力を一度摂氏に直してから、それぞれの単位へ換算する
    if unit == "C":
        celsius = float(value)
    elif unit == "F":
        celsius = (float(value) - 32) * 5 / 9
    else:
        celsius = float(value) - 273.15

    fahrenheit = celsius * 9 / 5 + 32
    kelvin = celsius + 273.15

    # 入力の単位を除き、他の二つの単位の温度を返す
    results = {"C": celsius, "F": fahrenheit, "K": kelvin}
    del results[unit]
    return results
