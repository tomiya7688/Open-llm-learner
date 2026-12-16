# 畳の枚数（U4817）。部屋の縦と横の寸法と畳一枚の寸法から、必要な枚数を求める。
# 外部への通信・ファイル書き込み・GPU は使わない。
# {"責務":{"module":"部屋の広さと畳一枚の広さから必要な畳の枚数を求める"},
#  "処理":["_check_positive: 寸法が正の有限の数値か確かめる","tatami_count: 床の面積を畳一枚の面積で割り、切り上げる"],
#  "補足":"寸法はセンチメートルで受け取る。面積は分数で計算し、浮動小数点の誤差で枚数が変わらないようにする。"}
import math
from fractions import Fraction


# {"責務":{"_check_positive":"寸法が正の有限の数値かを確かめ、分数にする"},
#  "処理":["bool と数値以外を拒否する","inf と nan を拒否する","0 以下を拒否する","10 進の文字列から分数を作る"],
#  "引数":{"name":"エラー文に出す項目名","value":"確かめる寸法"},
#  "戻り値":{"Fraction":"確かめた寸法を正確に表した分数"},
#  "エラー":"数値でない、有限でない、または 0 以下の時は ValueError"}
def _check_positive(name, value):
    # bool は数値として扱わない（True を 1 と見なさない）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数値で指定してください")
    if value <= 0:
        raise ValueError(f"{name} は 0 より大きくしてください")
    return Fraction(str(value))


# {"責務":{"tatami_count":"部屋の寸法と畳一枚の寸法から必要な畳の枚数を求める"},
#  "処理":["四つの寸法がすべて正の有限の数値か確かめる","部屋の面積と畳一枚の面積を求める","部屋の面積を畳一枚の面積で割り、切り上げて枚数にする"],
#  "引数":{"room_w_cm":"部屋の横の寸法（センチメートル）","room_d_cm":"部屋の縦の寸法（センチメートル）","tatami_w_cm":"畳一枚の横の寸法（センチメートル）","tatami_d_cm":"畳一枚の縦の寸法（センチメートル）"},
#  "戻り値":{"int":"必要な畳の枚数（切り上げ）"},
#  "エラー":"寸法が 0 以下、または数値でない・有限でない時は ValueError"}
def tatami_count(room_w_cm, room_d_cm, tatami_w_cm, tatami_d_cm):
    room_area = _check_positive("部屋の横", room_w_cm) * _check_positive("部屋の縦", room_d_cm)
    tatami_area = _check_positive("畳の横", tatami_w_cm) * _check_positive("畳の縦", tatami_d_cm)

    # 一部でも畳が必要なら一枚として数えるので切り上げる
    return math.ceil(room_area / tatami_area)
