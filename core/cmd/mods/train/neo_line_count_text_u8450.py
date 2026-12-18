# 判断: 空文字は 0 行とし、それ以外は改行数に 1 を足す。改行は「\n」のみを数える。
# {"責務": "文字列の行数を「N 行」の一行文字列にする", "処理": "文字列の型を確認し、空なら 0、それ以外は改行数に 1 を足した行数を「N 行」の形にする", "引数": {"text": "対象の文字列（str）"}, "戻り値": "「N 行」の形の文字列", "エラー": {"TypeError": "text が str でない"}}
def line_count_text(text):
    # 型を先に確認する
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # 空文字は 0 行とする
    if text == "":
        count = 0
    # それ以外は改行数に 1 を足す
    else:
        count = text.count("\n") + 1
    return f"{count} 行"
