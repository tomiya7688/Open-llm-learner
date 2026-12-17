# 判断: 前後の空白（改行・タブ・全角空白を含む）だけの入力は空とみなす。空の入力は例外にせず ok False で返し、text は空文字にする。

EMPTY_MESSAGE = "入力が空です"


# {"責務": "プロンプト入力が空でないかを検査し、前後の空白を除いた本文を返す", "処理": "text が str かを確認し、前後の空白を除いた結果が空なら ok False と問題文を返す。空でなければ除いた結果を text に入れる", "引数": {"text": "入力文字列。str であること"}, "戻り値": "ok（bool）、problems（list）、text（str）を持つ dict", "エラー": {"TypeError": "text が str でない（None を含む）"}}
def check_prompt_text(text: str) -> dict:
    # 型を先に確認する。None や bytes を空として扱うと、入力漏れを見逃すため TypeError にする
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # str.strip() は改行・タブ・全角空白も除くので、見た目が空の入力を一括で判定できる
    # 文の途中の空白は意味を持つことがあるため、除くのは前後だけにする
    stripped = text.strip()
    # 空の入力は誤送信の典型なので、例外ではなく問題として返して呼び出し側に判断させる
    if stripped == "":
        return {"ok": False, "problems": [EMPTY_MESSAGE], "text": ""}
    # 問題がなければ前後を除いた本文を返し、呼び出し側が同じ整形を繰り返さなくてよいようにする
    return {"ok": True, "problems": [], "text": stripped}
