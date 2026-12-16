"""二地点間の距離を大円距離（ハバースイン式）で求める純粋な関数。

外部へ通信せず、入力と出力だけで動く。
"""

import math

# 地球を半径 6371.0088 km の球とみなす（平均半径）
_EARTH_RADIUS_KM = 6371.0088


# 数値の組（緯度・経度）を検査する内部関数
# {
#   "責務": {"_validate_point": "一地点の (緯度, 経度) の形と範囲を検査する"},
#   "処理": ["組の長さを確かめる", "各要素が有限の数値かを確かめる", "緯度と経度の範囲を確かめる"],
#   "引数": {"point": "(緯度, 経度) の組", "label": "エラー文に出す引数名"},
#   "戻り値": {"lat_lon": "検査を通った (緯度, 経度) の float の組"},
#   "エラー": {"ValueError": "組・数値・範囲が不正"},
#   "補足": ["bool は数値として扱わない"]
# }
def _validate_point(point, label):
    # 組（tuple または list）で、要素が2つであること
    if not isinstance(point, (tuple, list)) or len(point) != 2:
        raise ValueError(f"{label} は (緯度, 経度) の組である必要があります")
    lat, lon = point
    # bool は int の部分型なので、数値の判定から外す
    for value in (lat, lon):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{label} の要素は数値である必要があります")
        if not math.isfinite(value):
            raise ValueError(f"{label} の要素は有限の数値である必要があります")
    # 緯度は -90〜90、経度は -180〜180 の範囲に限る
    if not -90.0 <= lat <= 90.0:
        raise ValueError(f"{label} の緯度は -90〜90 の範囲である必要があります")
    if not -180.0 <= lon <= 180.0:
        raise ValueError(f"{label} の経度は -180〜180 の範囲である必要があります")
    return float(lat), float(lon)


# 二地点の大円距離を km で返す
# {
#   "責務": {"haversine_km": "二つの緯度経度の地点の大円距離を km で返す"},
#   "処理": ["二地点の入力を検証する", "緯度経度を弧度に変換する", "ハバースイン式で中心角を求める", "地球半径を掛けて距離を返す"],
#   "引数": {"a": "(緯度, 経度) の数値の組（度）", "b": "(緯度, 経度) の数値の組（度）"},
#   "戻り値": {"distance_km": "二地点間の距離（km、float）"},
#   "エラー": {"ValueError": "組・数値・範囲が不正、または有限でない値"},
#   "補足": ["外部通信をしない", "球の近似なので、楕円体による距離とは僅かに異なる"]
# }
def haversine_km(a, b):
    # 二地点を検査し、float の緯度経度にする
    lat1, lon1 = _validate_point(a, "a")
    lat2, lon2 = _validate_point(b, "b")

    # 度を弧度に変換する
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)

    # ハバースイン式の中間値（浮動小数の誤差で 0〜1 を外れないように丸める）
    h = math.sin(d_phi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2.0) ** 2
    h = min(1.0, max(0.0, h))

    # 中心角に地球半径を掛けて距離にする
    return 2.0 * _EARTH_RADIUS_KM * math.asin(math.sqrt(h))
