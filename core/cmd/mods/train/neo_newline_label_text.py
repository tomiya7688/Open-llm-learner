# 判断: 改行方式は lf と crlf の 2 種だけとし、大文字小文字は区別しない。対応外の文字列は ValueError、str 以外は TypeError とする。


# {"責務": "改行方式の内部名を表示用のラベルにする", "処理": "newline を小文字にして対応表で「LF」「CRLF」へ変換する", "引数": {"newline": "改行方式名。lf または crlf（大文字小文字は問わない）"}, "戻り値": "表示用のラベル文字列", "エラー": {"TypeError": "newline が str でない", "ValueError": "対応しない改行方式の場合"}}
def neo_newline_label_text(newline: str) -> str:
    # 型を先に確認する
    if not isinstance(newline, str):
        raise TypeError("newline は str で指定してください")
    # 対応表で表示用のラベルに変換する
    labels = {
        "lf": "LF",
        "crlf": "CRLF",
    }
    key = newline.lower()
    if key not in labels:
        raise ValueError("対応しない改行方式です")
    return labels[key]
