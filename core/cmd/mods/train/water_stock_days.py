# 飲料水の備蓄が何日分足りるかを求める（U4624）。人数・一人一日の量（L）・備蓄の量（L）を引数で受け取り、足りる日数を返す。
# 外部への通信・保存は行わない。日数は整数で、小数は切り捨てる。
# {"責務":{"module":"備蓄の量を人数と一人一日の量の積で割り、足りる日数を切り捨てて求める"},
#  "処理":["_check_people: 人数が 1 以上の整数か確かめる","_check_amount: 量が数値で有限か確かめる","water_stock_days: 人数と一人一日の量の積で備蓄の量を割り、切り捨てる"],
#  "補足":"一人一日の量は 0 より大きい数とする。備蓄の量は 0 以上とする。"}
from decimal import Decimal


# {"責務":{"_check_people":"人数が 1 以上の整数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か確かめる","1 以上か確かめる"],
#  "引数":{"people":"人数"},
#  "戻り値":{"people":"確かめた人数（そのまま返す）"},
#  "エラー":"整数でない、または 1 未満の時は ValueError"}
def _check_people(people):
    # bool は整数として扱わない（True を 1 と誤認しないため）
    if isinstance(people, bool) or not isinstance(people, int):
        raise ValueError("人数は整数で指定してください")
    if people < 1:
        raise ValueError("人数は 1 以上にしてください")
    return people


# {"責務":{"_check_amount":"量が数値で有限か確かめ、下限（0 または 0 より大きい）を守っているか確かめる"},
#  "処理":["bool を除く int か float か確かめる","NaN と無限大を拒否する","下限に達しているか確かめる"],
#  "引数":{"amount":"確かめる量（L）","name":"エラー文に出す項目名","allow_zero":"0 を許すか（備蓄の量は True、一人一日の量は False）"},
#  "戻り値":{"amount":"確かめた量（そのまま返す）"},
#  "エラー":"数値でない、有限でない、または下限を守らない時は ValueError"}
def _check_amount(amount, name, allow_zero):
    if isinstance(amount, bool) or not isinstance(amount, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    # NaN と無限大を拒否する（NaN は自分自身と等しくない）
    if amount != amount or amount in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数にしてください")
    if allow_zero:
        if amount < 0:
            raise ValueError(name + "は 0 以上にしてください")
    elif amount <= 0:
        raise ValueError(name + "は 0 より大きくしてください")
    return amount


# {"責務":{"water_stock_days":"備蓄の水が人数と一人一日の量で何日分足りるかを整数で返す"},
#  "処理":["人数と量を確かめる","人数と一人一日の量の積（一日の必要量）を求める","備蓄の量を一日の必要量で割り、小数を切り捨てる"],
#  "引数":{"people":"人数（1 以上の整数）","liters_per_person_day":"一人一日の量（L、0 より大きい数）","stock_liters":"備蓄の量（L、0 以上の数）"},
#  "戻り値":{"days":"足りる日数（整数、切り捨て）"},
#  "エラー":"人数が 1 未満、量が不正な時は ValueError"}
def water_stock_days(people, liters_per_person_day, stock_liters):
    _check_people(people)
    _check_amount(liters_per_person_day, "一人一日の量", allow_zero=False)
    _check_amount(stock_liters, "備蓄の量", allow_zero=True)

    # 浮動小数の誤差を避けるため、文字列経由で Decimal にして計算する
    daily_total = Decimal(repr(people)) * Decimal(repr(liters_per_person_day))
    days = Decimal(repr(stock_liters)) // daily_total
    return int(days)
