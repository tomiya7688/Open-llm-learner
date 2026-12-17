# 体重の移動平均（U5423）。日ごとの体重の一覧と期間の日数から、移動平均の一覧を求める。
# 外部への通信・ファイルの読み書きは行わない。
# 判断: 直前 n 件が揃う位置だけを出力する（件数 − 期間 + 1 個）。平均は Decimal で小数第二位に四捨五入（ROUND_HALF_UP）する。体重は int または float（bool を除く）を受け付け、範囲外と NaN は「範囲内でない」として拒否する。

from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_weight":"体重が数値で、20 以上 300 以下のキログラムかを確かめる"},
#  "処理":["bool を含む数値以外を拒否する","範囲外を拒否する（NaN も範囲外として拒否する）"],
#  "引数":{"weight":"一日の体重（キログラム）"},
#  "エラー":"数値でない、または範囲外の時は ValueError"}
def _check_weight(weight):
    if isinstance(weight, bool) or not isinstance(weight, (int, float)):
        raise ValueError("体重は数値で指定してください")
    if not (20 <= weight <= 300):
        raise ValueError("体重は 20 以上 300 以下のキログラムで指定してください")


# {"責務":{"_check_period":"期間の日数が整数で、1 以上 件数以下かを確かめる"},
#  "処理":["bool を含む整数以外を拒否する","1 未満または件数を超える値を拒否する"],
#  "引数":{"period":"期間の日数","count":"体重の件数"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def _check_period(period, count):
    if isinstance(period, bool) or not isinstance(period, int):
        raise ValueError("期間は整数の日数で指定してください")
    if period < 1 or period > count:
        raise ValueError("期間は 1 以上、体重の件数以下で指定してください")


# {"責務":{"weight_moving_average":"日ごとの体重から、期間の日数ごとの移動平均を小数第二位に四捨五入して求める"},
#  "処理":["体重の一覧（リストかタプル）で空でないことを確かめる","期間を _check_period で確かめる","各体重を _check_weight で確かめる","直前 period 件が揃う位置ごとに平均を Decimal で求め、小数第二位に四捨五入する","単位（キログラム）と表示の文を添える"],
#  "引数":{"weights":"日ごとの体重（キログラム）の一覧","period":"期間の日数（1 以上、件数以下）"},
#  "戻り値":{"averages":"移動平均の一覧（キログラム、小数第二位まで）","unit":"単位（キログラム）","text":"表示の文"},
#  "エラー":"一覧でない、空、期間が範囲外、または体重が数値でない・範囲外の時は ValueError"}
def weight_moving_average(weights, period):
    if not isinstance(weights, (list, tuple)):
        raise ValueError("体重は日ごとの体重の一覧で指定してください")
    if len(weights) == 0:
        raise ValueError("体重が一件もありません")
    _check_period(period, len(weights))
    for weight in weights:
        _check_weight(weight)
    # 浮動小数点の誤差を避けるため、文字列経由で Decimal にする
    values = [Decimal(str(weight)) for weight in weights]
    averages = []
    for end in range(period, len(values) + 1):
        window = values[end - period:end]
        average = (sum(window) / Decimal(period)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        averages.append(float(average))
    text = "、".join(f"{average:.2f}" for average in averages)
    return {
        "averages": averages,
        "unit": "キログラム",
        "text": f"期間 {period} 日の移動平均は {text} キログラムです",
    }
