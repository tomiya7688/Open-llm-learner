# 判断: 除去割合は整数演算で求め、小数点以下は切り捨てる。総数は 1 以上、一意数は 0 以上で総数以下に限り、それ以外は ValueError にする。


# {"責務": "重複除去の割合を日本語の表示一行にする", "処理": "total と unique の型と範囲を確認し、(total - unique) * 100 を total で整数切捨てした割合を「重複除去 NN%」の形で返す", "引数": {"total": "総数。1 以上の int（bool は不可）", "unique": "一意数。0 以上で total 以下の int（bool は不可）"}, "戻り値": "「重複除去 NN%」の形式の文字列", "エラー": {"TypeError": "total または unique が int でない、または bool である", "ValueError": "total が 1 未満、または unique が負または total を超える"}, "補足": "割合は浮動小数点を使わず整数演算で求める"}
def neo_dedupe_percent_text(total: int, unique: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    if isinstance(unique, bool) or not isinstance(unique, int):
        raise TypeError("unique は int で指定してください")
    # 範囲を確認する
    if total < 1:
        raise ValueError("total は 1 以上である必要があります")
    if unique < 0 or unique > total:
        raise ValueError("unique は 0 以上 total 以下である必要があります")
    # 除去数の割合を整数で切り捨てる（浮動小数点の誤差を避けるため整数演算にする）
    removed = total - unique
    percent = removed * 100 // total
    return f"重複除去 {percent}%"
