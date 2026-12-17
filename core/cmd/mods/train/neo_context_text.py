# 判断: 文脈長は 1 以上の int とし、上限は設けない。桁区切りは付けず、数字はそのまま書く。
"""文脈長（トークン数）を表示用の一行にするモジュール。外部接続・ファイル書き込み・GUI は行わない。"""


# {"責務": "文脈長のトークン数を表示用の一行にする", "処理": "型と下限を検査し、「文脈 」に数値と「 トークン」を続けた文字列を作る", "引数": "tokens: トークン数（1 以上の int）", "戻り値": "「文脈 4096 トークン」の形式の str", "エラー": "tokens が bool または int 以外の場合は TypeError。1 未満の場合は ValueError"}
def context_line(tokens: int) -> str:
    # bool は整数として扱わず、int 以外は拒否する
    if isinstance(tokens, bool) or not isinstance(tokens, int):
        raise TypeError("tokens は int で指定してください")

    # 0 以下の文脈長は意味を持たないので拒否する
    if tokens < 1:
        raise ValueError(f"tokens は 1 以上にしてください: {tokens}")

    # 桁区切りは付けず、数値をそのまま書く
    return f"文脈 {tokens} トークン"
