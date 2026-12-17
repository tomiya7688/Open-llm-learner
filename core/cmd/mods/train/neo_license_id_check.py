# 判断: ライセンス ID は大文字・小文字を区別し、前後の空白も含めて完全一致で判定する。空文字や未対応の ID は problems に入れて ok を False にする。
# 対応しているライセンス ID の一覧。表示にもこの順番をそのまま使う
ALLOWED_LICENSE_IDS = ("MIT", "Apache-2.0", "CC-BY-4.0")


# {"責務": "ライセンス ID が対応する ID かを検査する", "処理": "型を確認し、対応一覧と完全一致するかを判定して、外れていれば対応 ID の一覧を添えた問題文を作る", "引数": {"license_id": "検査するライセンス ID の文字列"}, "戻り値": "ok（問題なしなら True）と problems（問題の日本語文のリスト）を持つ dict", "エラー": {"TypeError": "license_id が str でない"}}
def check_license_id(license_id: str) -> dict:
    # 型違いは値の問題ではなく呼び出し側の誤りなので、例外で知らせる
    if not isinstance(license_id, str):
        raise TypeError("license_id は str で指定してください")

    problems = []
    # ライセンス ID は表記の揺れ（mit や Apache2.0 など）を別物として扱い、正規化せず完全一致にする
    if license_id not in ALLOWED_LICENSE_IDS:
        # 利用者が正しい表記を選べるように、対応 ID を並べて示す
        choices = ", ".join(ALLOWED_LICENSE_IDS)
        problems.append(f"ライセンス ID は {choices} のいずれかにしてください")

    # ok は problems が空かどうかだけで決め、二つの値がずれないようにする
    return {"ok": not problems, "problems": problems}
