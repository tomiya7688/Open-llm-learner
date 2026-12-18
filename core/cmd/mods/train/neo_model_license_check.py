# 判断: 純粋関数。副作用なし。

# 受け付けるライセンスの一覧
_ALLOWED_LICENSES = ("apache-2.0", "mit", "cc-by-4.0", "other")


# {"責務":"モデルのライセンスが空でなく、受け付ける一覧のどれかかを検査する","処理":"license_name が str か確かめ、空（空白のみを含む）または一覧にない時は problems に「ライセンスが不明」を入れ、それ以外は ok にする","引数":"license_name: ライセンス名（str）。apache-2.0・mit・cc-by-4.0・other のどれか","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"license_name が str でない時 TypeError"}
def neo_model_license_check(license_name: str) -> dict:
    # 型を先に確認する
    if not isinstance(license_name, str):
        raise TypeError("license_name は str で指定してください")
    # 空または一覧にないライセンスは不明として扱う（大文字小文字は区別する）
    if license_name.strip() == "" or license_name not in _ALLOWED_LICENSES:
        return {"ok": False, "problems": ["ライセンスが不明"]}
    return {"ok": True, "problems": []}
