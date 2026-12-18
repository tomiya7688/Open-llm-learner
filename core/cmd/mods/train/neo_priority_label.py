# 判断: 純粋関数。副作用なし。
# {"責務": "処理の優先度を日本語の表示名にする", "処理": "low・normal・high を「低い」「普通」「高い」に変換する", "引数": {"priority": "優先度の文字列。low・normal・high のいずれか"}, "戻り値": "日本語の表示名の文字列", "エラー": {"TypeError": "priority が str でない", "ValueError": "priority が low・normal・high のいずれでもない"}}
def neo_priority_label(priority: str) -> str:
    # 型を先に確認する（bool は str ではないため TypeError になる）
    if not isinstance(priority, str):
        raise TypeError("priority は str で指定してください")
    # 表示名の対応表（仕様の 3 種類のみ）
    labels = {"low": "低い", "normal": "普通", "high": "高い"}
    if priority not in labels:
        raise ValueError("priority は low・normal・high のいずれかである必要があります")
    return labels[priority]
