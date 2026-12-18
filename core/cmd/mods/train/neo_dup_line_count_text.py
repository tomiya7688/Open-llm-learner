# 判断: 一意行数が総行数を超える場合は矛盾として ValueError とする。重複数は総行数と一意行数の差で求める。bool は整数として扱わず TypeError とする。


# {"責務": "総行数と一意行数から重複行数を日本語の一行にする", "処理": "総行数から一意行数を引いた差を求め、「重複 N 行」の形で返す", "引数": {"total": "総行数（int）。0 以上", "unique": "一意行数（int）。0 以上で total 以下"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "total または unique が int でない（bool を含む）", "ValueError": "total または unique が負、または unique が total を超える"}}
def neo_dup_line_count_text(total: int, unique: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    if isinstance(unique, bool) or not isinstance(unique, int):
        raise TypeError("unique は int で指定してください")
    # 値の範囲を確認する
    if total < 0:
        raise ValueError("total は 0 以上である必要があります")
    if unique < 0:
        raise ValueError("unique は 0 以上である必要があります")
    if unique > total:
        raise ValueError("unique は total 以下である必要があります")
    return f"重複 {total - unique} 行"
