# 判断: 実行先は cpu と gpu の二種類だけを扱い、表示は大文字の略称に揃える。未知の値は ValueError にする。
# {"責務": "実行先名を利用者向けの表示名にする", "処理": "cpu・gpu を対応表で「CPU」「GPU」に変換する", "引数": {"name": "実行先名。\"cpu\" \"gpu\" のいずれか"}, "戻り値": "表示名の文字列", "エラー": {"TypeError": "name が str でない（bool を含む）", "ValueError": "name が既知の実行先でない"}}
_DEVICE_LABELS = {
    "cpu": "CPU",
    "gpu": "GPU",
}


def neo_device_label(name: str) -> str:
    # 型を先に確認する（bool は文字列として扱わない）
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 対応表にない実行先は例外にする
    if name not in _DEVICE_LABELS:
        raise ValueError("未知の実行先です")
    return _DEVICE_LABELS[name]
