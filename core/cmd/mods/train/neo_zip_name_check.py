# 判断: 空文字と空白のみの名前は problems に入れて ok False にする。大文字小文字は区別しない。未指定は引数必須のため TypeError。str 以外は TypeError とする。


# {"責務": "ファイル名が zip の拡張子で終わるかを検査する", "処理": "name が str かを確認し、空白のみかを先に見てから、小文字にした名前が「.zip」で終わるかを調べる", "引数": {"name": "検査するファイル名（str）"}, "戻り値": "{\"ok\": 問題がなければ True, \"problems\": 問題の文字列の list}", "エラー": {"TypeError": "name が str でない"}}
def zip_name_check(name: str) -> dict:
    # 型を先に確認する。None や数値を文字列として扱うと誤った結果になるため止める
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")

    problems = []
    # 空白だけの名前はファイル名として無効なので、拡張子の検査より先に拒否する
    # strip() で判定するのは、見た目は空でも空白だけの名前を確実に弾くため
    if name.strip() == "":
        problems.append("ファイル名が空です")
        # 名前がない時に拡張子を調べても意味がないため、ここで返す
        return {"ok": False, "problems": problems}

    # 拡張子の大文字小文字は問わない（「.ZIP」も zip として扱う）
    # lower() で揃えてから比較し、元の名前は書き換えない
    if not name.lower().endswith(".zip"):
        problems.append("拡張子が .zip ではありません")

    ok = len(problems) == 0
    return {"ok": ok, "problems": problems}
