# 不快指数を求める（U4513）。気温（摂氏）と湿度（%）を受け取り、不快指数を小数第一位で返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"気温と湿度から不快指数を求める"},
#  "処理":["_check_number: 数値で有限かを確かめる","_check_humidity: 湿度が 0 以上 100 以下かを確かめる","discomfort_index: 式で不快指数を求め、小数第一位に丸める"],
#  "補足":"式は一般的な不快指数の式（0.81T + 0.01H(0.99T - 14.3) + 46.3）を用いる。設計書に段階の区切りが無いため、段階は返さない。"}
import math


# {"責務":{"_check_number":"値が bool でなく有限の数であることを確かめ、拒否する"},
#  "処理":["bool を除く数値かを確かめる","nan や無限大を拒否する"],
#  "引数":{"value":"検査する値","name":"エラー表示に使う引数名"},
#  "戻り値":{"float":"検査した値"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _check_number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数で指定してください")
    return float(value)


# {"責務":{"discomfort_index":"気温と湿度から不快指数を求め、小数第一位に丸める"},
#  "処理":["気温と湿度が数値で有効な範囲か確かめる","式で不快指数を求める","小数第一位に丸める"],
#  "引数":{"temp_c":"気温（摂氏）","humidity_pct":"湿度（%、0 以上 100 以下）"},
#  "戻り値":{"float":"不快指数（小数第一位）"},
#  "エラー":"気温が数値でない、湿度が 0 から 100 の範囲外、または有限でない時は ValueError"}
def discomfort_index(temp_c, humidity_pct):
    t = _check_number(temp_c, "temp_c")
    h = _check_number(humidity_pct, "humidity_pct")
    if h < 0 or h > 100:
        raise ValueError("湿度は 0 以上 100 以下で指定してください")

    # 一般的な式: 0.81T + 0.01H(0.99T - 14.3) + 46.3
    index = 0.81 * t + 0.01 * h * (0.99 * t - 14.3) + 46.3
    return round(index, 1)
