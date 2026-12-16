# 猫砂の量と頭数と一日の使用量から、交換の目安の日数を求める（U4705）。外部への通信・保存は行わない。
# {"責務":{"module":"猫砂の量・頭数・一日の使用量から、交換までの目安の日数を求める純粋関数を提供する"},
#  "処理":["砂の量と一日の使用量を正の数として確かめる","頭数を 1 以上の整数として確かめる","砂の量を一日の合計使用量で割り、日数を切り上げる"],
#  "補足":"判断（設計書に値が無いため仮に決めた）: 砂の量と使用量はグラム。日数は切り上げ（math.ceil）で、砂が残っている日数の上限として返す。割り算は Decimal で行い、浮動小数の誤差で日数が一日ずれないようにする。"}
import math
from decimal import Decimal


# {"責務":{"_check_positive":"値が数値で、0 より大きい有限の数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限で 0 より大きいか確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、0 以下、または有限でない時は ValueError"}
def _check_positive(value, name):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(name + "は 0 より大きい有限の数にしてください")
    return value


# {"責務":{"litter_change_days":"猫砂の量を一日の合計使用量で割り、交換の目安の日数を切り上げて返す"},
#  "処理":["砂の量と一日の使用量を正の数として確かめる","頭数を 1 以上の整数として確かめる","一日の合計使用量（使用量と頭数の積）を求める","砂の量を合計使用量で割り、切り上げる"],
#  "引数":{"litter_g":"砂の量（グラム、正の数）","cats":"頭数（1 以上の整数）","daily_g_per_cat":"猫一頭の一日の使用量（グラム、正の数）"},
#  "戻り値":{"days":"交換の目安の日数（1 以上の整数、切り上げ）"},
#  "エラー":"砂の量または使用量が 0 以下・数値でない・有限でない、または頭数が 1 未満・整数でない時は ValueError"}
def litter_change_days(litter_g, cats, daily_g_per_cat):
    _check_positive(litter_g, "砂の量")
    _check_positive(daily_g_per_cat, "一頭の一日の使用量")

    # 頭数は bool を除く整数だけを受け付ける（0.5 頭のような値を通さない）
    if isinstance(cats, bool) or not isinstance(cats, int) or cats < 1:
        raise ValueError("頭数は 1 以上の整数で指定してください")

    # 一日の合計使用量と砂の量を Decimal で割る（浮動小数の誤差を避けるため）
    total_daily = Decimal(repr(daily_g_per_cat)) * cats
    days_raw = Decimal(repr(litter_g)) / total_daily

    # 交換の目安は切り上げで返す（残る砂の日数の上限）
    return math.ceil(days_raw)
