# 判断: 純粋関数。副作用なし。
# チェックポイントの合計を「N.N GB」の文言にする（U9109）。外部への通信・保存は行わない。


# 整数（int）を検める。bool は int として扱わず、型違いは TypeError、範囲外は ValueError にする
def _check_int(value, name, minimum):
    # bool は int の仲間だが数値として扱わない
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + "は整数で指定してください")
    if value < minimum:
        raise ValueError(name + "は " + str(minimum) + " 以上にしてください")
    return value


# {"責務":"チェックポイントの合計を GB の文言にする","処理":"バイト数を 1024 の 3 乗で割り、小数 1 桁の GB にして単位を付ける","引数":"total_bytes: 合計（int、0 以上、バイト）","戻り値":"「N.N GB」の文字列（str）","エラー":"整数でない、または bool の時は TypeError、負の時は ValueError"}
def checkpoint_total_text(total_bytes):
    # 合計を整数として確かめる
    total = _check_int(total_bytes, "合計", 0)
    # 1024 倍を基準に GB へ換算し、小数 1 桁で表す
    return f"{total / 1024 ** 3:.1f} GB"
