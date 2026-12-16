# 茶葉の種類と湯の温度から紅茶の蒸らし時間を秒で出す（U5212）。外部への通信・保存は行わない。
# 判断の記録（設計書に無い値を仮に決めた）:
#   - 茶葉の基準秒数: ダージリン 180 秒、アッサム 240 秒、ほうじ茶 20 秒。
#   - 湯温は 0 以上 100 以下の数とし、90 度より低い 1 度につき 2 秒を足す（端数は切り上げ）。
# {"責務":{"module":"茶葉の種類と湯温から蒸らし時間を秒で求める"},
#  "処理":["_check_temperature: 湯温が数値で 0 以上 100 以下か確かめる","tea_steep_time: 基準秒数に湯温の不足分を足す"],
#  "補足":"湯温が 90 度以上の時は基準秒数のまま返す。"}
import math


# 茶葉ごとの基準の蒸らし秒数
BASE_SECONDS = {"ダージリン": 180, "アッサム": 240, "ほうじ茶": 20}

# 湯温 90 度を基準とし、1 度低いごとに足す秒数
REFERENCE_TEMP_C = 90
SECONDS_PER_DEGREE = 2


# {"責務":{"_check_temperature":"湯温が数値で、0 以上 100 以下か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限かつ 0 以上 100 以下か確かめる"],
#  "引数":{"water_temp_c":"湯の温度（摂氏）"},
#  "戻り値":{"water_temp_c":"確かめた温度（そのまま返す）"},
#  "エラー":"数値でない、有限でない、範囲外の時は ValueError"}
def _check_temperature(water_temp_c):
    # bool は数値として扱わない
    if isinstance(water_temp_c, bool) or not isinstance(water_temp_c, (int, float)):
        raise ValueError("湯の温度は数値で指定してください")
    if water_temp_c != water_temp_c or water_temp_c in (float("inf"), float("-inf")):
        raise ValueError("湯の温度は有限の数にしてください")
    if water_temp_c < 0 or water_temp_c > 100:
        raise ValueError("湯の温度は 0 度以上 100 度以下にしてください")
    return water_temp_c


# {"責務":{"tea_steep_time":"茶葉の種類と湯温から紅茶の蒸らし時間を秒で求める"},
#  "処理":["湯温を範囲内か確かめる","茶葉の種類が既知か確かめる","基準秒数を取り、90 度より低い分の秒数を足す"],
#  "引数":{"tea_kind":"茶葉の種類（ダージリン・アッサム・ほうじ茶のいずれか）","water_temp_c":"湯の温度（摂氏、0 以上 100 以下）"},
#  "戻り値":{"秒":"蒸らす時間（整数の秒）","単位":"秒"},
#  "エラー":"茶葉の種類が不明、湯温が範囲外や数値でない時は ValueError"}
def tea_steep_time(tea_kind, water_temp_c):
    _check_temperature(water_temp_c)

    if tea_kind not in BASE_SECONDS:
        raise ValueError("茶葉の種類はダージリン・アッサム・ほうじ茶のいずれかにしてください")

    # 湯温が 90 度より低い分だけ秒数を足す（端数は切り上げて整数の秒にする）
    shortfall = max(0, REFERENCE_TEMP_C - water_temp_c)
    extra = math.ceil(shortfall * SECONDS_PER_DEGREE)

    return {"秒": BASE_SECONDS[tea_kind] + extra, "単位": "秒"}
