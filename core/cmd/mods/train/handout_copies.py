# 配布の部数を求める（U5316）。配る人数・一人あたりの部数・予備の割合から必要な部数を求める。
# 判断: 一人あたりの部数は 1 以上の整数とする（設計書に範囲の記載が無いため）。
# {"責務":{"module":"配布に必要な部数を予備込みで求める"},
#  "処理":["_check_int: 整数の入力範囲を検査する","handout_copies: 人数×部数×(1+予備÷100) を切り上げる"],
#  "補足":"計算は Decimal で行い、浮動小数点の誤差で切り上げがずれないようにする。外部への通信・保存は行わない。"}
from decimal import Decimal, ROUND_CEILING


# {"責務":{"_check_int":"整数の入力を検査し、範囲外や型の違う値を拒否する"},
#  "処理":["bool と非整数を拒否する","下限と上限の範囲を検査する"],
#  "引数":{"value":"検査する値","name":"項目名（エラー文に使う）","low":"下限","high":"上限（None なら上限なし）"},
#  "戻り値":{"int":"検査を通った整数"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def _check_int(value, name, low, high):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name}は整数で指定してください")
    if value < low or (high is not None and value > high):
        raise ValueError(f"{name}は{low}以上{high}以下で指定してください")
    return value


# {"責務":{"handout_copies":"配る人数と一人あたりの部数と予備の割合から、必要な部数を求める"},
#  "処理":["人数・部数・予備の割合を検査する","人数×部数×(1+予備÷100) を計算する","切り上げて整数の部数にする","表示用の文字列を作る"],
#  "引数":{"people":"配る人数（1 以上の整数）","per_person":"一人あたりの部数（1 以上の整数）","reserve_percent":"予備の割合（0〜50 の整数）"},
#  "戻り値":{"部数":"必要な部数（整数）","表示":"例: 「30 部」の文字列"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def handout_copies(people, per_person, reserve_percent):
    people = _check_int(people, "人数", 1, None)
    per_person = _check_int(per_person, "一人あたりの部数", 1, None)
    reserve_percent = _check_int(reserve_percent, "予備の割合", 0, 50)

    # 予備を含めた部数を Decimal で求め、小数が出たら切り上げる
    total = Decimal(people) * Decimal(per_person) * (1 + Decimal(reserve_percent) / 100)
    copies = int(total.to_integral_value(rounding=ROUND_CEILING))

    return {"部数": copies, "表示": f"{copies} 部"}
