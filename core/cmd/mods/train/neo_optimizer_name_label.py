# 判断: 純粋関数。副作用なし。
# {"責務": "最適化の種類の内部名を表示名にする", "処理": "adam・adamw・sgd を「Adam」「AdamW」「SGD」に対応づけ、それ以外は ValueError にする", "引数": {"name": "最適化の種類の内部名（str）。adam・adamw・sgd のいずれか"}, "戻り値": "表示名（str）", "エラー": {"TypeError": "name が str でない", "ValueError": "adam・adamw・sgd 以外の文字列"}}
def optimizer_name_label(name: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 内部名と表示名の対応表（完全一致のみ受け付ける）
    labels = {
        "adam": "Adam",
        "adamw": "AdamW",
        "sgd": "SGD",
    }
    if name not in labels:
        raise ValueError("最適化の種類は adam・adamw・sgd のいずれかです")
    return labels[name]
