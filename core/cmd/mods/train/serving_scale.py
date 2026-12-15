# 材料の分量を人数に合わせて換算する純粋な関数。単位は変えず、分量だけを新しい人数 ÷ 元の人数 倍する。
# {"責務":{"serving_scale":"材料の分量を元の人数から新しい人数へ換算し、小数第一位で四捨五入する"},
#  "処理":["人数と材料の列を検査する","各分量に新しい人数 ÷ 元の人数 を掛ける（有理数で計算する）","小数第一位で四捨五入する","名前と単位は変えずに返す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","通信":"なし"}}
import math
from decimal import Decimal
from fractions import Fraction


# {"責務":{"_check_people":"人数が 1 以上の整数（bool を除く）であることを検査する"},
#  "引数":{"value":"人数","label":"エラーに出す名前"},"戻り値":"検査済みの人数（int）",
#  "エラー":"整数でない・bool・1 未満の場合は ValueError",
#  "副作用":"なし"}
def _check_people(value, label):
    # bool は整数の部分類だが人数としては扱わない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(label + " は整数にしてください")
    if value < 1:
        raise ValueError(label + " は 1 以上にしてください")
    return value


# {"責務":{"_check_amount":"分量が 0 以上の有限の数（bool を除く）であることを検査し、正確な有理数にする"},
#  "引数":{"value":"分量"},"戻り値":"検査済みの分量（Fraction）",
#  "エラー":"数でない・bool・負・NaN・無限大の場合は ValueError",
#  "副作用":"なし"}
def _check_amount(value):
    # bool は数として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("分量は数にしてください")
    # NaN と無限大を拒否する（int は常に有限なので float だけを調べる）
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("分量は有限の数にしてください")
    if value < 0:
        raise ValueError("分量は 0 以上にしてください")
    # float は表示される十進の値をそのまま使い、二進の誤差を入れない
    if isinstance(value, float):
        return Fraction(Decimal(repr(value)))
    return Fraction(value)


# {"責務":{"_check_item":"材料の一つ（name・amount・unit）の形を検査する"},
#  "引数":{"item":"材料の辞書"},"戻り値":"検査済みの (name, amount, unit) の組（amount は Fraction）",
#  "エラー":"辞書でない・名前が文字列でない・分量が不正・単位が空の場合は ValueError",
#  "副作用":"なし"}
def _check_item(item):
    if not isinstance(item, dict):
        raise ValueError("材料は辞書（name・amount・unit）にしてください")
    name = item.get("name")
    unit = item.get("unit")
    # 名前は文字列であることだけを求める
    if not isinstance(name, str):
        raise ValueError("材料の名前は文字列にしてください")
    # 単位は空（空白だけを含む場合も）を拒否する
    if not isinstance(unit, str) or unit.strip() == "":
        raise ValueError("単位は空でない文字列にしてください")
    return name, _check_amount(item.get("amount")), unit


# {"責務":{"scale_ingredients":"材料の列の分量を、元の人数から新しい人数へ換算して返す"},
#  "処理":["元の人数と新しい人数を検査する","材料の列を一つずつ検査する","分量に 新しい人数 ÷ 元の人数 を掛ける","小数第一位で四捨五入する（0.5 は切り上げ）","名前と単位はそのまま返す"],
#  "引数":{"items":"{name, amount, unit} の辞書の列（amount は 0 以上の有限の数、unit は空でない文字列）","from_people":"元の人数（1 以上の整数）","to_people":"新しい人数（1 以上の整数）"},
#  "戻り値":"[{\"name\", \"amount\", \"unit\"}]（amount は小数第一位に丸めた float）",
#  "エラー":"人数が 1 未満や整数でない・材料が辞書でない・分量が負や NaN や無限大・単位が空の場合は ValueError",
#  "副作用":"なし（入力の辞書は書き換えない）"}
def scale_ingredients(items, from_people, to_people):
    base = _check_people(from_people, "元の人数")
    target = _check_people(to_people, "新しい人数")
    if not isinstance(items, (list, tuple)):
        raise ValueError("材料は辞書の列にしてください")
    ratio = Fraction(target, base)
    result = []
    for item in items:
        name, amount, unit = _check_item(item)
        scaled = amount * ratio
        # 小数第一位で四捨五入する（正の値なので floor(x*10 + 1/2) で十分）
        rounded = Fraction(math.floor(scaled * 10 + Fraction(1, 2)), 10)
        result.append({"name": name, "amount": float(rounded), "unit": unit})
    return result
