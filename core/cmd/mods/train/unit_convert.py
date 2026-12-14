# 単位の換算（U1901）。長さ・質量・体積・面積・温度を、標準ライブラリだけで換算する。
# {"責務":{"module":"数値と単位の名前から別の単位への換算を行う純粋な関数を持つ（通信・保存はしない）"},
#  "処理":["基準単位への係数の表を持つ（長さは m、質量は g、体積は ml、面積は m2）","温度は加算を伴うため係数ではなく K を経由する関数で換算する","種類の違う単位・未知の単位・有限でない値を ValueError にする"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","通信":"なし"}}

import math


# 長さの係数（基準単位 m に対する値）。
# {"責務":{"LENGTH_TO_M":"長さの単位から m への係数"},
#  "処理":["1 inch は 2.54 cm、1 ft は 12 inch、1 yd は 3 ft、1 mile は 5280 ft"],
#  "引数":{},"戻り値":{},"副作用":{}}
LENGTH_TO_M = {
    "m": 1.0,
    "cm": 0.01,
    "mm": 0.001,
    "km": 1000.0,
    "inch": 0.0254,
    "ft": 0.3048,
    "yd": 0.9144,
    "mile": 1609.344,
}

# 質量の係数（基準単位 g に対する値）。
# {"責務":{"MASS_TO_G":"質量の単位から g への係数"},
#  "処理":["1 lb は 453.59237 g、1 oz は 1 lb の 1/16"],
#  "引数":{},"戻り値":{},"副作用":{}}
MASS_TO_G = {
    "g": 1.0,
    "kg": 1000.0,
    "lb": 453.59237,
    "oz": 453.59237 / 16.0,
}

# 体積の係数（基準単位 ml に対する値）。米国の計量カップ・小さじ・大さじを用いる。
# {"責務":{"VOLUME_TO_ML":"体積の単位から ml への係数"},
#  "処理":["1 l は 1000 ml","1 cup は米国の計量カップ（約 236.588 ml）、1 tsp は小さじ（約 4.929 ml）、1 tbsp は大さじ（約 14.787 ml）"],
#  "引数":{},"戻り値":{},"副作用":{}}
VOLUME_TO_ML = {
    "ml": 1.0,
    "l": 1000.0,
    "cup": 236.5882365,
    "tsp": 4.92892159375,
    "tbsp": 14.78676478125,
}

# 面積の係数（基準単位 m2 に対する値）。
# {"責務":{"AREA_TO_M2":"面積の単位から m2 への係数"},
#  "処理":["1 ha は 10000 m2","1 tatami は 1.62 m2（畳の標準的な大きさ）","1 sqft は 0.09290304 m2"],
#  "引数":{},"戻り値":{},"副作用":{}}
AREA_TO_M2 = {
    "m2": 1.0,
    "ha": 10000.0,
    "tatami": 1.62,
    "sqft": 0.09290304,
}

# 係数で換算する単位の表。キーは種類の名前、値は単位から基準単位への係数の表。
# {"責務":{"FACTOR_TABLES":"係数で換算できる種類と単位の対応"},
#  "処理":["長さ・質量・体積・面積の四つを持つ"],
#  "引数":{},"戻り値":{},"副作用":{}}
FACTOR_TABLES = {
    "length": LENGTH_TO_M,
    "mass": MASS_TO_G,
    "volume": VOLUME_TO_ML,
    "area": AREA_TO_M2,
}

# 温度の単位の一覧。温度は係数ではなく関数で K を経由して換算する。
# {"責務":{"TEMPERATURE_UNITS":"温度として扱う単位の名前"},
#  "処理":["C（摂氏）、F（華氏）、K（ケルビン）の三つ"],
#  "引数":{},"戻り値":{},"副作用":{}}
TEMPERATURE_UNITS = ("C", "F", "K")


