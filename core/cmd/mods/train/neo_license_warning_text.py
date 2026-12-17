# 判断: ライセンス ID は前後の空白を除いてから判定し、空（空白のみを含む）は ValueError とする。判定は大文字小文字を区別する完全一致とする。
PROPRIETARY_ID = "proprietary"


# {"責務": "ライセンス ID から配布時の注意文を決める", "処理": "str 型を確認し、前後の空白を除いて空でないことを確かめてから、proprietary なら許諾の必要を、それ以外なら配布条件の確認を返す", "引数": {"license_id": "ライセンス ID（str、空でないこと）"}, "戻り値": "配布時の注意文の文字列", "エラー": {"TypeError": "license_id が str でない（bool を含む）", "ValueError": "license_id が空"}}
def license_warning_text(license_id: str) -> str:
    # 型を先に確認する
    if not isinstance(license_id, str):
        raise TypeError("license_id は str で指定してください")
    # 前後の空白を除き、空なら拒否する
    clean_id = license_id.strip()
    if clean_id == "":
        raise ValueError("license_id は空でない必要があります")
    # 独自（proprietary）のときだけ許諾が必要と返す
    if clean_id == PROPRIETARY_ID:
        return "配布には許諾が必要"
    return "配布条件を確認"
