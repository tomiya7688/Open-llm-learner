# 判断: 純粋関数。副作用なし。
# {"責務": "損失の種類の内部名を日本語の表示名にする", "処理": "ce・mse・kl を「交差エントロピー」「平均二乗誤差」「KL 情報量」に対応づけ、それ以外は ValueError にする", "引数": {"name": "損失の種類の内部名（str）。ce・mse・kl のいずれか"}, "戻り値": "日本語の表示名（str）", "エラー": {"TypeError": "name が str でない", "ValueError": "ce・mse・kl 以外の文字列"}}
def loss_name_label(name: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 内部名と表示名の対応表（完全一致のみ受け付ける）
    labels = {
        "ce": "交差エントロピー",
        "mse": "平均二乗誤差",
        "kl": "KL 情報量",
    }
    if name not in labels:
        raise ValueError("損失の種類は ce・mse・kl のいずれかです")
    return labels[name]
