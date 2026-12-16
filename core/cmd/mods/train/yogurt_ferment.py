# 保温の温度と乳の量からヨーグルトの発酵時間を時間で出す（U5214）。外部への通信・保存は行わない。
# 判断の記録（設計書に無い値を仮に決めた）:
#   - 保温の温度は 20 度以上 50 度以下の数とする。
#   - 乳の量は 0 より大きい数として確かめるだけで、時間の式には使わない（設計書の式に量の項が無いため）。
#   - 「温度が 1 度上がるごとに一割短くする」は、1 度ごとに 0.9 倍を掛ける（複利）として実装する。
#   - 結果は小数第一位で四捨五入する。
# {"責務":{"module":"保温の温度から発酵時間を時間で求める"},
#  "処理":["_check_number: 数値で範囲内か確かめる","yogurt_ferment: 基準 40 度の 8 時間に 0.9 の温度ごとの累乗を掛け、小数第一位に丸める"],
#  "補足":"温度が基準より低い時は時間が長くなる。"}
from decimal import Decimal, ROUND_HALF_UP


# 基準となる保温温度（摂氏）と、その時の発酵時間（時間）
REFERENCE_TEMP_C = 40
REFERENCE_HOURS = 8
# 1 度上がるごとに時間に掛ける割合（一割短くする）
PER_DEGREE_FACTOR = Decimal("0.9")


# {"責務":{"_check_number":"値が数値で、有限で、範囲内か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限か確かめる","下限と上限の範囲内か確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名","low":"下限","high":"上限（含む）"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、有限でない、範囲外の時は ValueError"}
def _check_number(value, name, low, high):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数にしてください")
    if value < low or value > high:
        raise ValueError(name + "は " + str(low) + " 以上 " + str(high) + " 以下にしてください")
    return value


# {"責務":{"yogurt_ferment":"保温の温度から発酵時間を時間で求める"},
#  "処理":["温度と乳の量を確かめる","温度差の回数だけ 0.9 を掛けて時間を出す","小数第一位に四捨五入する"],
#  "引数":{"temp_c":"保温の温度（摂氏、20 以上 50 以下）","milk_ml":"乳の量（ミリリットル、0 より大きい）"},
#  "戻り値":{"時間":"発酵の時間（小数第一位の時間）","単位":"時間"},
#  "エラー":"温度が範囲外、乳の量が 0 以下、または数値でない時は ValueError"}
def yogurt_ferment(temp_c, milk_ml):
    _check_number(temp_c, "保温の温度", 20, 50)
    _check_number(milk_ml, "乳の量", 0, float("inf"))
    if milk_ml <= 0:
        raise ValueError("乳の量は 0 より大きくしてください")

    # 基準温度からの差の回数だけ 0.9 を掛ける（温度が低い時は指数が負になり時間が延びる）
    steps = int(temp_c) - REFERENCE_TEMP_C
    hours = Decimal(REFERENCE_HOURS) * (PER_DEGREE_FACTOR ** steps)

    # 小数第一位に四捨五入する
    rounded = hours.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

    return {"時間": float(rounded), "単位": "時間"}
