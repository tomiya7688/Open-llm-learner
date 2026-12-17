# 判断: 段階数は 1 以上の int のみ受け付け、0 や負の値は ValueError、bool を含む型違いは TypeError とする。
# {"責務": "段階数を日本語の一行にする", "処理": "段階数を「段階 3 件」の形の文字列にする", "引数": {"count": "段階数。1 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が 1 未満"}}
def stage_count_line(count: int) -> str:
    # 型を確認する（bool は数値として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 段階は最低 1 件必要
    if count < 1:
        raise ValueError("count は 1 以上である必要があります")
    return f"段階 {count} 件"
