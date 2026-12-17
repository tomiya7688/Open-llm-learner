# LED電球の寿命の年数を求める（U5519）。寿命の時間と一日の点灯時間から、使える年数を返す。
# 外部への通信・ファイルI/O は行わない。
# 判断: 寿命と点灯時間は数値（整数または小数）を受け付け、bool は拒否する。
# {"責務":{"module":"寿命の時間と一日の点灯時間から、LED電球が使える年数を求める"},
#  "処理":["_check_number: bool を除く数値で範囲内か確かめる","led_bulb_years: 寿命 ÷ (点灯 × 365) を小数第一位に切り捨てる"],
#  "補足":"切り捨ては Decimal の ROUND_FLOOR を使い、浮動小数点の誤差で値が変わらないようにする。"}
from decimal import Decimal, ROUND_FLOOR


# {"責務":{"_check_number":"値が bool を除く数値で、指定の範囲内かを確かめる"},
#  "処理":["bool を除く数値（int か float）か確かめる","範囲外なら拒否する"],
#  "引数":{"value":"確かめる値","low":"下限（含む）","high":"上限（含む）","name":"エラー表示に使う項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、bool、または範囲外の時は ValueError"}
def _check_number(value, low, high, name):
    # bool は int の一種だが、時間としては扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    # NaN は比較で範囲内に見えないように、先に有限かを確かめる
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(f"{name}は有限の数値で指定してください")
    if value < low or value > high:
        raise ValueError(f"{name}は {low} 以上 {high} 以下で指定してください")
    return value


# {"責務":{"led_bulb_years":"寿命の時間と一日の点灯時間から、LED電球が使える年数を求める"},
#  "処理":["寿命を 1000〜100000 時間の数値として確かめる","点灯時間を 0.1〜24 時間の数値として確かめる","年数 = 寿命 ÷ (点灯 × 365) を求める","小数第一位に切り捨てて float にする"],
#  "引数":{"life_hours":"寿命（時間、1000〜100000）","daily_hours":"一日の点灯時間（時間、0.1〜24）"},
#  "戻り値":{"years":"使える年数（年、小数第一位で切り捨てた float。例: 27.3）"},
#  "エラー":"数値でない、有限でない、範囲外の時は ValueError"}
def led_bulb_years(life_hours, daily_hours):
    # 寿命と点灯時間を範囲内で確かめる
    life = _check_number(life_hours, 1000, 100000, "寿命")
    daily = _check_number(daily_hours, 0.1, 24, "点灯時間")
    # 文字列経由で Decimal にし、float の誤差を避ける
    years = Decimal(str(life)) / (Decimal(str(daily)) * 365)
    # 小数第一位に切り捨てて float にする
    return float(years.quantize(Decimal("0.1"), rounding=ROUND_FLOOR))
