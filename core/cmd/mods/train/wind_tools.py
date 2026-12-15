# 風向と風速の表示（U3602）。風向の度数を 16 方位の名前にし、風速（m/s）を風力階級（ビューフォート）にする純粋な関数。
# ファイルや外部には触れず、標準ライブラリだけを使う。不正な入力は ValueError で止める。
import math

# 16 方位の名前。0 度が北、時計回りに並ぶ。
_POINTS = ("N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
           "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW")

# 風力階級 1〜12 の下限（m/s）。先頭は階級 1 の下限 0.3。階級 0 は 0.3 未満。
_BEAUFORT_LOWER = (0.3, 1.6, 3.4, 5.5, 8.0, 10.8, 13.9, 17.2, 20.8, 24.5, 28.5, 32.7)


# {"責務":"数を検査し、float にして返す（bool と文字列は拒否し、NaN・無限大も拒否する）",
#  "処理":["bool と int・float 以外を ValueError で拒否する","float に変換し、大きすぎる数も ValueError にする","有限でない値を ValueError で拒否する"],
#  "引数":{"x":"検査する数","name":"エラー文に使う項目名"},
#  "戻り値":{"float":"検査して変換した数"},
#  "エラー":{"ValueError":"数でない、有限でない場合"}}
def _finite_number(x, name):
    # bool は int の一種だが、数として扱わない
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise ValueError(f"{name} は数で指定してください")
    try:
        v = float(x)
    except OverflowError:
        raise ValueError(f"{name} が大きすぎます")
    if not math.isfinite(v):
        raise ValueError(f"{name} は有限な値で指定してください")
    return v


# {"責務":"風向の度数（0〜360）を 16 方位の名前にする",
#  "処理":["度数を数として検査し、0 以上 360 以下であることを確かめる","22.5 度ずつの区切りで方位の番号を求める（各方位は中心の前後 11.25 度）","360 度は北（N）として扱う"],
#  "引数":{"deg":"風向の度数（0 が北で時計回り）"},
#  "戻り値":{"str":"16 方位の名前（N・NNE など）"},
#  "エラー":{"ValueError":"数でない、有限でない、または 0〜360 の範囲外の場合"},
#  "副作用":{}}
def direction_name(deg):
    v = _finite_number(deg, "風向")
    if v < 0 or v > 360:
        raise ValueError("風向は 0 以上 360 以下の度数で指定してください")
    index = int((v + 11.25) // 22.5) % 16
    return _POINTS[index]


# {"責務":"風速（m/s）を風力階級 0〜12（ビューフォート）にする",
#  "処理":["風速を数として検査し、0 以上であることを確かめる","下限の表に照らし、超えた下限の数を階級にする"],
#  "引数":{"ms":"風速（m/s）、0 以上"},
#  "戻り値":{"int":"風力階級 0〜12"},
#  "エラー":{"ValueError":"数でない、有限でない、または負の場合"},
#  "副作用":{}}
def beaufort(ms):
    v = _finite_number(ms, "風速")
    if v < 0:
        raise ValueError("風速は 0 以上の m/s で指定してください")
    # 下限を超えた数がそのまま階級になる（0.3 未満は階級 0）
    return sum(1 for lower in _BEAUFORT_LOWER if v >= lower)
