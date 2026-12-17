# 判断: 行数 0 は「空」と書き、それ以外は「N 行」と書く。bool は int として扱わず TypeError にする。負の行数は ValueError にする。


# {"責務": "TSV の行数を日本語の短い表示にする", "処理": "count が bool でない 0 以上の int であることを確かめ、0 なら「空」、1 以上なら「N 行」を返す", "引数": {"count": "行数（int, 0 以上）"}, "戻り値": "表示用の文字列", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が負"}}
def neo_tsv_row_count_text(count: int) -> str:
    # 型を先に確認する（True を 1 行として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 0 行は「空」と書く
    if count == 0:
        return "空"
    return f"{count} 行"
