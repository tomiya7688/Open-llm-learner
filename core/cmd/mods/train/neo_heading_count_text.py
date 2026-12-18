# 判断: 見出しは行頭が「#」で始まる行とみなし、行の数え方は splitlines に従う。空の文字列は 0 個とする。
# 型を確認したうえで、行頭判定は startswith だけで行う（「#」の直後の空白は要求しない）。


# {"責務": "文字列中の見出し行の数を日本語の一行にする", "処理": "改行で区切った各行のうち、行頭が「#」で始まる行を数え、「見出し N 個」の形にする", "引数": {"text": "調べる文字列（str）"}, "戻り値": "「見出し N 個」の形の文字列", "エラー": {"TypeError": "text が str でない"}}
def heading_count_text(text: str) -> str:
    # 型を先に確認する
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # 行ごとに行頭が「#」かを調べて数える
    count = sum(1 for line in text.splitlines() if line.startswith("#"))
    return f"見出し {count} 個"
