# 判断: 文字サイズは 10 以上 32 以下を正常とし、範囲外は ValueError ではなく problems で返して画面側が表示できるようにする。

# {"責務": "文字サイズが許容範囲にあるかを検査する", "処理": "10 以上 32 以下なら ok とし、範囲外なら「文字サイズは 10 以上 32 以下にしてください」を問題に入れる", "引数": {"size": "文字サイズ。int"}, "戻り値": "ok（真偽値）と problems（問題の文字列の一覧）を持つ dict", "エラー": {"TypeError": "size が int でない（bool を含む）"}}
def neo_font_size_check(size: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(size, bool) or not isinstance(size, int):
        raise TypeError("size は int で指定してください")
    problems = []
    # 許容範囲（10 以上 32 以下）を確認する
    if size < 10 or size > 32:
        problems.append("文字サイズは 10 以上 32 以下にしてください")
    return {"ok": not problems, "problems": problems}
