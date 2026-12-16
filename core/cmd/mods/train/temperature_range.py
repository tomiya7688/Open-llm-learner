# 寒暖差の集計（U4813）。日ごとの最高と最低の気温（摂氏）から、日ごとの差と最大の差とその日を求める。
# 外部への通信・ファイルの読み書き・GPU は使わない。
# 判断: 日は 1 日目から始まる番号で返す。最大の差が同じ日が複数ある時は、最初の日を返す。
#       入力は (最高, 最低) の組の一覧とし、一覧が空の時は ValueError とする。
import math
from decimal import Decimal


# {"責務":{"_to_decimal":"数値を検査し、誤差の少ない Decimal に変換する"},
#  "処理":["bool・文字列・None を拒否する","nan と inf を拒否する","str() を経由して Decimal にする"],
#  "引数":{"value":"検査する値","name":"エラー文に使う項目名"},
#  "戻り値":{"Decimal":"検査済みの値"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _to_decimal(value, name):
    # bool は int の一種だが、数値の指定としては拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数で指定してください")
    return Decimal(str(value))


# {"責務":{"temperature_range":"日ごとの気温の差と、最大の差とその日を求める"},
#  "処理":["一覧が空でないか確かめる","各日の最高と最低を検査し、最高が最低より低ければ拒否する","各日の差を求める","最大の差と、その日（1 日目から数える）を選ぶ"],
#  "引数":{"days":"(最高, 最低) の組の一覧。最高と最低は摂氏の数"},
#  "戻り値":{"dict":"{\"日ごとの差\": 各日の差の一覧, \"最大の差\": 最大の差, \"最大の日\": その日の番号（1 から）}"},
#  "副作用":"なし",
#  "エラー":"一覧が空、組の形が違う、数値でない、または最高が最低より低い時は ValueError"}
def temperature_range(days):
    if not isinstance(days, (list, tuple)) or len(days) == 0:
        raise ValueError("日ごとの気温は一つ以上の (最高, 最低) の組で指定してください")
    differences = []
    max_difference = None
    max_day = None
    for day_number, pair in enumerate(days, start=1):
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError(f"{day_number} 日目は最高と最低の二つで指定してください")
        high = _to_decimal(pair[0], f"{day_number} 日目の最高気温")
        low = _to_decimal(pair[1], f"{day_number} 日目の最低気温")
        if high < low:
            raise ValueError(f"{day_number} 日目は最高が最低より低くなっています")
        difference = high - low
        differences.append(float(difference))
        # 同じ差の日が続いても、最初の日を残す（厳密に大きい時だけ入れ替える）
        if max_difference is None or difference > max_difference:
            max_difference = difference
            max_day = day_number
    return {
        "日ごとの差": differences,
        "最大の差": float(max_difference),
        "最大の日": max_day,
    }
