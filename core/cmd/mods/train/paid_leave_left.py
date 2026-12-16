# 有給休暇の残日数を求める（U4605）。付与された日数と使った日数を引数で受け取り、残りの日数を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"付与された有給休暇の日数から使った日数を引き、残りの日数を求める"},
#  "処理":["_check_non_negative: 日数が 0 以上で有限か確かめる","paid_leave_remaining: 付与から使用を引き、負になる時は拒否する"],
#  "補足":"日数が両方とも整数の時は整数で返し、どちらかが小数の時は小数で返す。小数の計算は Decimal で行い、浮動小数の誤差を避ける。"}
from decimal import Decimal


# {"責務":{"_check_non_negative":"日数が数値で有限かつ 0 以上であることを確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","nan と無限大を拒否する","0 未満なら拒否する"],
#  "引数":{"value":"確かめる日数","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた日数（そのまま返す）"},
#  "エラー":"数値でない、有限でない、または負の時は ValueError"}
def _check_non_negative(value, name):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数で指定してください")
    if value < 0:
        raise ValueError(name + "は 0 以上で指定してください")
    return value


# {"責務":{"paid_leave_remaining":"付与された日数から使った日数を引き、残りの日数を返す"},
#  "処理":["付与日数と使用日数を 0 以上の数として確かめる","使用日数が付与日数を超える時は拒否する","付与から使用を引く","両方が整数なら整数、それ以外は小数で返す"],
#  "引数":{"granted_days":"付与された日数（0 以上）","used_days":"使った日数（0 以上、付与日数以下）"},
#  "戻り値":{"remaining_days":"残りの日数（付与日数と同じ型の数値）"},
#  "エラー":"付与日数・使用日数のいずれかが負、数値でない、有限でない、または使用日数が付与日数を超える時は ValueError"}
def paid_leave_remaining(granted_days, used_days):
    _check_non_negative(granted_days, "付与された日数")
    _check_non_negative(used_days, "使った日数")

    # 文字列経由で Decimal にして、小数の誤差を避けながら比べる
    granted = Decimal(repr(granted_days))
    used = Decimal(repr(used_days))
    if used > granted:
        raise ValueError("使った日数は付与された日数以下で指定してください")

    remaining = granted - used

    # 両方が整数なら整数で返し、小数が混じる時は小数で返す
    if isinstance(granted_days, int) and isinstance(used_days, int):
        return int(remaining)
    return float(remaining)
