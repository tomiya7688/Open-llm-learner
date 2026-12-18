# 判断: 純粋関数。副作用なし。


# {"責務": "モデル設定の行の集まりに FROM の行がちょうど 1 つあるかを確かめる", "処理": "各行の先頭の語を大文字にして FROM と比べ、件数が 1 なら ok、0 または 2 以上なら problems に理由を入れる", "引数": {"lines": "モデル設定の行の集まり（list[str]）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書。FROM の行が 1 つなら ok は True で problems は空", "エラー": {"TypeError": "lines が list でない、または要素が str でない"}}
def neo_ollama_modelfile_check(lines: list) -> dict:
    # 型を先に確認する（list と各要素の str を確かめる）
    if not isinstance(lines, list):
        raise TypeError("lines は list[str] で指定してください")
    for line in lines:
        if not isinstance(line, str):
            raise TypeError("lines の要素は str で指定してください")
    # 各行の先頭の語が FROM の行を数える（命令は大文字小文字を区別しない）
    from_count = 0
    for line in lines:
        words = line.split()
        if words and words[0].upper() == "FROM":
            from_count += 1
    # FROM の行が 1 つだけなら合格、それ以外は理由を入れる
    if from_count == 1:
        return {"ok": True, "problems": []}
    if from_count == 0:
        return {"ok": False, "problems": ["FROM の行が無い"]}
    return {"ok": False, "problems": ["FROM の行が 2 つ以上ある"]}
