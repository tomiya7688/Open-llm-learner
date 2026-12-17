# 判断: 表示は「2.50 km」の形（小数第二位まで、単位は km の略記）。試験を固定するため、入力はすべて引数で受け取る。
# 犬の散歩の距離を求める（U5401）。散歩の分数と速さ（キロメートル毎時）から距離（キロメートル）を求める。
# 外部への通信・ファイルの読み書き・現在日時の取得は行わない。
# {"責務":{"module":"散歩の時間と速さから距離を求める"},
#  "処理":["_is_number: 値が数値（真偽値と非有限値を除く）か確かめる","walk_distance_km: 時間と速さの範囲を確かめ、距離を小数第二位に四捨五入する"],
#  "補足":"式は 距離 = 時間 × 速さ ÷ 60。時間は 1〜300 分、速さは 1.0〜10.0 キロメートル毎時。"}
import math
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_is_number":"値が整数か小数の数値で、真偽値や無限大・NaN ではないかを判定する"},
#  "引数":{"value":"判定する値"},
#  "戻り値":{"判定結果":"数値なら True、それ以外は False"}}
def _is_number(value):
    # 真偽値は整数の一種として扱われるため、数値の入力としては拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    # 無限大や NaN は計算できないので拒否する
    return math.isfinite(value)


# {"責務":{"walk_distance_km":"散歩の時間と速さから距離（キロメートル）を求め、表示の形を添えて返す"},
#  "処理":["時間が 1〜300 分の数値か確かめる","速さが 1.0〜10.0 キロメートル毎時の数値か確かめる","Decimal で 時間 × 速さ ÷ 60 を求める","小数第二位に四捨五入する","値と表示の文字列を辞書にして返す"],
#  "引数":{"minutes":"散歩の時間（分）、1〜300","speed_kmh":"散歩の速さ（キロメートル毎時）、1.0〜10.0"},
#  "戻り値":{"値":"距離（キロメートル、小数第二位まで）の float","表示":"「2.50 km」の形の文字列"},
#  "エラー":"時間か速さが数値でない、または範囲外の時は ValueError",
#  "補足":["二進小数の誤差を避けるため、文字列から Decimal を作って計算する","四捨五入は ROUND_HALF_UP（0.5 は切り上げ）"]}
def walk_distance_km(minutes, speed_kmh):
    # 範囲外や型の違う入力は、推測せずに拒否する
    if not _is_number(minutes) or not (1 <= minutes <= 300):
        raise ValueError("散歩の時間は 1〜300 分の数値で指定してください")
    if not _is_number(speed_kmh) or not (1.0 <= speed_kmh <= 10.0):
        raise ValueError("散歩の速さは 1.0〜10.0 キロメートル毎時の数値で指定してください")

    # 時間 × 速さ ÷ 60 を求める
    distance = Decimal(str(minutes)) * Decimal(str(speed_kmh)) / Decimal(60)
    # 小数第二位に四捨五入して float にする
    value = float(distance.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

    return {"値": value, "表示": f"{value:.2f} km"}
