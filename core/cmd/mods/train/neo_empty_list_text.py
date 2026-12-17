# 判断: 件数 0 は空の表示、1 以上は件数の表示とする。負の値と型違い（bool を含む）はそれぞれ ValueError、TypeError とする。


# {"責務": "一覧の件数を空表示または件数表示の日本語にする", "処理": "count が 0 なら「表示するものがありません」、1 以上なら「N 件」を返す", "引数": {"count": "件数。0 以上の int"}, "戻り値": "表示用の文字列", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が負"}}
def neo_empty_list_text(count: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 負の件数は受け付けない
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    if count == 0:
        return "表示するものがありません"
    return f"{count} 件"
