# 判断: 秒数は文字数を 6 で割って切り上げる。整数演算（-(-n // 6)）で浮動小数の誤差を避ける。0 は「0 秒」とし、負は ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "読み上げ文の文字数から目安の秒数を日本語の一行にする", "処理": "文字数を 6 で割って切り上げ、0 なら「0 秒」、1 以上なら「約 N 秒」の形で返す", "引数": {"char_count": "読み上げ文の文字数（int、0 以上）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "char_count が int でない（bool を含む）", "ValueError": "char_count が負"}}
def neo_tts_length_text(char_count: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(char_count, bool) or not isinstance(char_count, int):
        raise TypeError("char_count は int で指定してください")
    # 負の文字数は拒否する
    if char_count < 0:
        raise ValueError("char_count は 0 以上である必要があります")
    # 整数のまま 6 文字あたり 1 秒として切り上げる
    seconds = -(-char_count // 6)
    if seconds == 0:
        return "0 秒"
    return f"約 {seconds} 秒"
