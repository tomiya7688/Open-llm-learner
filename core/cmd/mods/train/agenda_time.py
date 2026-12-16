# 議事の持ち時間を配分する（U4404）。総時間（分）と議事ごとの重みから、各議事の分を整数で求める。
# 外部への通信・保存は行わない。割り算は Fraction で行い、浮動小数の誤差を入れない。
# {"責務":{"module":"総時間を議事の重みに比例させ、整数の分に配分する"},
#  "処理":["_check_total: 総時間が 0 以上の整数か検査する","_check_weights: 重みが空でなく、すべて 0 より大きい実数か検査する","allocate_minutes: 比例配分の切り捨てを求め、余りを先頭から一分ずつ配る"],
#  "補足":"各議事の分は、合計が総時間を超えないように配る。余りは切り捨ての合計との差で、議事の数より少ない。"}

from fractions import Fraction
import math


# {"責務":{"_check_total":"総時間（分）が 0 以上の整数か検査する"},
#  "引数":{"total":"総時間（分）"},
#  "エラー":"整数でない、bool、または負の値の時は ValueError"}
def _check_total(total):
    if isinstance(total, bool) or not isinstance(total, int):
        raise ValueError("総時間は整数の分で指定してください")
    if total < 0:
        raise ValueError("総時間は 0 以上で指定してください")


# {"責務":{"_check_weights":"重みが空でなく、すべて 0 より大きい有限の実数か検査する"},
#  "引数":{"weights":"議事ごとの重みの一覧"},
#  "エラー":"空の一覧、数でない要素、nan・無限大、または 0 以下の値の時は ValueError"}
def _check_weights(weights):
    if not isinstance(weights, (list, tuple)) or len(weights) == 0:
        raise ValueError("重みは一つ以上の一覧で指定してください")
    for weight in weights:
        if isinstance(weight, bool) or not isinstance(weight, (int, float)):
            raise ValueError("重みは数で指定してください")
        if math.isnan(weight) or math.isinf(weight):
            raise ValueError("重みは有限の数で指定してください")
        if weight <= 0:
            raise ValueError("重みは 0 より大きい値で指定してください")


# {"責務":{"allocate_minutes":"総時間を議事の重みに比例させて分に配り、各議事の分の一覧を返す"},
#  "処理":["総時間と重みを検査する","重みの合計に対する比率で、各議事の切り捨て分を求める","切り捨ての合計と総時間の差を、先頭の議事から一分ずつ足す"],
#  "引数":{"total":"総時間（分、整数）","weights":"議事ごとの重みの一覧（正の数）"},
#  "戻り値":{"一覧":"議事ごとの分（整数）。合計は総時間と同じ"},
#  "エラー":"総時間が不正、重みが空・0 以下・数でない時は ValueError"}
def allocate_minutes(total, weights):
    _check_total(total)
    _check_weights(weights)

    # 比率の計算を正確にするため、重みを Fraction にそろえる
    exact_weights = [Fraction(w) for w in weights]
    weight_sum = sum(exact_weights)

    # 各議事の比例配分を切り捨てて整数にする
    shares = [math.floor(Fraction(total) * w / weight_sum) for w in exact_weights]

    # 切り捨てで減った分（議事の数より少ない）を、先頭から一分ずつ配る
    remainder = total - sum(shares)
    for i in range(remainder):
        shares[i] += 1

    return shares
