# 判断: 純粋関数。副作用なし。


# {"責務": "利用の許諾が許可の集まりに入っているかを判定する", "処理": "license_name が allowed に含まれれば ok を True、problems を空にして返す。含まれなければ ok を False、problems に「許諾が未確認」を入れて返す", "引数": {"license_name": "利用の許諾の名前（空でない str）", "allowed": "許可された許諾の名前の list[str]"}, "戻り値": "ok と problems を持つ辞書（ok は bool、problems は list[str]）", "エラー": {"TypeError": "license_name が str でない、または allowed が list でない、または allowed の要素が str でない", "ValueError": "license_name が空文字"}}
def neo_license_check_u9016(license_name: str, allowed: list[str]) -> dict:
    # 型を先に確認する
    if not isinstance(license_name, str):
        raise TypeError("license_name は str で指定してください")
    if not isinstance(allowed, list):
        raise TypeError("allowed は list で指定してください")
    for item in allowed:
        if not isinstance(item, str):
            raise TypeError("allowed の要素は str で指定してください")
    # 値の範囲を確認する
    if license_name == "":
        raise ValueError("license_name は空でない必要があります")
    # 許可の集まりに入っていれば ok、入っていなければ問題として返す
    if license_name in allowed:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["許諾が未確認"]}
