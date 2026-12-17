# 判断: 改行（\n）と復帰（\r）だけを除外し、空白や記号は1文字として数える。非 str は TypeError とする。
"""文字列の文字数を、改行と復帰を除いて数えるモジュール。外部接続・ファイル書き込み・GUI は行わない。"""


# {"責務": "文字列の文字数を改行と復帰を除いて数える", "処理": "型を検査し、text の文字数から \\n と \\r の個数を引く", "引数": "text: 数える対象の文字列", "戻り値": "数えた文字数の int", "エラー": "text が str でない場合は TypeError", "補足": "空文字は 0 を返す。空白や記号は数える"}
def count_chars(text: str) -> int:
    # bool や数値などの非 str は文字列として扱えないので拒否する
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")

    # 改行と復帰は数えない
    excluded = text.count("\n") + text.count("\r")
    return len(text) - excluded
