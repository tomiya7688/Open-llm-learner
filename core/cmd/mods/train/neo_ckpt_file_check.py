# 判断: 拡張子は「.ckpt」で終わるかだけを確認し、大文字小文字は区別する。前後の空白も別の名前として扱う。


# {"責務": "ファイル名が .ckpt で終わるかを確認する", "処理": "str.endswith で末尾が .ckpt かを判定し、外れたら問題として記録する", "引数": {"name": "ファイル名の str"}, "戻り値": "ok（bool）と problems（問題の一覧 list）を持つ辞書", "エラー": {"TypeError": "name が str でない"}}
def neo_ckpt_file_check(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    problems = []
    # 末尾が .ckpt でなければ問題として記録する（大文字小文字は区別する）
    if not name.endswith(".ckpt"):
        problems.append("拡張子が .ckpt ではありません")
    return {"ok": len(problems) == 0, "problems": problems}
