# 判断: 純粋関数。副作用なし。
# 否定の指示（str）を表示用の文字列にする。

# 表示する先頭の文字数
_PREVIEW_LENGTH = 40


# {"責務":"引数が str であることを確かめる","処理":"str 以外を TypeError にする","引数":{"value":"検査する値","name":"エラー文に使う引数名"},"戻り値":"なし（問題があれば例外）","エラー":{"TypeError":"str 以外"}}
def _require_str(value, name: str) -> None:
    # 文字列以外は型違いとして例外にする
    if not isinstance(value, str):
        raise TypeError(f"{name} は str で指定してください")


# {"責務":"否定の指示を表示用の文字列にする","処理":"型を検査し、空なら「否定なし」、空でなければ先頭 40 文字を「否定: 文字」にして返す","引数":{"negative":"否定の指示（str）"},"戻り値":"「否定なし」または「否定: 文字」の形の文字列","エラー":{"TypeError":"negative が str 以外"}}
def neo_chat_image_negative_text(negative: str) -> str:
    # 型を先に確かめる
    _require_str(negative, "negative")
    # 空なら否定の指示がないことを示す
    if negative == "":
        return "否定なし"
    # 先頭の一部だけを表示する
    return f"否定: {negative[:_PREVIEW_LENGTH]}"
