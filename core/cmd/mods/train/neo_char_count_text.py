# 判断: 文字数は組み込みの len で数える（コードポイント数）。空文字は 0 文字とし、型違いは TypeError とする。


# {"責務": "文字列の文字数を日本語の表示文字列にする", "処理": "text の len を取り、「N 文字」の形の文字列にする", "引数": {"text": "数える文字列。str"}, "戻り値": "「N 文字」の形式の文字列", "エラー": {"TypeError": "text が str でない"}}
def char_count_text(text: str) -> str:
    # 型を先に確認する
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # 文字数（コードポイント数）を数える
    return f"{len(text)} 文字"
