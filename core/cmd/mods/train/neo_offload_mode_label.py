# 判断: 純粋関数。副作用なし。


# {"責務": "オフロードの方式を日本語の表示名にする", "処理": "none・cpu・disk を「なし」「CPU へ退避」「ディスクへ退避」に対応させる", "引数": {"mode": "オフロードの方式。文字列 none・cpu・disk のいずれか"}, "戻り値": "表示名の文字列", "エラー": {"TypeError": "mode が文字列でない", "ValueError": "mode が none・cpu・disk のいずれでもない"}}
def neo_offload_mode_label(mode: str) -> str:
    # 型を先に確認する
    if not isinstance(mode, str):
        raise TypeError("mode は文字列で指定してください")
    # 方式と表示名の対応表（大文字小文字は区別する）
    labels = {
        "none": "なし",
        "cpu": "CPU へ退避",
        "disk": "ディスクへ退避",
    }
    # 対応表に無い値は拒否する
    if mode not in labels:
        raise ValueError("mode は none・cpu・disk のいずれかである必要があります")
    return labels[mode]
