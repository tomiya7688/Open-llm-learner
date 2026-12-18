# 判断: 純粋関数。副作用なし。
"""データの版（整数）を「v N」形式の表示文字列にする。"""


# {"責務":"データの版を表示文字列にする","処理":"版の型と範囲を検証し「v N」の文字列を作る","引数":"version: int 版番号（1 以上）","戻り値":"str 「v N」形式の文字列","エラー":"int 以外（bool を含む）は TypeError、0 以下は ValueError"}
def neo_data_version_text(version):
    # bool は int の下位型なので、先に拒否する
    if isinstance(version, bool) or not isinstance(version, int):
        raise TypeError("版は int で指定してください")
    if version <= 0:
        raise ValueError("版は 1 以上で指定してください")
    return f"v {version}"
