# 登山の所要時間の目安を求める（U4712）。距離と標高差を受け取り、所要時間を分で返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"距離と標高差から登山の所要時間の目安（分）を求める"},
#  "処理":["_check_number: 数値として有効か確かめる","hike_minutes: 平地の速さと登りの換算を足し、分に丸める"],
#  "補足":"判断: ナイスミスの規則を用いる。平地は時速 5 km、登りは 600 m ごとに 1 時間を足す。結果は四捨五入して整数の分にする。距離は 0 より大きく、標高差は 0 以上に限る。"}
import math

_FLAT_SPEED_KM_PER_HOUR = 5.0
_ASCENT_M_PER_HOUR = 600.0


# {"責務":{"_check_number":"値が有限の数値（真偽値を除く）か確かめる"},
#  "処理":["真偽値を拒否する","数値でない値と無限大・非数を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない・真偽値・無限大・非数の時は ValueError"}
def _check_number(value, name):
    # 真偽値は数値に見えても距離や標高として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("%s は数値で指定してください" % name)
    if math.isnan(value) or math.isinf(value):
        raise ValueError("%s は有限の数値で指定してください" % name)
    return value


# {"責務":{"hike_minutes":"距離と標高差から登山の所要時間の目安を分で求める"},
#  "処理":["距離が 0 より大きく、標高差が 0 以上か確かめる","平地の時間（距離÷速さ）と登りの時間（標高差÷600）を足す","分に換算して四捨五入する"],
#  "引数":{"distance_km":"登山の距離（km、0 より大きい数）","ascent_m":"登りの標高差（m、0 以上の数）"},
#  "戻り値":{"minutes":"所要時間の目安（分、整数）"},
#  "エラー":"数値でない、距離が 0 以下、標高差が負の時は ValueError"}
def hike_minutes(distance_km, ascent_m):
    _check_number(distance_km, "距離")
    _check_number(ascent_m, "標高差")
    if distance_km <= 0:
        raise ValueError("距離は 0 より大きい値で指定してください")
    if ascent_m < 0:
        raise ValueError("標高差は 0 以上で指定してください")

    # 平地の時間と登りの時間を、どちらも時間単位で求めて分に直す
    flat_hours = distance_km / _FLAT_SPEED_KM_PER_HOUR
    climb_hours = ascent_m / _ASCENT_M_PER_HOUR
    total_minutes = (flat_hours + climb_hours) * 60.0
    # 四捨五入して整数の分にする
    return int(math.floor(total_minutes + 0.5))
