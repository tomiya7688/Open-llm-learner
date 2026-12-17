# 判断: 許可するのは "light"・"dark"・"system" の完全一致のみ。空文字や他の値は例外にせず problems に入れる。大文字違いは小文字での指定を促す問題として返す。
ALLOWED_THEMES = ("light", "dark", "system")


# {"責務": "テーマ名が対応値（light・dark・system）かを検査する", "処理": "型を確認し、許可リストに完全一致するかを見て、大文字違いなら小文字での指定を案内する", "引数": {"theme": "検査するテーマ名。light・dark・system のいずれかの str"}, "戻り値": {"ok": "問題が無ければ True", "problems": "見つかった問題の日本語の一覧（問題が無ければ空）"}, "エラー": {"TypeError": "theme が str でない場合（bool を含む）"}}
def check_theme(theme: str) -> dict:
    # 型を先に確認する（None や数値はテーマ名として扱わない）
    if not isinstance(theme, str):
        raise TypeError("theme は str で指定してください")
    problems = []
    # 許可リストに完全一致するかを確かめる
    if theme not in ALLOWED_THEMES:
        # 大文字違いだけの入力は、直すべき点が明確なので別の案内を出す
        if theme.lower() in ALLOWED_THEMES:
            problems.append("テーマ名は小文字で指定してください（例: dark）")
        else:
            problems.append('テーマは "light"・"dark"・"system" のいずれかである必要があります')
    # 問題が無いときだけ ok を True にする
    return {"ok": not problems, "problems": problems}
