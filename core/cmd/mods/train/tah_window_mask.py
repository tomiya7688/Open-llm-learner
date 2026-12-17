# TAH の窓付き因果マスクを作る純粋な関数。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 窓の下限は max(0, t − window + 1) とし、窓の外（より前の位置）は False にする（W 層の見る範囲と同じ定義）
# 判断: 未来の位置（j > t）は常に False にする（因果マスクのため）

# {"責務":{"_is_int":"値が整数か調べる（bool は整数として扱わない）"},
#  "引数":{"value":"調べる値"},
#  "戻り値":"整数なら True、そうでなければ False"}
def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":{"causal_window_mask":"長さと窓の大きさから、窓付き因果マスクの真偽値の行列を作る"},
#  "処理":["length と window が整数か確かめる","length と window が 1 以上か確かめる","行 t は max(0, t − window + 1) から t までを True にする","それ以外は False のままにする"],
#  "引数":{"length":"系列の長さ（1 以上の整数）","window":"窓の大きさ（1 以上の整数）"},
#  "戻り値":"length 行 length 列の真偽値のリストのリスト。mask[t][j] は位置 t が位置 j を見るか",
#  "副作用":"なし",
#  "エラー":{"TypeError":"length か window が整数でない時（bool を含む）","ValueError":"length か window が 1 未満の時"},
#  "補足":["window が length 以上なら、全ての過去と現在を見る通常の因果マスクになる"]}
def causal_window_mask(length, window):
    if not _is_int(length):
        raise TypeError("length は整数で指定してください")
    if not _is_int(window):
        raise TypeError("window は整数で指定してください")
    if length < 1:
        raise ValueError("length は 1 以上で指定してください")
    if window < 1:
        raise ValueError("window は 1 以上で指定してください")

    mask = []
    for t in range(length):
        # 見てよい最初の位置。窓より前は見ない
        start = max(0, t - window + 1)
        row = [start <= j <= t for j in range(length)]
        mask.append(row)
    return mask
