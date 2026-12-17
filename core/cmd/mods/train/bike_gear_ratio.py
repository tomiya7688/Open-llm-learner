# 自転車のギア比（U5512）。前の歯数と後ろの歯数から比を求め、小数第二位に四捨五入する。
# 外部への通信・ファイルの読み書きは行わない。
# 判断: 歯数は整数だけを受け付け、小数や bool は ValueError にする。四捨五入は小数の誤差を避けるため Decimal の ROUND_HALF_UP を使う。

from decimal import Decimal, ROUND_HALF_UP

# 判断: 歯数の範囲は設計書の 1〜60 とし、この定数で持つ。
_MIN_TEETH = 1
_MAX_TEETH = 60


# {"責務":{"_check_teeth":"歯数が整数で、許す範囲に入るかを確かめる"},
#  "処理":["bool と整数以外を拒否する","1 未満または 60 を超える値を拒否する"],
#  "引数":{"value":"確かめる歯数","name":"エラー文に使う歯の名前"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def _check_teeth(value, name):
    # bool は整数として扱わない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(name + "は整数で指定してください")
    # 範囲外は拒否する
    if value < _MIN_TEETH or value > _MAX_TEETH:
        raise ValueError(name + "は 1 から 60 の間で指定してください")


# {"責務":{"bike_gear_ratio":"前の歯数と後ろの歯数からギア比を求め、小数第二位に四捨五入する"},
#  "処理":["前と後ろの歯数を確かめる","前の歯数を後ろの歯数で割る","小数第二位に四捨五入する"],
#  "引数":{"front":"前の歯数（整数、1〜60）","rear":"後ろの歯数（整数、1〜60）"},
#  "戻り値":{"ratio":"ギア比（小数第二位までの実数）"},
#  "エラー":"歯数が整数でない、または範囲外の時は ValueError",
#  "補足":["比が 1 より大きいほど、一回転で進む距離が大きい"]}
def bike_gear_ratio(front, rear):
    # 前と後ろの歯数を確かめる
    _check_teeth(front, "前の歯数")
    _check_teeth(rear, "後ろの歯数")
    # 割り算を Decimal で行い、小数第二位を四捨五入する
    ratio = Decimal(front) / Decimal(rear)
    return float(ratio.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
