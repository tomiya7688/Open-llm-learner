# 判断: 削除件数は超過分だけにする。件数が上限以下なら 0 を返し、負の削除件数は作らない。
# {"責務": "チャット履歴の削除すべき件数を求める", "処理": "件数から保持上限を引き、結果が負なら 0 にする", "引数": {"count": "履歴の件数。0 以上の int", "limit": "保持上限。1 以上の int"}, "戻り値": "削除すべき件数（0 以上の int）", "エラー": {"TypeError": "count または limit が int でない（bool を含む）", "ValueError": "count が負、または limit が 1 未満"}}
def chat_trim_count(count: int, limit: int) -> int:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 上限を超えた分だけを削除件数にする
    return max(0, count - limit)
