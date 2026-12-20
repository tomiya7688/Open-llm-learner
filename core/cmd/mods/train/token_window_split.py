# トークン列を、重なりを持つ一定長の窓に分ける（設計書 docs/design/user-utilities-18.md の R21）。
# 外部への通信・保存・乱数は行わない純粋関数のみを置く。
# 判断: 窓は先頭から stride ずつずらして切り出し、窓の終わりが列の末尾に届いた時点で、残りの全部を最後の窓にして止める。

# {"責務":{"_check_int_value":"値が bool でない整数で、下限以上であるか確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か確かめる","下限以上か確かめる"],
#  "引数":{"value":"確かめる値","low":"下限（含む）","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"整数でない時は TypeError、下限未満の時は ValueError",
#  "補足":"bool は True=1 と誤認しないため整数として扱わない"}
def _check_int_value(value, low, name):
    # bool は整数として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + "は整数で指定してください")
    if value < low:
        raise ValueError(name + "は " + str(low) + " 以上にしてください")
    return value


# {"責務":{"split_token_windows":"トークン ID の列を、窓の長さと刻み幅で重なりを持つ窓の列に分ける"},
#  "処理":["token_ids が list か、要素が全て bool でない int か確かめる","window と stride を整数で確かめる","stride が 1 以上 window 以下か確かめる","先頭から stride ずつずらして窓を切り出す","窓の終わりが末尾に届いたら、残り全部を最後の窓として止める"],
#  "引数":{"token_ids":"トークン ID の list（int のみ）","window":"窓の長さ（1 以上の整数）","stride":"窓をずらす幅（1 以上、window 以下の整数）"},
#  "戻り値":"窓（list of int）の list。空の入力は空の list",
#  "エラー":"型が違えば TypeError、window・stride の範囲外や stride > window なら ValueError",
#  "補足":"入力の list は変更しない。戻り値の各窓は新しい list である。"}
def split_token_windows(token_ids, window, stride):
    # 入力の型を先に確かめる（値の範囲より前に型の誤りを報告するため）
    if not isinstance(token_ids, list):
        raise TypeError("token_ids は list で指定してください")
    for token in token_ids:
        if isinstance(token, bool) or not isinstance(token, int):
            raise TypeError("token_ids の要素は整数で指定してください")
    _check_int_value(window, 1, "window")
    _check_int_value(stride, 1, "stride")
    if stride > window:
        raise ValueError("stride は window 以下にしてください")

    # 空の入力は窓を作らない
    total = len(token_ids)
    windows = []
    if total == 0:
        return windows

    # 窓の終わりが末尾に届くまで、先頭を stride ずつ進めて切り出す
    start = 0
    while True:
        end = start + window
        if end >= total:
            # 残りの全部を最後の窓にして終える
            windows.append(list(token_ids[start:]))
            break
        windows.append(list(token_ids[start:end]))
        start += stride
    return windows
