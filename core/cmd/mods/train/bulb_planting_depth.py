# 球根の植える深さ（U5018）。球根の高さと土の種類から、植える深さ（センチメートル）を求める。
# 外部への通信・ファイルの読み書きは行わない。
# {"責務":{"module":"球根の大きさと土の種類から植える深さを求める"},
#  "処理":["_SOIL_MARGIN_CM: 土の種類ごとの余裕（センチメートル）を持つ","_check_bulb_height: 球根の高さが数値で、0 より大きく 30 以下かを確かめる","bulb_planting_depth: 球根の高さの二倍に土の余裕を足し、小数第一位で丸める"],
#  "補足":"判断（仮）: 土の余裕は、砂質土が 1.0 センチメートル、壌土が 2.0 センチメートル、粘土が 3.0 センチメートルとする。球根の高さは 0 より大きく 30 センチメートル以下を範囲とする。単位はセンチメートル。"}

import math


# 土の種類ごとの余裕（センチメートル）。設計書に値が無いため仮に決めた。
_SOIL_MARGIN_CM = {"砂質土": 1.0, "壌土": 2.0, "粘土": 3.0}


# {"責務":{"_check_bulb_height":"球根の高さが数値で、0 より大きく 30 以下かを確かめる"},
#  "処理":["bool を含む数値以外を拒否する","nan や無限大を拒否する","0 以下、または 30 を超える値を拒否する"],
#  "引数":{"height_cm":"球根の高さ（センチメートル）"},
#  "エラー":"数値でない、有限でない、0 以下、または 30 を超える時は ValueError"}
def _check_bulb_height(height_cm):
    # bool は数値として扱わない
    if isinstance(height_cm, bool) or not isinstance(height_cm, (int, float)):
        raise ValueError("球根の高さは数値で指定してください")
    if not math.isfinite(height_cm):
        raise ValueError("球根の高さは有限の数値で指定してください")
    if height_cm <= 0 or height_cm > 30:
        raise ValueError("球根の高さは 0 より大きく 30 以下で指定してください")


# {"責務":{"bulb_planting_depth":"球根の高さと土の種類から、植える深さ（センチメートル）を求める"},
#  "処理":["球根の高さを確かめる","土の種類が表にあるかを確かめる","球根の高さの二倍に土の余裕を足す","小数第一位で丸めて表示の文を作る"],
#  "引数":{"bulb_height_cm":"球根の高さ（センチメートル）、0 より大きく 30 以下","soil":"土の種類（砂質土、壌土、粘土のいずれか）"},
#  "戻り値":{"depth_cm":"植える深さ（センチメートル、小数第一位）","unit":"単位（センチメートル）","text":"表示の文"},
#  "エラー":"球根の高さが範囲外、または土の種類が表にない時は ValueError"}
def bulb_planting_depth(bulb_height_cm, soil):
    _check_bulb_height(bulb_height_cm)
    # 土の種類が表にあるかを確かめる（文字列以外も拒否する）
    if not isinstance(soil, str) or soil not in _SOIL_MARGIN_CM:
        raise ValueError("土の種類は砂質土、壌土、粘土のいずれかで指定してください")
    depth = round(2 * bulb_height_cm + _SOIL_MARGIN_CM[soil], 1)
    text = "植える深さは " + format(depth, ".1f") + " センチメートル"
    return {"depth_cm": depth, "unit": "センチメートル", "text": text}
