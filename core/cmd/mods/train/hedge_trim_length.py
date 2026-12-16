# 生垣の剪定の面積と刈る長さを出す（U5009）。生垣の長さ、高さ、刈る高さを引数で受け取り、刈り込みの面積（平方メートル）と刈る長さ（メートル）を辞書で返す。
# 外部への通信・ファイル書き込み・GPU は使わない。
# {"責務":{"module":"生垣の長さと刈る高さから刈り込みの面積と刈る長さを求める"},
#  "処理":["_check_real: 数値で有限か確かめる","hedge_trim_length: 長さに刈る高さを掛けて面積を求め、刈る長さは生垣の長さと等しくする"],
#  "補足":"判断: 刈る高さは生垣の高さ以下とし、超える時は ValueError にする。面積は小数第二位に四捨五入する。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_real":"値が bool を除く数値で有限かを確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","nan と無限大を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _check_real(value, name):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数にしてください")
    return value


# {"責務":{"hedge_trim_length":"生垣の長さと刈る高さから刈り込みの面積と刈る長さを求めて返す"},
#  "処理":["長さ・高さ・刈る高さを確かめる","刈る高さが生垣の高さを超えないか確かめる","長さに刈る高さを掛けて面積を求め、小数第二位に丸める","刈る長さに生垣の長さをそのまま入れる"],
#  "引数":{"length_m":"生垣の長さ（メートル、正の数）","height_m":"生垣の高さ（メートル、正の数）","cut_height_m":"刈る高さ（メートル、正の数で高さ以下）"},
#  "戻り値":{"刈る面積":"刈り込みの面積（平方メートル、小数第二位）","刈る長さ":"刈る長さ（メートル）"},
#  "エラー":"長さ・高さ・刈る高さが 0 以下、刈る高さが生垣の高さを超える、または数値でない時は ValueError"}
def hedge_trim_length(length_m, height_m, cut_height_m):
    _check_real(length_m, "生垣の長さ")
    _check_real(height_m, "生垣の高さ")
    _check_real(cut_height_m, "刈る高さ")
    if length_m <= 0 or height_m <= 0 or cut_height_m <= 0:
        raise ValueError("長さ・高さ・刈る高さは 0 より大きい数にしてください")
    if cut_height_m > height_m:
        raise ValueError("刈る高さは生垣の高さ以下にしてください")

    # 刈る面積は長さに刈る高さを掛けて求める
    area = length_m * cut_height_m

    # 表示用に小数第二位で四捨五入する（Decimal で浮動小数の誤差を避ける）
    rounded_area = Decimal(repr(area)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    # 刈る長さは生垣の長さと等しい
    return {"刈る面積": float(rounded_area), "刈る長さ": length_m}
