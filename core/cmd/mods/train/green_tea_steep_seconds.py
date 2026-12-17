# 緑茶の抽出時間を求める（U5507）。湯の温度（摂氏）から抽出の時間（秒）を整数で返す。
# 外部への通信・保存は行わない。純粋な関数。
# 判断: 湯温は 70〜100 度の整数とする（設計書の範囲）。戻り値は整数の秒（単位は秒）。
# {"責務":{"module":"湯の温度から緑茶の抽出時間（秒）を求める"},
#  "処理":["_check_water_temp: 湯温が整数で範囲の中か確かめる","green_tea_steep_seconds: 秒 = 120 + (100 − 湯温) × 4 を求める"],
#  "補足":"湯温が低いほど抽出に時間がかかる式になっている。"}

# 判断: 湯温の範囲は 70〜100 度（設計書の範囲）
_TEMP_MIN = 70
_TEMP_MAX = 100


# {"責務":{"_check_water_temp":"湯温が整数で、70〜100 度の範囲に入っているかを確かめる"},
#  "処理":["bool を除く整数であるか確かめる","範囲の外なら拒否する"],
#  "引数":{"water_temp":"湯の温度（摂氏）"},
#  "戻り値":{"water_temp":"確かめた湯温（整数）"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def _check_water_temp(water_temp):
    # bool は int の一種だが、真偽値を温度として受け取らない
    if isinstance(water_temp, bool) or not isinstance(water_temp, int):
        raise ValueError("湯の温度は整数（摂氏）で指定してください")
    if water_temp < _TEMP_MIN or water_temp > _TEMP_MAX:
        raise ValueError(f"湯の温度は {_TEMP_MIN} 以上 {_TEMP_MAX} 以下で指定してください")
    return water_temp


# {"責務":{"green_tea_steep_seconds":"湯の温度から緑茶の抽出時間（秒）を求める"},
#  "処理":["湯温を範囲の中で確かめる","秒 = 120 + (100 − 湯温) × 4 を計算する"],
#  "引数":{"water_temp":"湯の温度（摂氏、整数、70〜100）"},
#  "戻り値":{"seconds":"抽出の時間（秒、整数）"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def green_tea_steep_seconds(water_temp):
    water_temp = _check_water_temp(water_temp)
    # 基準の 120 秒に、100 度からの温度差ぶんを 1 度あたり 4 秒で足す
    return 120 + (100 - water_temp) * 4
