# 判断: 応答の文字数は 3 桁区切りの整数で表示する。小数や単位への換算はしない。


# {"責務": "応答の文字数を日本語の一行にする", "処理": "int を検査し、3 桁区切りの数字にして「応答 1,234 字」の形で返す", "引数": {"n": "応答の文字数。0 以上の int"}, "戻り値": "例 応答 1,234 字 の形の文字列", "エラー": {"TypeError": "n が int でない（bool を含む）", "ValueError": "n が負"}}
def reply_len_text(n: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n は int で指定してください")
    # 負の文字数は意味がないので拒否する
    if n < 0:
        raise ValueError("n は 0 以上である必要があります")
    return f"応答 {n:,} 字"
