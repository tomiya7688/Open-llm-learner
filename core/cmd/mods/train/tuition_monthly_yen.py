# 塾の月謝の月割（円）を求める（U5418）。年間の費用（円）と月数を受け取り、一月あたりの額を返す。
# 外部への通信・ファイル I/O は行わない純粋な関数。
# 判断（設計書に無い具体値）: 費用と月数は整数のみ受け付け、小数・bool・文字列は ValueError とする（円の端数を作らないため）。


# {"責務":{"_check_int":"引数が bool でない整数で、指定の範囲内かを確かめる"},
#  "処理":["bool・小数・文字列などの整数でない値を拒否する","下限未満または上限超えを拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す引数の名前","low":"許す最小値","high":"許す最大値"},
#  "戻り値":{"value":"確かめた整数"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def _check_int(value, name, low, high):
    # bool は int の仲間だが、金額や月数としては扱わない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")
    if value < low or value > high:
        raise ValueError(f"{name} は {low} 以上 {high} 以下で指定してください")
    return value


# {"責務":{"tuition_monthly_yen":"年間の費用と月数から、一月あたりの額（円）を切り上げで求める"},
#  "処理":["費用を 0〜5000000 円、月数を 1〜12 として確かめる","費用を月数で割り、切り上げる"],
#  "引数":{"total_yen":"年間の費用（円、0〜5000000）","months":"月数（1〜12）"},
#  "戻り値":{"monthly_yen":"一月あたりの額（円、整数）"},
#  "エラー":"費用または月数が範囲外、または整数でない時は ValueError",
#  "補足":["式: 月割 = 切り上げ（費用 ÷ 月数）","切り上げは整数の計算で行い、浮動小数点の誤差を避ける"]}
def tuition_monthly_yen(total_yen, months):
    # 各引数を範囲の中で確かめる
    total = _check_int(total_yen, "費用", 0, 5000000)
    count = _check_int(months, "月数", 1, 12)

    # 負の商を使って切り上げを求める（-(-a // b) は a ÷ b の切り上げ）
    return -(-total // count)
