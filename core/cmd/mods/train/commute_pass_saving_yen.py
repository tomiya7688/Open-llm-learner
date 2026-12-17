# 定期券の節約額を求める（U5517）。片道の運賃・月の乗車の回数・定期代から、差額（円）を返す。
# 外部への通信・ファイルI/O は行わない。
# 判断: 差額が負の時（定期代の方が高い時）はそのまま負の整数で返し、拒否しない。定期代に上限は置かない。
# {"責務":{"module":"片道の運賃・乗車の回数・定期代から定期券の差額（円）を求める"},
#  "処理":["_check_int: bool を除く整数で範囲内か確かめる","commute_pass_saving_yen: 運賃 × 2 × 回数 − 定期代を求める"],
#  "補足":"往復で一か月分の運賃と定期代を比べる。結果は整数の円で、端数は出ない。"}


# {"責務":{"_check_int":"値が bool を除く整数で、指定の範囲内かを確かめる"},
#  "処理":["bool を除く整数か確かめる","範囲外なら拒否する"],
#  "引数":{"value":"確かめる値","low":"下限（含む）","high":"上限（含む）","name":"エラー表示に使う項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"整数でない、bool、または範囲外の時は ValueError"}
def _check_int(value, low, high, name):
    # bool は int の一種だが、円や回数としては扱わない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name}は整数で指定してください")
    if value < low or value > high:
        raise ValueError(f"{name}は {low} 以上 {high} 以下で指定してください")
    return value


# {"責務":{"commute_pass_saving_yen":"片道の運賃・乗車の回数・定期代から定期券の差額（円）を求める"},
#  "処理":["運賃を 100〜1000 円の整数として確かめる","回数を 1〜31 の整数として確かめる","定期代を 0 以上の整数として確かめる","差額 = 運賃 × 2 × 回数 − 定期代を求める"],
#  "引数":{"fare_yen":"片道の運賃（円、100〜1000 の整数）","rides":"月の乗車の回数（1〜31 の整数）","pass_yen":"定期代（円、0 以上の整数）"},
#  "戻り値":{"saving_yen":"差額（円、整数）。正なら節約、負なら定期券の方が高い"},
#  "エラー":"整数でない、範囲外の時は ValueError"}
def commute_pass_saving_yen(fare_yen, rides, pass_yen):
    # 運賃・回数・定期代をそれぞれの範囲で確かめる
    fare = _check_int(fare_yen, 100, 1000, "運賃")
    trips = _check_int(rides, 1, 31, "乗車の回数")
    # 定期代は 0 以上（上限は設計書に無いため置かない）
    pass_cost = _check_int(pass_yen, 0, float("inf"), "定期代")
    # 往復の運賃を一か月分にして、定期代を引く
    return fare * 2 * trips - pass_cost
