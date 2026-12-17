# 歩数から距離を求める（U5318）。歩数と身長から歩幅を出し、距離（キロメートル）を求める。
# 判断: 表示は「○.○○ キロメートル」の形とし、真偽値の入力は拒否する。
# {"責務":{"module":"歩数と身長から歩いた距離（キロメートル）を求める"},
#  "処理":["_check_number: 数値の範囲を検査する","steps_to_km: 歩幅を求め、歩数×歩幅÷1000 を小数第二位に四捨五入する"],
#  "補足":"計算は Decimal で行う。外部への通信・保存は行わない。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_number":"数値の入力が範囲内か検査し、Decimal にする"},
#  "処理":["bool と数値以外を拒否する","Decimal に変換して下限と上限を検査する"],
#  "引数":{"value":"検査する値","name":"項目名（エラー文に使う）","low":"下限","high":"上限"},
#  "戻り値":{"Decimal":"検査を通った値"},
#  "エラー":"数値でない、または範囲外の時は ValueError"}
def _check_number(value, name, low, high):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    number = Decimal(str(value))
    if number < low or number > high:
        raise ValueError(f"{name}は{low}以上{high}以下で指定してください")
    return number


# {"責務":{"steps_to_km":"歩数と身長から歩いた距離（キロメートル）を求める"},
#  "処理":["歩数と身長を検査する","歩幅（メートル）= 身長×0.415÷100 を求める","歩数×歩幅÷1000 を小数第二位に四捨五入する","表示用の文字列を作る"],
#  "引数":{"steps":"歩数（0〜200000 の整数）","height_cm":"身長（センチメートル、100〜220）"},
#  "戻り値":{"距離":"距離（キロメートル、小数第二位）","表示":"例: 「1.23 キロメートル」の文字列"},
#  "エラー":"数値でない、または範囲外の時は ValueError"}
def steps_to_km(steps, height_cm):
    steps = _check_number(steps, "歩数", 0, 200000)
    height_cm = _check_number(height_cm, "身長", 100, 220)

    # 歩幅（メートル）= 身長 × 0.415 ÷ 100
    stride_m = height_cm * Decimal("0.415") / 100
    # 距離（キロメートル）= 歩数 × 歩幅 ÷ 1000、小数第二位に四捨五入
    distance = (steps * stride_m / 1000).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    return {"距離": float(distance), "表示": f"{distance} キロメートル"}
