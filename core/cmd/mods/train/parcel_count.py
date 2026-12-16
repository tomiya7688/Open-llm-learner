# 荷物の個数集計（U4725）。荷物の大きさと個数の並びを受け取り、大きさ別の個数の合計を返す。
# 外部への通信・保存は行わない。
# 判断（設計書に無い値）: 大きさは空でない文字列（例: 「小」「中」「大」）を認める。個数は 0 以上の整数とする。戻り値は大きさの名前順に並べる。
# {"責務":{"module":"荷物の大きさと個数から大きさ別の合計を求める"},
#  "処理":["_check_parcel: 大きさと個数の一行を検査する","parcel_totals: 大きさごとに個数を足し、名前順の辞書にして返す"],
#  "補足":"個数 0 の荷物は合計に 0 を足すだけで、一覧には大きさとして残す。"}


# {"責務":{"_check_parcel":"荷物の一行（大きさ, 個数）を検査し、個数を整数で返す"},
#  "処理":["(大きさ, 個数) の組か確かめる","大きさが空でない文字列か確かめる","個数が 0 以上の整数か確かめる（bool は拒否）"],
#  "引数":{"parcel":"(大きさの名前, 個数) の組"},
#  "戻り値":{"size":"大きさの名前","count":"個数（整数）"},
#  "エラー":"組の形が違う、大きさが空・非文字列、個数が負・非整数の時は ValueError"}
def _check_parcel(parcel):
    if not isinstance(parcel, (tuple, list)) or len(parcel) != 2:
        raise ValueError("荷物は (大きさ, 個数) の組で指定してください")
    size, count = parcel
    if not isinstance(size, str) or size.strip() == "":
        raise ValueError("荷物の大きさは空でない文字列で指定してください")
    if isinstance(count, bool) or not isinstance(count, int):
        raise ValueError("荷物の個数は整数で指定してください")
    if count < 0:
        raise ValueError("荷物の個数は 0 以上で指定してください")
    return size, count


# {"責務":{"parcel_totals":"荷物の大きさごとに個数を合計し、大きさ別の一覧を返す"},
#  "処理":["一覧が空なら拒否する","各行を検査する","大きさごとに個数を足す","大きさの名前順に並べて返す"],
#  "引数":{"parcels":"(大きさの名前, 個数) の並び。個数は 0 以上の整数"},
#  "戻り値":{"totals":"大きさの名前をキーにし、個数の合計を値にした辞書（名前順）"},
#  "エラー":"一覧が空、または行の形・大きさ・個数が不正な時は ValueError"}
def parcel_totals(parcels):
    if parcels is None or len(parcels) == 0:
        raise ValueError("荷物の一覧が空です")

    # 大きさごとの合計を、大きさの名前をキーにして数える
    totals = {}
    for parcel in parcels:
        size, count = _check_parcel(parcel)
        totals[size] = totals.get(size, 0) + count

    # 大きさの名前順に並べ替えて返す
    return dict(sorted(totals.items()))
