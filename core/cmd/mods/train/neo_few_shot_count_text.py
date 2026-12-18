# 判断: 件数は int のみ受け付け、bool は数値として扱わない。負の件数は ValueError とする。


# {"責務": "例示の件数を日本語の表示文字列にする", "処理": "件数の型と範囲を確認し、「例示 N 件」の形で返す", "引数": {"count": "例示の件数。0 以上の int"}, "戻り値": "「例示 N 件」形式の文字列", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が負"}}
def neo_few_shot_count_text(count: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    return f"例示 {count} 件"
