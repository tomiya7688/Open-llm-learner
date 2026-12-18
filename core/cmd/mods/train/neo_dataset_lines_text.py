# 判断: 行数は 3 桁区切りの整数で表示する。負の行数は ValueError、bool は整数として扱わず TypeError にする。


# {"責務": "データセットの行数を日本語の表示一行にする", "処理": "lines の型と範囲を確認し、3 桁区切りの数字に「行」を付けた「N 行」を返す", "引数": {"lines": "行数。0 以上の int（bool は不可）"}, "戻り値": "「N 行」の形式の文字列（例: 1,234 行）", "エラー": {"TypeError": "lines が int でない、または bool である", "ValueError": "lines が負"}, "補足": "桁区切りはカンマを使う"}
def neo_dataset_lines_text(lines: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(lines, bool) or not isinstance(lines, int):
        raise TypeError("lines は int で指定してください")
    # 範囲を確認する
    if lines < 0:
        raise ValueError("lines は 0 以上である必要があります")
    # 3 桁区切りにして単位を付ける
    return f"{lines:,} 行"
