# 畑の面積と土の酸度から撒く石灰の量（キログラム）を求める（U5013）。
# 外部への通信・保存は行わない。
# {"責務":{"module":"畑の面積と酸度の差から必要な石灰の量を求める"},
#  "処理":["_check_number: 数値が範囲内の有限の数か確かめる","soil_lime_amount: 目標との差に応じた係数を面積に掛け、小数第一位に丸める"],
#  "補足":"判断（設計書に無い値を仮に決めた）: 係数は酸度一の差あたり 1 平方メートルに 0.15 キログラムとする。差は 2.0 を上限にする。目標の酸度は 6.5（中性寄り）を既定とする。酸度が目標以上の時は石灰を撒かず 0 キログラムを返す。面積は 0 より大きく 100000 平方メートル以下、酸度は 0 以上 14 以下とする。"}
from decimal import Decimal, ROUND_HALF_UP

# 酸度一の差あたりの石灰の量（キログラム毎平方メートル、仮）
LIME_PER_PH_PER_M2 = 0.15
# 係数に使う酸度の差の上限（仮）
MAX_PH_DIFFERENCE = 2.0
# 目標の酸度の既定値（仮）
DEFAULT_TARGET_PH = 6.5
# 面積の上限（平方メートル、仮）
MAX_AREA_M2 = 100000
# 酸度の範囲
MIN_PH = 0
MAX_PH = 14


# {"責務":{"_check_number":"値が数値で、指定した範囲に入る有限の数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限で範囲内か確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名","low":"下限（含む）","high":"上限（含む、None なら上限なし）","exclusive_low":"下限を含まないなら真"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、有限でない、範囲外の時は ValueError"}
def _check_number(value, name, low, high, exclusive_low=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数にしてください")
    if (value <= low) if exclusive_low else (value < low):
        raise ValueError(name + "が範囲外です")
    if high is not None and value > high:
        raise ValueError(name + "が範囲外です")
    return value


# {"責務":{"soil_lime_amount":"畑の面積と酸度から撒く石灰の量を求め、キログラムで返す"},
#  "処理":["面積と酸度を範囲内の数として確かめる","目標との差を求める","差が 0 以下なら 0 を返す","差を上限で抑えて係数を求め、面積に掛ける","小数第一位に四捨五入する"],
#  "引数":{"area_m2":"畑の面積（平方メートル、0 より大きく 100000 以下）","current_ph":"土の現在の酸度（0〜14）","target_ph":"目標の酸度（0〜14、既定は 6.5）"},
#  "戻り値":{"石灰の量(kg)":"撒く石灰の量（キログラム、小数第一位の数値、0 以上）"},
#  "エラー":"面積や酸度が数値でない、有限でない、範囲外の時は ValueError"}
def soil_lime_amount(area_m2, current_ph, target_ph=DEFAULT_TARGET_PH):
    _check_number(area_m2, "面積", 0, MAX_AREA_M2, exclusive_low=True)
    _check_number(current_ph, "現在の酸度", MIN_PH, MAX_PH)
    _check_number(target_ph, "目標の酸度", MIN_PH, MAX_PH)

    # 酸度が目標以上なら石灰は要らない
    difference = target_ph - current_ph
    if difference <= 0:
        return {"石灰の量(kg)": 0.0}

    # 差に応じた係数（差は上限で抑える）を面積に掛ける
    coefficient = LIME_PER_PH_PER_M2 * min(difference, MAX_PH_DIFFERENCE)
    raw = area_m2 * coefficient

    # 表示用に小数第一位で四捨五入する（浮動小数の誤差を避けるため Decimal を使う）
    rounded = Decimal(repr(raw)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return {"石灰の量(kg)": float(rounded)}
