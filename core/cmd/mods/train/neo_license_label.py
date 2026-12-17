# 判断: 未知のライセンス ID は表示名を作れないため ValueError にする。str 以外は TypeError とする。
_LICENSE_NAMES = {
    "mit": "MIT",
    "apache-2.0": "Apache-2.0",
    "cc-by-4.0": "CC BY 4.0",
    "proprietary": "独自ライセンス",
}


# {"責務": "ライセンス ID を表示名にする", "処理": "対応表から表示名を引く。対応表にない ID は ValueError にする", "引数": {"license_id": "ライセンス ID（str）。「mit」「apache-2.0」「cc-by-4.0」「proprietary」のいずれか"}, "戻り値": "表示名（str）", "エラー": {"TypeError": "license_id が str でない", "ValueError": "未知のライセンス ID"}}
def neo_license_label(license_id: str) -> str:
    # 型を先に確認する
    if not isinstance(license_id, str):
        raise TypeError("license_id は str で指定してください")
    # 対応表にない ID は拒否する
    if license_id not in _LICENSE_NAMES:
        raise ValueError("未知のライセンス ID です")
    return _LICENSE_NAMES[license_id]
