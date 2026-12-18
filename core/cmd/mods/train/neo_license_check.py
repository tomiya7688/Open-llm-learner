# 判断: 対応ライセンスは四種類に限り、完全一致でのみ ok とする。大文字小文字や空白の揺れは補正せず未対応として返す。


# {"責務": "ライセンス名が対応済みの四種類かを判定する", "処理": "license_name の型を確認し、MIT・Apache-2.0・CC-BY-4.0・独自のいずれかに完全一致すれば ok、それ以外は「未対応のライセンス」を問題一覧に入れて返す", "引数": {"license_name": "ライセンス名。str"}, "戻り値": {"ok": "対応済みなら True", "problems": "問題の一覧（ok のときは空）"}, "エラー": {"TypeError": "license_name が str でない"}, "補足": "文字列の正規化は行わず、完全一致で判定する"}
ALLOWED_LICENSES = ("MIT", "Apache-2.0", "CC-BY-4.0", "独自")


def neo_license_check(license_name: str) -> dict:
    # 型を先に確認する
    if not isinstance(license_name, str):
        raise TypeError("license_name は str で指定してください")
    # 対応済みの一覧に完全一致するかを確認する
    if license_name in ALLOWED_LICENSES:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["未対応のライセンス"]}
