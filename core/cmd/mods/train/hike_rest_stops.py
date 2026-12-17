# 登山の休憩の回数（U5425）。コースの距離と登りの高さから、休憩の回数を求める。
# 外部への通信・ファイルの読み書きは行わない。
# 判断: 距離と高さは int または float（bool を除く）を受け付け、範囲外と NaN は拒否する。計算は Decimal（文字列経由）で行い、0.1 キロメートル単位の割り算の誤差を避ける。

from decimal import Decimal


# {"責務":{"hike_rest_stops":"コースの距離と登りの高さから、休憩の回数を求める"},
#  "処理":["距離が数値で 0.1 以上 100 以下かを確かめる","登りの高さが数値で 0 以上 5000 以下かを確かめる","回数 = 切り捨て（登りの高さ ÷ 300）+ 切り捨て（距離 ÷ 5）を Decimal で求める","単位（回）と表示の文を添える"],
#  "引数":{"distance_km":"コースの距離（キロメートル、0.1〜100）","climb_m":"登りの高さ（メートル、0〜5000）"},
#  "戻り値":{"count":"休憩の回数（回）","unit":"単位（回）","text":"表示の文"},
#  "エラー":"数値でない、または範囲外の時は ValueError"}
def hike_rest_stops(distance_km, climb_m):
    if isinstance(distance_km, bool) or not isinstance(distance_km, (int, float)):
        raise ValueError("距離は数値（キロメートル）で指定してください")
    if not (0.1 <= distance_km <= 100):
        raise ValueError("距離は 0.1 以上 100 以下のキロメートルで指定してください")
    if isinstance(climb_m, bool) or not isinstance(climb_m, (int, float)):
        raise ValueError("登りの高さは数値（メートル）で指定してください")
    if not (0 <= climb_m <= 5000):
        raise ValueError("登りの高さは 0 以上 5000 以下のメートルで指定してください")
    # 文字列経由で Decimal にし、二つの切り捨てをそれぞれ求めて足す
    distance = Decimal(str(distance_km))
    climb = Decimal(str(climb_m))
    count = int(climb // Decimal(300)) + int(distance // Decimal(5))
    return {"count": count, "unit": "回", "text": f"休憩は {count} 回です"}
