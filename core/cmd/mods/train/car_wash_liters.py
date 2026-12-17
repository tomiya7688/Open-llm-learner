# 洗車の水の量を求める（U5406）。洗う時間と水の流量から、使う水の量（リットル）を求める。
# 外部への通信・ファイルの読み書きは行わない。
# 判断: 結果は {"値": 小数第一位の数値, "表示": "12.3 リットル"} の辞書で返す（表示の形を試験で確かめるため）。
# 判断: 数値は整数または小数を受け付け、真偽値（True / False）は数値として扱わず拒否する。
# {"責務":{"module":"洗う時間と水の流量から水の量（リットル）を求める"},
#  "処理":["_require_number: 数値の型と範囲を確かめる","car_wash_liters: 時間 × 流量を小数第一位に四捨五入する"],
#  "補足":"端数は四捨五入（ROUND_HALF_UP）。Decimal で計算し、浮動小数点の誤差を避ける。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_require_number":"数値（整数または小数）の型と範囲を確かめる"},
#  "処理":["真偽値や数値以外の型なら拒否する","範囲の外なら拒否する"],
#  "引数":{"name":"項目名（エラー文に使う）","value":"確かめる値","low":"下限（含む）","high":"上限（含む）"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"型が違う、または範囲外、NaN、無限大の時は ValueError"}
def _require_number(name, value, low, high):
    # True / False は int の一種だが、水の量の計算では数値として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    # NaN や無限大は範囲の比較で外れるため、ここで拒否される
    if not low <= value <= high:
        raise ValueError(f"{name} は {low} 以上 {high} 以下で指定してください")
    return value


# {"責務":{"car_wash_liters":"洗う時間と水の流量から、洗車に使う水の量（リットル）を求める"},
#  "処理":["時間は 1〜120 分、流量は 1.0〜20.0 リットル毎分か確かめる","時間 × 流量を Decimal にして小数第一位に四捨五入する","表示の文字列を作る"],
#  "引数":{"minutes":"洗う時間（分）、1〜120","flow_lpm":"水の流量（リットル毎分）、1.0〜20.0"},
#  "戻り値":{"値":"水の量（リットル）、小数第一位の数値","表示":"水の量と単位の文字列（例: 12.3 リットル）"},
#  "エラー":"範囲の外、または数値でない時は ValueError"}
def car_wash_liters(minutes, flow_lpm):
    minutes = _require_number("時間", minutes, 1, 120)
    flow_lpm = _require_number("流量", flow_lpm, 1.0, 20.0)

    # 文字列から Decimal にして、二進数の誤差を入れずに掛ける
    amount = Decimal(str(minutes)) * Decimal(str(flow_lpm))
    rounded = amount.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    # 0 の時に「-0.0」と出さないよう、符号を外す
    if rounded == 0:
        rounded = abs(rounded)

    return {"値": float(rounded), "表示": f"{rounded:f} リットル"}
