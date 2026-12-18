# 判断: 既知のライセンス名だけを表示名にする。未知の名前は推測せず ValueError にする。
_LABELS = {"MIT": "MIT ライセンス", "Apache-2.0": "Apache 2.0 ライセンス", "CC-BY-4.0": "CC BY 4.0", "独自": "独自ライセンス"}


# {"責務": "ライセンス名を表示用の日本語の名称にする", "処理": "既知の4種類の名前を対応表で置き換える。前後の空白は除かず、そのまま照合する", "引数": {"name": "ライセンス名。MIT・Apache-2.0・CC-BY-4.0・独自 のいずれか"}, "戻り値": "表示名の文字列", "エラー": {"TypeError": "name が str でない", "ValueError": "対応表にない名前"}}
def license_label_text(name: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 対応表にない名前は変換せず拒否する
    if name not in _LABELS:
        raise ValueError("未対応のライセンス名です")
    return _LABELS[name]
