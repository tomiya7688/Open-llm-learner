# 箱の高さと制限の高さ、一段あたりの箱の数から、パレットの段数と積める箱の数を求める（U5015）。
# 外部への通信・保存は行わない。
# {"責務":{"module":"パレットに箱を積むときの段数と積める箱の数を求める"},
#  "処理":["_check_positive: 高さが 0 より大きい有限の数か確かめる","_check_count: 一段の箱の数が 1 以上の整数か確かめる","pallet_stack_count: 制限の高さを箱の高さで割って切り捨て、段数に一段の箱の数を掛ける"],
#  "補足":"判断（設計書に無い値を仮に決めた）: 設計書の『パレットの数』は、一段あたりに置く箱の数として扱う（箱の数を段数に掛ける式に合わせるため）。箱が制限の高さを超える時は ValueError とする。割り算は Decimal で行い、浮動小数の誤差で段数が減らないようにする。"}
from decimal import Decimal, ROUND_FLOOR


# {"責務":{"_check_positive":"高さなどの値が数値で、0 より大きい有限の数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限で 0 より大きいか確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、0 以下、または有限でない時は ValueError"}
def _check_positive(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")) or value <= 0:
        raise ValueError(name + "は 0 より大きい有限の数にしてください")
    return value


# {"責務":{"_check_count":"一段の箱の数が 1 以上の整数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か確かめる","1 以上か確かめる"],
#  "引数":{"value":"確かめる値"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"整数でない、または 1 未満の時は ValueError"}
def _check_count(value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("一段の箱の数は整数で指定してください")
    if value < 1:
        raise ValueError("一段の箱の数は 1 以上にしてください")
    return value


# {"責務":{"pallet_stack_count":"パレットの段数と積める箱の数を求めて返す"},
#  "処理":["高さと箱の数を検査する","箱の高さが制限の高さを超えないか確かめる","制限の高さを箱の高さで割り、小数を切り捨てて段数にする","段数に一段の箱の数を掛けて積める箱の数にする"],
#  "引数":{"box_height_cm":"箱の高さ（センチメートル、正の数）","limit_height_cm":"積み上げの制限の高さ（センチメートル、正の数）","boxes_per_layer":"一段に置く箱の数（1 以上の整数）"},
#  "戻り値":{"段数":"積める段数（単位は段、整数）","積める箱の数":"積める箱の総数（整数）"},
#  "エラー":"数値の検査に失敗、一段の箱の数が整数でない、箱が制限の高さを超える時は ValueError"}
def pallet_stack_count(box_height_cm, limit_height_cm, boxes_per_layer):
    _check_positive(box_height_cm, "箱の高さ")
    _check_positive(limit_height_cm, "制限の高さ")
    _check_count(boxes_per_layer)

    box = Decimal(repr(box_height_cm))
    limit = Decimal(repr(limit_height_cm))
    if box > limit:
        raise ValueError("箱の高さが制限の高さを超えています")

    # 段数は制限の高さを箱の高さで割って切り捨てる
    tiers = int((limit / box).to_integral_value(rounding=ROUND_FLOOR))

    return {"段数": tiers, "積める箱の数": tiers * boxes_per_layer}
