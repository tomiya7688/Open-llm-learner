# 判断: 上限は 1 以上の int。0 以下は ValueError。文字数は len（コードポイント数）で数え、上限ちょうどは合格とする。bool は int として扱わず TypeError。超過は problems に積み、ok は problems が空の時だけ True。
# {"責務": "文字列の文字数が上限以下かを判定し、理由を問題一覧で返す", "処理": "len で文字数を数え、上限を超えたら problems に理由を積む", "引数": {"text": "判定する文字列", "maximum": "上限の文字数（1 以上の int）"}, "戻り値": "ok（bool）、problems（理由の list）、length（文字数）を持つ dict", "エラー": {"TypeError": "text が str でない、または maximum が int でない（bool を含む）", "ValueError": "maximum が 0 以下"}}
def check_max_length(text: str, maximum: int) -> dict:
    # 型を先に確認する。bool は isinstance で int になるため、明示的に除外する
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    if isinstance(maximum, bool) or not isinstance(maximum, int):
        raise TypeError("maximum は int で指定してください")
    # 上限 0 は空文字以外すべて失敗させる無意味な指定になるため、1 以上に限る
    if maximum <= 0:
        raise ValueError("maximum は 1 以上である必要があります")
    # 文字数はコードポイント数で数える（表示上の幅や結合文字は数えない）
    length = len(text)
    problems = []
    # 上限ちょうどは合格にする（超過だけを問題とする）
    if length > maximum:
        problems.append(f"文字数 {length} が上限 {maximum} を超えています")
    # ok は問題が 1 つもない時だけ True にして、ok と problems の食い違いを防ぐ
    return {"ok": not problems, "problems": problems, "length": length}
