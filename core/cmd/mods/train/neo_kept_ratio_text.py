# 判断: 残存率は整数切捨てにする。残した件数が総数を超える場合は ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "残した件数と総数から残存率の表示文字列を作る", "処理": "kept * 100 // total で整数切捨ての百分率を求め、「残存 NN%」の形で返す", "引数": {"kept": "残した件数。0 以上の int", "total": "総数。1 以上の int"}, "戻り値": "表示用の文字列（例: 残存 66%）", "エラー": {"TypeError": "kept または total が int でない（bool を含む）", "ValueError": "kept が負、total が 1 未満、または kept が total を超える"}}
def neo_kept_ratio_text(kept: int, total: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(kept, bool) or not isinstance(kept, int):
        raise TypeError("kept は int で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    # 値の範囲を確認する
    if kept < 0:
        raise ValueError("kept は 0 以上である必要があります")
    if total < 1:
        raise ValueError("total は 1 以上である必要があります")
    if kept > total:
        raise ValueError("kept は total 以下である必要があります")
    # 整数切捨てで百分率を求める
    pct = kept * 100 // total
    return f"残存 {pct}%"
