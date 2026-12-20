"""配布するモデルのライセンス名が、許可された名前の一覧に入るかを確かめる純粋関数。"""

# 既定の許可一覧。呼び出し側が allowed を省略したときに使う。
_DEFAULT_ALLOWED = ("MIT", "Apache-2.0", "CC-BY-4.0", "CC0-1.0")


# {"責務": "ライセンス名が許可一覧に入るかを判定する", "処理": "前後の空白を除き大文字小文字を無視して一覧と照合し、合否と日本語の理由を返す", "引数": "license_name は str、allowed は str のリストまたは None（None なら既定の一覧）", "戻り値": "(ok, message) の tuple。ok は bool、message は日本語の一文", "エラー": "license_name が str でない、allowed がリストでない、または要素が str でない場合は TypeError", "補足": "入力は変更しない。空文字や空白だけの名前は不合格。一覧に無い名前は不合格"}
def check_model_license(license_name, allowed=None):
    # 型の検査: ライセンス名は文字列でなければならない。
    if not isinstance(license_name, str):
        raise TypeError("license_name は str である必要があります")

    # 一覧の決定: 省略時は既定の一覧を使い、与えられた場合は型を検査する。
    if allowed is None:
        allowed_list = list(_DEFAULT_ALLOWED)
    else:
        if not isinstance(allowed, (list, tuple)):
            raise TypeError("allowed は list である必要があります")
        for item in allowed:
            if not isinstance(item, str):
                raise TypeError("allowed の要素は str である必要があります")
        allowed_list = list(allowed)

    # 正規化: 前後の空白を除き、大文字小文字の違いを無視できる形にする。
    name = license_name.strip()
    if name == "":
        return (False, "ライセンス名が空のため、配布できません。")

    # 照合: 一覧の各名前も同じ形に揃えて比べる。
    folded = name.casefold()
    for candidate in allowed_list:
        if candidate.strip().casefold() == folded:
            return (True, f"ライセンス「{name}」は配布で許可されています。")

    return (False, f"ライセンス「{name}」は許可された一覧に無いため、配布できません。")
