# 犬の散歩の距離を求める（U5210）。散歩の時間（分）と歩く速さ（キロメートル毎時）を引数で受け取り、結果を辞書で返す。
# 外部への通信・ファイルの読み書き・GPU は使わない。
# 設計書に無い値の仮の決め: 散歩の時間は 0 分以上 1440 分（一日）以下、歩く速さは 0 より大きく 20 キロメートル毎時以下。
# 丸めは小数第二位で、四捨五入（ROUND_HALF_UP）にした。Python の round は偶数丸めなので使わない。
# {"責務":{"module":"散歩の時間と速さから、散歩の距離（キロメートル）を求める"},
#  "処理":["_require_number: 数値（真偽値を除く）で、有限で、指定の範囲にあるか確かめる","dog_walk_plan: 時間を 60 で割って速さを掛け、小数第二位に四捨五入する"],
#  "補足":"浮動小数点の誤差を避けるため、丸めは文字列経由の十進数で行う。"}
import math
from decimal import Decimal, ROUND_HALF_UP

_MAX_MINUTES = 1440
_MAX_SPEED_KMH = 20


# {"責務":{"_require_number":"数値として使える値かを確かめ、範囲外なら拒否する"},
#  "処理":["真偽値・文字列などの数値以外を拒否する","NaN と無限大を拒否する","下限（0 を許すかは引数で決める）と上限の範囲を確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す引数の名前","minimum":"許す最小値","maximum":"許す最大値","allow_zero":"下限ちょうどの 0 を許すか"},
#  "戻り値":{"float":"確かめた値を浮動小数点数にしたもの"},
#  "エラー":"数値でない、有限でない、範囲外の時は ValueError"}
def _require_number(value, name, minimum, maximum, allow_zero):
    # 真偽値は数値として扱わない（True を 1 として通さない）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if math.isnan(value) or math.isinf(value):
        raise ValueError(f"{name} は有限の数値で指定してください")
    if value < minimum or (value == minimum and not allow_zero):
        raise ValueError(f"{name} が範囲外です")
    if value > maximum:
        raise ValueError(f"{name} が範囲外です")
    return float(value)


# {"責務":{"dog_walk_plan":"散歩の時間と歩く速さから、散歩の距離（キロメートル）を求める"},
#  "処理":["時間と速さを確かめる（時間は 0〜1440 分、速さは 0 より大きく 20 キロメートル毎時以下）","時間を 60 で割って時間（時）にする","時間に速さを掛けて距離にする","小数第二位に四捨五入する"],
#  "引数":{"minutes":"散歩の時間（分、0 以上 1440 以下）","speed_kmh":"歩く速さ（キロメートル毎時、0 より大きく 20 以下）"},
#  "戻り値":{"距離":"散歩の距離（キロメートル、小数第二位まで）","単位":"キロメートル","表示":"表示用の文字列（例: 1.50 キロメートル）"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def dog_walk_plan(minutes, speed_kmh):
    walk_minutes = _require_number(minutes, "散歩の時間", 0, _MAX_MINUTES, allow_zero=True)
    speed = _require_number(speed_kmh, "歩く速さ", 0, _MAX_SPEED_KMH, allow_zero=False)

    # 時間を時間（時）にして速さを掛け、距離を求める
    distance = walk_minutes / 60 * speed

    # 文字列経由の十進数にして、小数第二位を四捨五入する
    rounded = Decimal(str(distance)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return {
        "距離": float(rounded),
        "単位": "キロメートル",
        "表示": f"{rounded} キロメートル",
    }
