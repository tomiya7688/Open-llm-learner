# 判断: 割合は四捨五入（.5 は切り上げ）の整数パーセントにする。浮動小数を使わず整数演算で求める。使用量が上限を超えたら表示せず ValueError にする。


# {"責務": "文脈の使用量と上限を割合付きの日本語の一行にする", "処理": "両引数の型と範囲を検査し、整数演算で四捨五入した割合を付けて「使用 3,000 / 4,096 トークン（73%）」の形で返す", "引数": {"used": "使用量（トークン数）。0 以上の int", "limit": "上限（トークン数）。1 以上の int で used 以上"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "used または limit が int でない（bool を含む）", "ValueError": "used が負、limit が 1 未満、または used が limit を超える"}}
def ctx_fill_text(used: int, limit: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(used, bool) or not isinstance(used, int):
        raise TypeError("used は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if used < 0:
        raise ValueError("used は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    if used > limit:
        raise ValueError("used は limit 以下である必要があります")
    # 2 倍して足してから割ることで、.5 を切り上げる整数の割合を求める
    percent = (used * 200 + limit) // (2 * limit)
    return f"使用 {used:,} / {limit:,} トークン（{percent}%）"
