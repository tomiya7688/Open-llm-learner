# 判断: 下限は 0 以上の int。負の下限は ValueError。文字数は len（コードポイント数）で数え、下限ちょうどは合格とする。bool は int として扱わず TypeError。下限割れは problems に積み、ok は problems が空の時だけ True。
# {"責務": "文字列の文字数が下限以上かを判定し、理由を問題一覧で返す", "処理": "len で文字数を数え、下限未満なら problems に理由を積む", "引数": {"text": "判定する文字列", "minimum": "下限の文字数（0 以上の int）"}, "戻り値": "ok（bool）、problems（理由の list）、length（文字数）を持つ dict", "エラー": {"TypeError": "text が str でない、または minimum が int でない（bool を含む）", "ValueError": "minimum が負"}}
def check_min_length(text: str, minimum: int) -> dict:
    # 型を先に確認する。bool は isinstance で int になるため、明示的に除外する
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    if isinstance(minimum, bool) or not isinstance(minimum, int):
        raise TypeError("minimum は int で指定してください")
    # 負の下限は意味を持たない指定なので、問題一覧ではなく例外で知らせる
    if minimum < 0:
        raise ValueError("minimum は 0 以上である必要があります")
    # 文字数はコードポイント数で数える（表示上の幅や結合文字は数えない）
    length = len(text)
    problems = []
    # 下限ちょうどは合格にする（未満だけを問題とする）
    if length < minimum:
        problems.append(f"文字数 {length} が下限 {minimum} 未満です")
    # ok は問題が 1 つもない時だけ True にして、ok と problems の食い違いを防ぐ
    return {"ok": not problems, "problems": problems, "length": length}
