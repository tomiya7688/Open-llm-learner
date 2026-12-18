# 判断: 語は引数なしの str.split で区切る（連続する空白は 1 つの区切りとみなし、全角空白も含む）。空文字や空白だけは 0 語とし、型違いは TypeError とする。


# {"責務": "文字列の語数を日本語の表示文字列にする", "処理": "text を引数なしの split で空白区切りにし、語の数を「N 語」の形の文字列にする", "引数": {"text": "数える文字列。str"}, "戻り値": "「N 語」の形式の文字列", "エラー": {"TypeError": "text が str でない"}}
def word_count_text(text: str) -> str:
    # 型を先に確認する
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # 空白で分けた語の数を数える
    return f"{len(text.split())} 語"
