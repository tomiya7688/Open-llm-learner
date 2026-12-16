# 敷き藁の面積（U4820）。畝の長さと幅から、面積と必要な藁の束の数を求める。
# 外部への通信・ファイル書き込み・GPU は使わない。
# {"責務":{"module":"畝の長さと幅から敷き藁の面積と束の数を求める"},
#  "処理":["_check_positive: 寸法が正の有限の数値か確かめる","mulch_area: 長さと幅の積を面積（平方メートル）にする","束の数は一束 0.5 平方メートルとして切り上げる"],
#  "補足":"仮の決め: 一束は 0.5 平方メートルを覆うものとする（本文の受け入れ条件に従う）。寸法は 10 進の文字列から分数にし、誤差で束の数が増えないようにする。"}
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


# {"責務":{"mulch_area":"畝の長さと幅から敷き藁の面積と束の数を求める"},
#  "処理":["長さと幅が正の有限の数値か確かめる","長さと幅の積を面積として求める","面積を 0.5 平方メートルで割り、切り上げて束の数にする"],
#  "引数":{"length_m":"畝の長さ（メートル）","width_m":"畝の幅（メートル）"},
#  "戻り値":{"dict":"面積（平方メートル、float）と束の数（int）を持つ辞書"},
#  "エラー":"寸法が 0 以下、または数値でない・有限でない時は ValueError"}
def mulch_area(length_m, width_m):
    length = _check_positive("畝の長さ", length_m)
    width = _check_positive("畝の幅", width_m)

    area = length * width
    # 一束は 0.5 平方メートルなので、面積の二倍を切り上げる
    bundles = math.ceil(area / Fraction(1, 2))
    return {"面積": float(area), "束の数": bundles}
