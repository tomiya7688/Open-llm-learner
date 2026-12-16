# 切手の額面と枚数から合計の額を出す（U4504）。額面と枚数の組の一覧を引数で受け取り、合計の額（円）を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"額面と枚数の組の一覧から切手の合計の額（円）を求める"},
#  "処理":["sum_stamp_values: 各組の額面と枚数を検査し、額面に枚数を掛けて合計する"],
#  "補足":"額面と枚数は整数で、0 以上にする。負の値は拒否する。空の一覧は合計 0 円とする。"}


# {"責務":{"sum_stamp_values":"額面と枚数の組の一覧から合計の額（円）を求める"},
#  "処理":["各組が二つ組か確かめる","額面と枚数が bool でない 0 以上の整数か確かめる","額面に枚数を掛けて合計に足す","合計を返す"],
#  "引数":{"items":"(額面（円）, 枚数) の組の一覧"},
#  "戻り値":{"total_yen":"合計の額（円、整数）"},
#  "エラー":"組が二つ組でない、額面または枚数が整数でない、負の時は ValueError"}
def sum_stamp_values(items):
    total = 0
    for item in items:
        # 組は額面と枚数の二つだけでなければならない
        if len(item) != 2:
            raise ValueError("各要素は (額面, 枚数) の二つ組にしてください")
        face, count = item

        # bool は整数として扱わない（True を 1 と誤認しないため）
        if isinstance(face, bool) or not isinstance(face, int) or face < 0:
            raise ValueError("額面は 0 以上の整数（円）で指定してください")
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            raise ValueError("枚数は 0 以上の整数で指定してください")

        # 同じ額面の切手は枚数で掛けてから足す
        total += face * count

    return total
