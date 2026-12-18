# 判断: 純粋関数。副作用なし。
# {"責務":"取り除いた件数を元の件数に対する割合付きの文字列にする","処理":"removed を total で割って百分率を求め、「N 件（N.N%）を除外」を返す","引数":"removed: 取り除いた件数（int 0 以上）、total: 元の件数（int 1 以上）","戻り値":"表示用の文字列","エラー":"型が違えば TypeError（bool を含む）、範囲外や removed が total を超えれば ValueError","補足":"副作用なし"}
def neo_data_cleaned_count_text(removed, total):
    # 両方が int であることを先に確かめる。bool は数値として扱わない。
    for name, value in (("removed", removed), ("total", total)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int である必要があります")
    if removed < 0:
        raise ValueError("removed は 0 以上である必要があります")
    if total < 1:
        raise ValueError("total は 1 以上である必要があります")
    # 取り除きが元の件数を超えることは矛盾なので拒否する。
    if removed > total:
        raise ValueError("removed は total 以下である必要があります")
    percent = removed * 100 / total
    return f"{removed} 件（{percent:.1f}%）を除外"
