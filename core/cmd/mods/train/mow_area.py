# 草刈りの面積を求める（U4511）。四角形の辺の長さか円の半径（m）を受け取り、刈る面積（平方メートル）を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"四角形の辺の長さか円の半径から刈る面積（平方メートル）を求める"},
#  "処理":["_check_length: 長さが正の有限の数か確かめる","mow_area_m2: 辺の組か半径のどちらか一方だけを受け付けて面積を求める"],
#  "補足":"四角形は縦と横の積、円は円周率と半径の二乗の積で求める。"}
import math


# {"責務":{"_check_length":"長さが正の有限の数であることを確かめ、拒否する"},
#  "処理":["bool を除く数値かを確かめる","nan や無限大、零以下を拒否する"],
#  "引数":{"value":"長さ（m）","name":"エラー表示に使う引数名"},
#  "戻り値":{"float":"検査した長さ"},
#  "エラー":"数値でない、正の有限でない時は ValueError"}
def _check_length(value, name):
    # bool は数値の一種だが、長さとしては誤りなので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} は正の有限の数で指定してください")
    return float(value)


# {"責務":{"mow_area_m2":"四角形の辺の長さか円の半径から刈る面積（平方メートル）を求める"},
#  "処理":["四角形の辺（縦と横）か円の半径のどちらか一方だけが指定されたか確かめる","指定された形に応じて面積を求める"],
#  "引数":{"width_m":"四角形の横の長さ（m）","height_m":"四角形の縦の長さ（m）","radius_m":"円の半径（m）"},
#  "戻り値":{"float":"刈る面積（平方メートル）"},
#  "エラー":"形の指定が無い、両方指定された、値が不正な時は ValueError"}
def mow_area_m2(width_m=None, height_m=None, radius_m=None):
    # 四角形の辺は縦と横の両方が必要、円は半径だけが必要
    rect_given = width_m is not None or height_m is not None
    circle_given = radius_m is not None
    if rect_given and circle_given:
        raise ValueError("四角形の辺か円の半径のどちらか一方だけを指定してください")
    if circle_given:
        r = _check_length(radius_m, "radius_m")
        return math.pi * r * r
    if rect_given:
        if width_m is None or height_m is None:
            raise ValueError("四角形の場合は横と縦の両方を指定してください")
        w = _check_length(width_m, "width_m")
        h = _check_length(height_m, "height_m")
        return w * h
    raise ValueError("四角形の辺か円の半径のいずれかを指定してください")
