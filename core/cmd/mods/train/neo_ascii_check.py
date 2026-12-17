# 判断: 空文字は問題にしない。ASCII の印字可能文字（0x20〜0x7E）以外（タブ・改行・DEL・非 ASCII を含む）が一つでもあれば問題にする。問題文は最初に見つけた一文字の位置だけを報告する。None や bytes は TypeError とする。
# 印字可能文字の最小と最大のコードポイント（両端を含む）
PRINTABLE_MIN = 0x20
PRINTABLE_MAX = 0x7E


# {"責務": "文字列が ASCII の印字可能文字だけかを検査する", "処理": "str 型を確認し、先頭から各文字のコードポイントが 0x20〜0x7E の範囲かを調べ、最初の範囲外の文字を問題として報告する", "引数": {"text": "検査する文字列（str）"}, "戻り値": "ok と problems を持つ辞書。問題があれば problems に一件入る", "エラー": {"TypeError": "text が str でない"}}
def ascii_printable_check(text: str) -> dict:
    # 型を先に確認する（bytes は文字列として扱わない）
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # 空文字は中身がなく、印字できない文字も含まないため、ループに入らず ok になる
    for index, char in enumerate(text):
        code = ord(char)
        # 範囲外の文字を見つけたら止める。全件を並べると長い入力で出力が膨らむため、最初の一件だけ示す
        if not (PRINTABLE_MIN <= code <= PRINTABLE_MAX):
            problem = f"位置 {index} の文字（U+{code:04X}）は ASCII の印字可能文字ではありません"
            return {"ok": False, "problems": [problem]}
    return {"ok": True, "problems": []}
