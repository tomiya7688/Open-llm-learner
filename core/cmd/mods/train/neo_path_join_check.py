# 判断: 空のリストと空文字の要素は problems に入れて ok False にする。未指定は引数必須のため TypeError。要素の型違いは値の検査より先に TypeError にする。判定は安全側に寄せ、「..」は部分一致で拒否する。


# {"責務": "区切りの要素から「/」で結ぶパスを作り、安全に使えるかを検査する", "処理": "list と各要素の型を先に確認し、空・「..」・先頭の「/」・NUL 文字を問題として集めて、問題がなければ連結する", "引数": {"parts": "パスの区切りになる要素の list（各要素は str）"}, "戻り値": "{\"ok\": 問題がなければ True, \"problems\": 問題の文字列の list, \"path\": 問題がなければ連結したパス、あれば空文字}", "エラー": {"TypeError": "parts が list でない、または要素に str 以外が混じる"}}
def path_join_check(parts: list) -> dict:
    # 型を先に確認する。型が違うと値の検査そのものが成り立たないため、ここで止める
    if not isinstance(parts, list):
        raise TypeError("parts は list で指定してください")
    for part in parts:
        if not isinstance(part, str):
            raise TypeError("parts の要素は str で指定してください")

    # 問題は途中で止めず、見つけたものを全部集める。直し方を一度に示せるようにするため
    problems = []
    if len(parts) == 0:
        problems.append("要素が空です")

    for index, part in enumerate(parts):
        # 空文字の要素は「a//b」のような二重の区切りを作るため拒否する
        if part == "":
            problems.append(f"{index} 番目の要素が空です")
        # 「..」は親ディレクトリへの移動になるため、部分一致で拒否する
        # 「a..b」のような無害な名前も含めて弾くが、安全側に倒すための意図的な判断
        if ".." in part:
            problems.append(f"{index} 番目の要素に「..」が含まれています")
        # 先頭の「/」は絶対パスになり、区切りとして結ぶ意味が変わるため拒否する
        if part.startswith("/"):
            problems.append(f"{index} 番目の要素が「/」で始まっています")
        # NUL 文字はファイル名として扱えず、OS の API で切り詰められる恐れがあるため拒否する
        if "\x00" in part:
            problems.append(f"{index} 番目の要素に NUL 文字が含まれています")

    ok = len(problems) == 0
    # 問題があるときはパスを作らず空文字にする。不完全なパスを呼び出し側に渡さないため
    path = "/".join(parts) if ok else ""
    return {"ok": ok, "problems": problems, "path": path}
