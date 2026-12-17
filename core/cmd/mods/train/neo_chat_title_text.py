# 判断: 空（空白だけを含む）の入力は「新しいチャット」を返す。改行・タブ・全角空白は区切りとして同じ 1 つの空白にする。20 文字ちょうどは省略しない。

TITLE_MAX_CHARS = 20
EMPTY_TITLE = "新しいチャット"
ELLIPSIS = "…"


# {"責務": "チャットの見出しを一行の短い文字列にする", "処理": "text が str かを確認し、空白の連続を 1 つの空白にして前後を除く。空なら既定の見出しを返し、20 文字を超える時は 20 文字目までに「…」を付ける", "引数": {"text": "元の文字列。str であること"}, "戻り値": "一行に整えた見出し文字列", "エラー": {"TypeError": "text が str でない（None を含む）"}}
def chat_title_text(text: str) -> str:
    # 型を先に確認する。None を空として扱うと入力の不具合が「新しいチャット」に隠れてしまう
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # split() は引数なしだと改行・タブ・全角空白を含む全ての空白で区切り、空要素を捨てる
    # join で 1 つの半角空白に戻すので、改行と連続する空白の整理と前後の除去が同時に済む
    one_line = " ".join(text.split())
    # 整形の結果が空なら、見出しが無い一覧で何も表示されないのを防ぐため既定の名前を使う
    if one_line == "":
        return EMPTY_TITLE
    # 20 文字ちょうどは全部見せられるので省略しない。超えた時だけ 20 文字目までに「…」を足す
    if len(one_line) > TITLE_MAX_CHARS:
        return one_line[:TITLE_MAX_CHARS] + ELLIPSIS
    return one_line
