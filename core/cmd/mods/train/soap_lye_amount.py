# 油の種類と油の重さから石けんに必要な苛性ソーダの量をグラムで出し、安全の注意を添える（U5215）。
# 外部への通信・保存は行わない。
# 判断の記録（設計書に無い値を仮に決めた）:
#   - 油 1 グラムあたりの苛性ソーダ量（鹸化価の換算値）は、オリーブ 0.134、ココナッツ 0.178、米ぬか 0.128 とする。
#     実際の製法では油の成分表で確かめる必要があるため、この値は仮の値である。
#   - 油の重さは 0 より大きい数とし、結果は小数第一位で四捨五入して整数グラムにする。
#   - 注意文は結果に必ず含める（手袋の着用と換気）。
# {"責務":{"module":"油の種類と重さから苛性ソーダの量と安全の注意を求める"},
#  "処理":["_check_oil_grams: 油の重さが正の数か確かめる","soap_lye_amount: 油の種類の鹸化価に重さを掛け、整数グラムに丸め、注意を付ける"],
#  "補足":"注意は必ず表示する決まりとし、省略しない。"}
from decimal import Decimal, ROUND_HALF_UP


# 油の種類ごとの、油 1 グラムあたりの苛性ソーダ量（グラム、仮の値）
SAPONIFICATION_VALUE = {
    "オリーブ": Decimal("0.134"),
    "ココナッツ": Decimal("0.178"),
    "米ぬか": Decimal("0.128"),
}

# 結果に必ず添える安全の注意
SAFETY_NOTE = "手袋を着用し、換気の良い場所で作業してください。"


# {"責務":{"_check_oil_grams":"油の重さが正の有限の数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限で 0 より大きいか確かめる"],
#  "引数":{"oil_g":"油の重さ（グラム）"},
#  "戻り値":{"oil_g":"確かめた油の重さ（そのまま返す）"},
#  "エラー":"数値でない、有限でない、0 以下の時は ValueError"}
def _check_oil_grams(oil_g):
    if isinstance(oil_g, bool) or not isinstance(oil_g, (int, float)):
        raise ValueError("油の重さは数値で指定してください")
    if oil_g != oil_g or oil_g in (float("inf"), float("-inf")):
        raise ValueError("油の重さは有限の数にしてください")
    if oil_g <= 0:
        raise ValueError("油の重さは 0 より大きくしてください")
    return oil_g


# {"責務":{"soap_lye_amount":"油の種類と重さから必要な苛性ソーダの量と安全の注意を求める"},
#  "処理":["油の重さを確かめる","油の種類が既知か確かめる","鹸化価に重さを掛け、小数第一位で四捨五入して整数にする","注意を付けて返す"],
#  "引数":{"oil_type":"油の種類（オリーブ・ココナッツ・米ぬかのいずれか）","oil_g":"油の重さ（グラム、0 より大きい）"},
#  "戻り値":{"グラム":"必要な苛性ソーダの量（整数グラム）","単位":"グラム","注意":"安全の注意の文"},
#  "エラー":"油の種類が不明、油の重さが 0 以下や数値でない時は ValueError"}
def soap_lye_amount(oil_type, oil_g):
    _check_oil_grams(oil_g)
    if oil_type not in SAPONIFICATION_VALUE:
        raise ValueError("油の種類はオリーブ・ココナッツ・米ぬかのいずれかにしてください")

    # 浮動小数の誤差を避けるため、文字列経由の Decimal で計算する
    raw = SAPONIFICATION_VALUE[oil_type] * Decimal(repr(oil_g))

    # 整数グラムに四捨五入する
    grams = int(raw.quantize(Decimal("1"), rounding=ROUND_HALF_UP))

    return {"グラム": grams, "単位": "グラム", "注意": SAFETY_NOTE}
