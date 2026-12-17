# 判断: 許可するのは "ja" と "en" の完全一致のみ。空文字や他の言語は例外にせず problems に入れる。大文字の "JA" などは小文字での指定を促す問題として返す。
ALLOWED_LOCALES = ("ja", "en")


# {"責務": "言語コードが対応言語（ja・en）かを検査する", "処理": "型を確認し、許可リストに完全一致するかを見て、大文字違いなら小文字での指定を案内する", "引数": {"locale": "検査する言語コード。例 ja や en の str"}, "戻り値": {"ok": "問題が無ければ True", "problems": "見つかった問題の日本語の一覧（問題が無ければ空）"}, "エラー": {"TypeError": "locale が str でない場合（bool を含む）"}}
def check_locale(locale: str) -> dict:
    # 型を先に確認する（None や数値は言語コードとして扱わない）
    if not isinstance(locale, str):
        raise TypeError("locale は str で指定してください")
    problems = []
    # 許可リストに完全一致するかを確かめる
    if locale not in ALLOWED_LOCALES:
        # 大文字違いだけの入力は、直すべき点が明確なので別の案内を出す
        if locale.lower() in ALLOWED_LOCALES:
            problems.append("言語コードは小文字で指定してください（例: ja）")
        else:
            problems.append('言語コードは "ja" か "en" である必要があります')
    # 問題が無いときだけ ok を True にする
    return {"ok": not problems, "problems": problems}
