# 漢字の練習にかかる日数を求める（U5419）。覚える漢字の数と一日に練習する字数を受け取り、日数を返す。
# 外部への通信・ファイル I/O は行わない純粋な関数。
# 判断（設計書に無い具体値）: 漢字の数と一日の字数は整数のみ受け付け、小数・bool・文字列は ValueError とする。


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


# {"責務":{"kanji_practice_days":"覚える漢字の数と一日の練習字数から、練習にかかる日数を切り上げで求める"},
#  "処理":["漢字の数を 1〜2000、一日の字数を 1〜50 として確かめる","漢字の数を一日の字数で割り、切り上げる"],
#  "引数":{"kanji_count":"覚える漢字の数（1〜2000）","per_day":"一日に練習する字数（1〜50）"},
#  "戻り値":{"days":"練習にかかる日数（整数）"},
#  "エラー":"漢字の数または一日の字数が範囲外、または整数でない時は ValueError",
#  "補足":["式: 日数 = 切り上げ（漢字の数 ÷ 一日の字数）"]}
def kanji_practice_days(kanji_count, per_day):
    # 各引数を範囲の中で確かめる
    count = _check_int(kanji_count, "漢字の数", 1, 2000)
    daily = _check_int(per_day, "一日の字数", 1, 50)

    # 負の商を使って切り上げを求める（-(-a // b) は a ÷ b の切り上げ）
    return -(-count // daily)
