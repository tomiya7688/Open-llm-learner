# 判断: 対応する文字コードは utf-8・shift_jis・euc-jp の 3 種だけとし、大文字小文字は区別しない。対応外の文字列は ValueError、str 以外は TypeError とする。


# {"責務": "文字コードの内部名を表示用のラベルにする", "処理": "encoding を小文字にして対応表で「UTF-8」「Shift_JIS」「EUC-JP」へ変換する", "引数": {"encoding": "文字コード名。utf-8・shift_jis・euc-jp のいずれか（大文字小文字は問わない）"}, "戻り値": "表示用のラベル文字列", "エラー": {"TypeError": "encoding が str でない", "ValueError": "対応しない文字コードの場合"}}
def neo_encoding_label_text(encoding: str) -> str:
    # 型を先に確認する
    if not isinstance(encoding, str):
        raise TypeError("encoding は str で指定してください")
    # 対応表で表示用のラベルに変換する
    labels = {
        "utf-8": "UTF-8",
        "shift_jis": "Shift_JIS",
        "euc-jp": "EUC-JP",
    }
    key = encoding.lower()
    if key not in labels:
        raise ValueError("対応しない文字コードです")
    return labels[key]
