# 前後の歯数と車輪の直径から、自転車のチェーンの長さの目安（リンク数）を出す（U5024）。純粋な計算だけを行い、外部への通信・保存・ファイル書き込みは行わない。
# 判断（設計書に値が無いため仮に決めた事項）:
#   - 歯数は 1 以上の整数（前後それぞれ）、車輪の直径は 0 より大きい数（ミリメートル）とする。
#   - 軸間の係数は「車輪の直径（mm）÷ 12.7（1/2 インチのピッチ）」とし、車輪の直径から軸間の大きさをリンク数で近似する。
#   - 結果は偶数に切り上げた整数（リンク数）を返す。チェーンは偶数リンクで閉じるため。
# {"責務":{"module":"前後の歯数と車輪の直径から、チェーンのリンク数の目安を求める"},
#  "処理":["_check_teeth: 歯数が 1 以上の整数か確かめる","_check_positive: 車輪の直径が 0 より大きい有限の数か確かめる","chain_length: 歯数の和の半分に軸間の係数を足し、偶数に切り上げる"],
#  "補足":"リンク数 = （前の歯数 + 後の歯数）÷ 2 + 軸間の係数、結果は偶数に切り上げる。単位はリンク。"}
import math


# {"責務":{"_check_teeth":"歯数が bool を除く 1 以上の整数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か確かめる","1 以上か確かめる"],
#  "引数":{"value":"確かめる歯数","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた歯数（そのまま返す）"},
#  "エラー":"整数でない、または 1 未満の時は ValueError"}
def _check_teeth(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(name + "は整数で指定してください")
    if value < 1:
        raise ValueError(name + "は 1 以上にしてください")
    return value


# {"責務":{"_check_positive":"値が bool を除く数値で、0 より大きい有限の数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限か確かめる","0 より大きいか確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、有限でない、または 0 以下の時は ValueError"}
def _check_positive(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数にしてください")
    if value <= 0:
        raise ValueError(name + "は 0 より大きくしてください")
    return value


# {"責務":{"chain_length":"前後の歯数と車輪の直径から、チェーンのリンク数の目安を偶数で求める"},
#  "処理":["歯数と直径を確かめる","軸間の係数を車輪の直径（mm）÷ 12.7 で求める","歯数の和の半分に軸間の係数を足す","偶数に切り上げる"],
#  "引数":{"front_teeth":"前の歯車の歯数（1 以上の整数）","rear_teeth":"後の歯車の歯数（1 以上の整数）","wheel_diameter_mm":"車輪の直径（ミリメートル、0 より大きい数）"},
#  "戻り値":"チェーンのリンク数の目安（偶数の整数）",
#  "エラー":"歯数が整数でない・1 未満、または直径が数値でない・有限でない・0 以下の時は ValueError"}
def chain_length(front_teeth, rear_teeth, wheel_diameter_mm):
    _check_teeth(front_teeth, "前の歯数")
    _check_teeth(rear_teeth, "後の歯数")
    _check_positive(wheel_diameter_mm, "車輪の直径")

    # 軸間の係数は 1/2 インチ（12.7 mm）のピッチで直径を数えた値とする
    center_coefficient = wheel_diameter_mm / 12.7

    raw = (front_teeth + rear_teeth) / 2 + center_coefficient

    # チェーンは偶数のリンクで閉じるため、偶数に切り上げる
    links = math.ceil(raw)
    if links % 2:
        links += 1
    return links
