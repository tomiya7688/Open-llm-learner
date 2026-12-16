# 杯数と一杯の湯の量と濃さの段からコーヒーの豆の量をグラムで出す（U5213）。外部への通信・保存は行わない。
# 判断の記録（設計書に無い値・式の解釈を仮に決めた）:
#   - 設計書の「湯の量に濃さの比を掛ける」は、比が「豆 1 に対する湯の量」（1 対 15 など）を表すため、
#     実際には「湯の量を比で割って豆の量を出す」として実装する。掛けると値が大きすぎて不合理になるため。
#   - 杯数は 1 以上 20 以下の整数、一杯の湯の量は 0 より大きい数とする。
#   - 0.5 グラム単位には四捨五入（ROUND_HALF_UP）で丸める。
# {"責務":{"module":"杯数と湯の量と濃さからコーヒーの豆の量をグラムで求める"},
#  "処理":["_check_cups: 杯数が 1 以上 20 以下の整数か確かめる","_check_water: 一杯の湯の量が正の数か確かめる","coffee_dose: 湯の総量を比で割り、0.5 グラム単位に丸める"],
#  "補足":"濃さの段は薄め 15、普通 16、濃いめ 17 の比を使う。"}
from decimal import Decimal, ROUND_HALF_UP


# 濃さの段ごとの「豆 1 に対する湯の量」の比
STRENGTH_RATIO = {"薄め": 15, "普通": 16, "濃いめ": 17}


# {"責務":{"_check_cups":"杯数が 1 以上 20 以下の整数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か確かめる","1 以上 20 以下か確かめる"],
#  "引数":{"cups":"杯数"},
#  "戻り値":{"cups":"確かめた杯数（そのまま返す）"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def _check_cups(cups):
    if isinstance(cups, bool) or not isinstance(cups, int):
        raise ValueError("杯数は整数で指定してください")
    if cups < 1 or cups > 20:
        raise ValueError("杯数は 1 以上 20 以下にしてください")
    return cups


# {"責務":{"_check_water":"一杯の湯の量が正の有限の数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限で 0 より大きいか確かめる"],
#  "引数":{"water_ml":"一杯の湯の量（ミリリットル）"},
#  "戻り値":{"water_ml":"確かめた湯の量（そのまま返す）"},
#  "エラー":"数値でない、有限でない、0 以下の時は ValueError"}
def _check_water(water_ml):
    if isinstance(water_ml, bool) or not isinstance(water_ml, (int, float)):
        raise ValueError("湯の量は数値で指定してください")
    if water_ml != water_ml or water_ml in (float("inf"), float("-inf")):
        raise ValueError("湯の量は有限の数にしてください")
    if water_ml <= 0:
        raise ValueError("湯の量は 0 より大きくしてください")
    return water_ml


# {"責務":{"coffee_dose":"杯数と一杯の湯の量と濃さの段から豆の量を 0.5 グラム単位で求める"},
#  "処理":["杯数・湯の量を確かめる","濃さの段が既知か確かめる","湯の総量を比で割る","0.5 グラム単位に四捨五入する"],
#  "引数":{"cups":"杯数（1 以上 20 以下の整数）","water_ml_per_cup":"一杯の湯の量（ミリリットル、0 より大きい）","strength":"濃さの段（薄め・普通・濃いめのいずれか）"},
#  "戻り値":{"グラム":"豆の量（0.5 グラム単位の数値）","単位":"グラム"},
#  "エラー":"杯数・湯の量が範囲外または不正、濃さの段が不明な時は ValueError"}
def coffee_dose(cups, water_ml_per_cup, strength):
    _check_cups(cups)
    _check_water(water_ml_per_cup)
    if strength not in STRENGTH_RATIO:
        raise ValueError("濃さは薄め・普通・濃いめのいずれかにしてください")

    # 浮動小数の誤差を避けるため、文字列経由の Decimal で計算する
    total_water = Decimal(repr(water_ml_per_cup)) * cups
    raw = total_water / Decimal(STRENGTH_RATIO[strength])

    # 0.5 グラム単位に四捨五入する（0.5 を単位として 2 倍して整数に丸め、戻す）
    grams = (raw * 2).quantize(Decimal("1"), rounding=ROUND_HALF_UP) / 2

    return {"グラム": float(grams), "単位": "グラム"}