# 摂氏・華氏・ケルビンの値をケルビンへ直す関数。
# {"責務":{"_temperature_to_k":"温度の値を単位ごとの式でケルビンへ換算する"},
#  "処理":["C は 273.15 を加える","F は (F - 32) × 5/9 に 273.15 を加える","K はそのまま返す"],
#  "引数":{"value":"温度の値（有限の数）","unit":"C・F・K のいずれか"},
#  "戻り値":{"型":"float","内容":"ケルビンの値"},
#  "副作用":{},"エラー":{"ValueError":"unit が C・F・K のいずれでもない時"}}
def _temperature_to_k(value, unit):
    if unit == "C":
        return value + 273.15
    if unit == "F":
        return (value - 32.0) * 5.0 / 9.0 + 273.15
    if unit == "K":
        return value
    raise ValueError("未知の温度の単位です: " + repr(unit))


# ケルビンの値を摂氏・華氏・ケルビンへ直す関数。
# {"責務":{"_k_to_temperature":"ケルビンの値を単位ごとの式で目的の温度へ換算する"},
#  "処理":["C は 273.15 を引く","F は (K - 273.15) × 9/5 に 32 を加える","K はそのまま返す"],
#  "引数":{"kelvin":"ケルビンの値（有限の数）","unit":"C・F・K のいずれか"},
#  "戻り値":{"型":"float","内容":"目的の単位の温度の値"},
#  "副作用":{},"エラー":{"ValueError":"unit が C・F・K のいずれでもない時"}}
def _k_to_temperature(kelvin, unit):
    if unit == "C":
        return kelvin - 273.15
    if unit == "F":
        return (kelvin - 273.15) * 9.0 / 5.0 + 32.0
    if unit == "K":
        return kelvin
    raise ValueError("未知の温度の単位です: " + repr(unit))


# 値が有限の数かを確かめ、float にして返す関数。
# {"責務":{"_finite_float":"換算の入力が NaN・無限大・数でないことを拒否する"},
#  "処理":["float に変換できない値は ValueError にする","NaN と無限大は ValueError にする"],
#  "引数":{"value":"換算する値"},
#  "戻り値":{"型":"float","内容":"有限の数"},
#  "副作用":{},"エラー":{"ValueError":"数でない・NaN・無限大の時"}}
def _finite_float(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError("換算する値は数である必要があります: " + repr(value))
    if not math.isfinite(number):
        raise ValueError("換算する値は有限の数である必要があります: " + repr(value))
    return number


# 単位が属する種類の名前を返す関数。
# {"責務":{"_kind_of":"単位の名前から、長さ・質量・体積・面積・温度のどれかを求める"},
#  "処理":["係数の表を順に探す","温度の単位ならば temperature を返す","どこにも無ければ ValueError にする"],
#  "引数":{"unit":"単位の名前"},
#  "戻り値":{"型":"str","内容":"length・mass・volume・area・temperature のいずれか"},
#  "副作用":{},"エラー":{"ValueError":"未知の単位の時"}}
def _kind_of(unit):
    for kind, table in FACTOR_TABLES.items():
        if unit in table:
            return kind
    if unit in TEMPERATURE_UNITS:
        return "temperature"
    raise ValueError("未知の単位です: " + repr(unit))


# 値を別の単位へ換算する関数（U1901）。
# {"責務":{"convert":"同じ種類の単位の間で、数値を換算する"},
#  "処理":["入力の値が有限の数か確かめる","両方の単位の種類を求め、種類が違えば拒否する","温度は K を経由して換算する","それ以外は基準単位を経由して係数で換算する","結果が有限の数であることを確かめて返す"],
#  "引数":{"value":"換算する値（有限の数）","src":"変換元の単位の名前","dst":"変換先の単位の名前"},
#  "戻り値":{"型":"float","内容":"dst の単位で表した値"},
#  "副作用":{},"エラー":{"ValueError":"値が有限の数でない・単位が未知・種類が違う・結果が有限でない時"}}
def convert(value, src, dst):
    number = _finite_float(value)
    src_kind = _kind_of(src)
    dst_kind = _kind_of(dst)
    if src_kind != dst_kind:
        raise ValueError("種類の違う単位は換算できません: " + repr(src) + " → " + repr(dst))

    if src_kind == "temperature":
        result = _k_to_temperature(_temperature_to_k(number, src), dst)
    else:
        table = FACTOR_TABLES[src_kind]
        result = number * table[src] / table[dst]  # 基準単位を経由して換算する

    if not math.isfinite(result):
        raise ValueError("換算の結果が有限の数になりません（桁が大きすぎます）")
    return result
