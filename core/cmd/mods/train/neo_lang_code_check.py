# 判断: 対応する言語コードは ja・en・zh・ko・other の 5 つに限る。照合は完全一致で行い、大文字や前後の空白は対応外とする。型違いは TypeError とする。

# 対応する言語コードの一覧
_SUPPORTED_LANGS = ("ja", "en", "zh", "ko", "other")


# {"責務": "言語コードが対応範囲かを判定する", "処理": "lang を ja・en・zh・ko・other と完全一致で照合し、一致すれば ok、他は「未対応の言語」を問題一覧に入れる", "引数": {"lang": "言語コード。str"}, "戻り値": "ok と problems を持つ辞書。ok は bool、problems は list", "エラー": {"TypeError": "lang が str でない"}}
def lang_code_check(lang: str) -> dict:
    # 型を先に確認する
    if not isinstance(lang, str):
        raise TypeError("lang は str で指定してください")
    # 対応する言語コードかを完全一致で確認する
    if lang in _SUPPORTED_LANGS:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["未対応の言語"]}
