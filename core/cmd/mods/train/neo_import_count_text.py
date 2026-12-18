# 判断: 件数は 0 以上の int とし、負の値は ValueError、bool を含む型違いは TypeError とする。


# {"責務": "取り込み件数を表示用の一行にする", "処理": "count が 0 以上の int であることを確認し、「取り込み N 件」の形で返す", "引数": {"count": "取り込み件数。0 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が負の場合"}}
def neo_import_count_text(count: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 値の範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    return f"取り込み {count} 件"
