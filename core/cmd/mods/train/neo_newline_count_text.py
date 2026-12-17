# 判断: 改行数は 0 以上の int のみ受け付ける。0 は「改行なし」、1 以上は「N行の改行」の形にする。
# {"責務": "改行（LF）の数を表示用の一行文字列にする", "処理": "0 なら「改行なし」、1 以上なら「N行の改行」の形で返す", "引数": {"count": "改行（LF）の数。0 以上の int（bool は不可）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が負"}}
def newline_count_text(count: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 負の件数は数えられないので拒否する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 0 は改行がないことを示す表示にする
    if count == 0:
        return "改行なし"
    return f"{count}行の改行"
