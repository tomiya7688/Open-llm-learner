# 判断: 純粋関数。副作用なし。


# 文字コード名と表示名の対応表
_ENCODING_LABELS = {
    "utf-8": "UTF-8",
    "utf-16": "UTF-16",
    "shift_jis": "Shift_JIS",
    "euc_jp": "EUC-JP",
}


# {"責務": "文字コード名を表示名にする", "処理": "対応表で utf-8・utf-16・shift_jis・euc_jp を UTF-8・UTF-16・Shift_JIS・EUC-JP に変換して返す", "引数": {"encoding": "文字コード名（str）。utf-8・utf-16・shift_jis・euc_jp のいずれか"}, "戻り値": "表示名の文字列", "エラー": {"TypeError": "encoding が str でない", "ValueError": "対応表にない文字コードの場合"}}
def neo_data_encoding_label(encoding: str) -> str:
    # 型を先に確認する
    if not isinstance(encoding, str):
        raise TypeError("encoding は str で指定してください")
    # 対応表に無ければ範囲外として拒否する
    if encoding not in _ENCODING_LABELS:
        raise ValueError("対応しない文字コードです")
    return _ENCODING_LABELS[encoding]
