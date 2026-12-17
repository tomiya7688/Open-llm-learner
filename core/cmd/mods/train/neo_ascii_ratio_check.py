# 判断: ASCII（0x00〜0x7F）の文字数が全体の半分以上なら ok とする。判定は文字（コードポイント）単位で行い、割合は浮動小数を使わず 2 倍して比べる。


# {"責務": "文字列の ASCII 割合が半分以上かを調べる", "処理": "str を検査し、0x7F 以下の文字数の 2 倍が全体の文字数以上なら ok、未満なら問題を 1 件付けて返す", "引数": {"text": "調べる文字列。空文字は不可"}, "戻り値": "ok と problems を持つ dict", "エラー": {"TypeError": "text が str でない", "ValueError": "text が空文字"}}
def ascii_ratio_check(text: str) -> dict:
    # 型を先に確認する
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    if len(text) == 0:
        raise ValueError("text は空文字にできません")
    # 0x7F 以下の文字を数える
    ascii_count = sum(1 for ch in text if ord(ch) <= 0x7F)
    # 割合 0.5 以上は 2 倍の比較で判定する
    if 2 * ascii_count >= len(text):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["ASCII が少ない"]}
