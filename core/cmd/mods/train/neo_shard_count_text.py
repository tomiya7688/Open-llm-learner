# 判断: 純粋関数。副作用なし。
# {"責務": "分割数を日本語の一行にする", "処理": "1 は「分割しない」、2 以上は「N 個に分割」の形にする", "引数": {"count": "分割数。1 以上の int（bool は不可）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "count が int でない、または bool", "ValueError": "count が 1 未満"}}
def shard_count_text(count: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 値の範囲を確認する
    if count < 1:
        raise ValueError("count は 1 以上である必要があります")
    # 1 のときは分割しない表示にする
    if count == 1:
        return "分割しない"
    return f"{count} 個に分割"
