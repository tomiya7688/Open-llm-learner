# 判断: 純粋関数。副作用なし。


# {"責務": "添付の名前が使えるかを確かめる", "処理": "名前が空でないこと、255 文字以下であることを確かめ、問題を一覧にする", "引数": {"name": "添付の名前（str）"}, "戻り値": "ok（bool）と problems（問題の文字列の list）を持つ dict", "エラー": {"TypeError": "str 以外"}}
def neo_chat_attachment_name_check(name: str) -> dict:
    # str 以外は名前として扱わず型エラーにする（bool や数値も含む）
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    problems = []
    # 空の名前は使えない
    if name == "":
        problems.append("添付の名前が空です")
    # 255 文字を超える名前は使えない
    if len(name) > 255:
        problems.append("添付の名前は 255 文字以下にしてください")
    return {"ok": not problems, "problems": problems}
