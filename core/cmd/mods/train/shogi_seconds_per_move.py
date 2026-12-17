# 将棋の一手あたりの持ち時間（秒）を求める（U5417）。持ち時間（分）と予想の手数を受け取り、一手の秒数を返す。
# 外部への通信・ファイル I/O は行わない純粋な関数。
# 判断（設計書に無い具体値）: 持ち時間と手数は整数のみ受け付け、小数・bool・文字列は ValueError とする。
# 判断（設計書に無い具体値）: 四捨五入で半分の値は切り上げ（ROUND_HALF_UP 相当）とする。


# {"責務":{"_check_int":"引数が bool でない整数で、指定の範囲内かを確かめる"},
#  "処理":["bool・小数・文字列などの整数でない値を拒否する","下限未満または上限超えを拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す引数の名前","low":"許す最小値","high":"許す最大値"},
#  "戻り値":{"value":"確かめた整数"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def _check_int(value, name, low, high):
    # bool は int の仲間だが、数量としては扱わない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")
    if value < low or value > high:
        raise ValueError(f"{name} は {low} 以上 {high} 以下で指定してください")
    return value


# {"責務":{"shogi_seconds_per_move":"持ち時間と予想の手数から、一手あたりの持ち時間（秒）を求める"},
#  "処理":["持ち時間を 1〜600 分、手数を 1〜300 として確かめる","持ち時間を秒にして手数で割る","半分の値は切り上げて整数の秒にする"],
#  "引数":{"minutes":"持ち時間（分、1〜600）","moves":"予想の手数（1〜300）"},
#  "戻り値":{"seconds":"一手あたりの秒数（整数）"},
#  "エラー":"持ち時間または手数が範囲外、または整数でない時は ValueError",
#  "補足":["式: 秒数 = 四捨五入（持ち時間 × 60 ÷ 手数）","四捨五入は整数の計算で行い、誤差を避ける（floor((2N + M) / 2M)）"]}
def shogi_seconds_per_move(minutes, moves):
    # 各引数を範囲の中で確かめる
    m = _check_int(minutes, "持ち時間", 1, 600)
    n = _check_int(moves, "手数", 1, 300)

    # 分を秒にした値を N、手数を M として、N ÷ M の四捨五入を整数で求める
    numerator = m * 60
    # 半分は切り上げになるよう、2 倍した分子に M を足してから 2M で割る
    return (2 * numerator + n) // (2 * n)
