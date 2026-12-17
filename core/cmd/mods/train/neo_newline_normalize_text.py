# 判断: CRLF と CR をどちらも LF に統一する。空文字は空文字のまま返す。str 以外は TypeError とする。
# {"責務": "改行コードを LF に統一する", "処理": "型を検査し、CRLF を先に LF にしてから、残った CR を LF にする", "引数": {"text": "改行を統一する文字列"}, "戻り値": "改行を LF に統一した str", "エラー": {"TypeError": "text が str でない"}}
def newline_normalize_text(text: str) -> str:
    # 型が違う時は改行の扱いを決められないので、そのまま例外にする
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # CRLF を先に置き換える。CR を先に置き換えると、CRLF が二つの改行になってしまう
    text = text.replace("\r\n", "\n")
    # 残った単独の CR（古い Mac 形式など）を LF にする
    # 改行以外の文字には触れないので、内容は改行コードの違いだけ変わる
    return text.replace("\r", "\n")
