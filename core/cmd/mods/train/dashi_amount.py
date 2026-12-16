# 人数と一人あたりの量と素材の割合から、水の量と出汁の素材の量を求める（U4609）。
# 割合（%）は呼び出し側が渡す。設計書に素材の密度が無いため、素材の量は重さ（g）ではなく体積（ml 相当）として返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"出汁の全体量を、素材の割合で水と素材に分けて求める"},
#  "処理":["_check_positive_number: 数値であることと範囲を確かめる","dashi_ml: 人数と一人あたりの量の積を求め、割合で水と素材に分ける"],
#  "補足":"割合は 0 より大きく 100 未満の百分率とする。値は丸めずに Decimal の計算結果を float で返す。"}
import math
from decimal import Decimal


# {"責務":{"_check_positive_number":"値が bool を除く数で、0 より大きく有限であることを確かめる"},
#  "処理":["bool を除く int か float か確かめる","有限で 0 より大きいか確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、有限でない、または 0 以下の時は ValueError"}
def _check_positive_number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(name + "は 0 より大きい有限の数にしてください")
    return value


# {"責務":{"dashi_ml":"出汁の全体量を割合で水と素材に分けて返す"},
#  "処理":["人数を 1 以上の整数として確かめる","一人あたりの量を確かめる","割合を 0 より大きく 100 未満か確かめる","人数と一人あたりの量の積を求める","積の割合分を素材、残りを水として返す"],
#  "引数":{"people":"人数（1 以上の整数）","ml_per_person":"一人あたりの量（ml、0 より大きい数）","material_percent":"素材の割合（%、0 より大きく 100 未満）"},
#  "戻り値":{"水の量":"水の量（ml）","素材の量":"出汁の素材の量（ml 相当、g への換算は行わない）"},
#  "エラー":"人数が 1 未満の整数、量や割合が範囲外、または数値でない時は ValueError"}
def dashi_ml(people, ml_per_person, material_percent):
    # 人数は 1 以上の整数であることを確かめる（bool は整数として扱わない）
    if isinstance(people, bool) or not isinstance(people, int) or people < 1:
        raise ValueError("人数は 1 以上の整数にしてください")

    _check_positive_number(ml_per_person, "一人あたりの量")

    # 割合は百分率として 0 より大きく 100 未満であることを確かめる
    _check_positive_number(material_percent, "素材の割合")
    if material_percent >= 100:
        raise ValueError("素材の割合は 0 より大きく 100 未満にしてください")

    # 人数と一人あたりの量の積を全体量とする
    total = Decimal(repr(people)) * Decimal(repr(ml_per_person))

    # 全体量を割合で素材と水に分ける
    material = total * Decimal(repr(material_percent)) / Decimal(100)
    water = total - material

    return {"水の量": float(water), "素材の量": float(material)}
