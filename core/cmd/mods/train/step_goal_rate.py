# 歩数の達成率を求める（U5506）。歩数と目標の歩数から、達成率（パーセント）を小数第一位で返す。
# 外部への通信・保存は行わない。純粋な関数。
# 判断: 戻り値は小数第一位の float（単位は %）。表示は呼び出し側が「XX.X%」の形にする。
# {"責務":{"module":"歩数と目標の歩数から達成率（%）を小数第一位で求める"},
#  "処理":["_check_int: 整数であることと範囲を確かめる","step_goal_rate: 達成率 = 歩数 ÷ 目標 × 100 を小数第一位に四捨五入する"],
#  "補足":"端数の四捨五入は Decimal の ROUND_HALF_UP で行い、浮動小数点の誤差で値がずれないようにする。"}
from decimal import Decimal, ROUND_HALF_UP

# 判断: 目標の歩数は 1000〜50000、歩数は 0〜100000 とする（設計書の範囲）
_GOAL_MIN = 1000
_GOAL_MAX = 50000
_STEPS_MIN = 0
_STEPS_MAX = 100000


# {"責務":{"_check_int":"値が整数で、指定の範囲に入っているかを確かめる"},
#  "処理":["bool を除く整数であるか確かめる","範囲の外なら拒否する"],
#  "引数":{"value":"確かめる値","low":"下限（含む）","high":"上限（含む）","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた整数"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def _check_int(value, low, high, name):
    # bool は int の一種だが、真偽値を数として受け取らない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")
    if value < low or value > high:
        raise ValueError(f"{name} は {low} 以上 {high} 以下で指定してください")
    return value


# {"責務":{"step_goal_rate":"歩数と目標の歩数から達成率（%）を小数第一位で求める"},
#  "処理":["歩数と目標の歩数を範囲の中で確かめる","歩数 ÷ 目標 × 100 を計算する","小数第一位に四捨五入する"],
#  "引数":{"steps":"歩数（整数、0〜100000）","goal":"目標の歩数（整数、1000〜50000）"},
#  "戻り値":{"rate":"達成率（%、小数第一位の float）"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def step_goal_rate(steps, goal):
    steps = _check_int(steps, _STEPS_MIN, _STEPS_MAX, "歩数")
    goal = _check_int(goal, _GOAL_MIN, _GOAL_MAX, "目標の歩数")

    # Decimal で割り算し、誤差なく小数第一位に四捨五入する
    raw = Decimal(steps) / Decimal(goal) * Decimal(100)
    rounded = raw.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return float(rounded)
