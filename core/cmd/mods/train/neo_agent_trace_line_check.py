# 判断: 純粋関数。副作用なし。
# {"責務":"記録の 1 行が空でなく、2000 文字以下かを検査する","処理":"型を検査し、空白だけの行と 2000 文字を超える行を problems に入れる","引数":{"line":"記録の 1 行（str）"},"戻り値":"ok と problems を持つ辞書","エラー":{"TypeError":"line が str でない（bool を含む）"}}

# 記録の 1 行の上限文字数
_MAX_LENGTH = 2000


# {"責務":"記録の 1 行が空でなく、2000 文字以下かを検査する","処理":"型を検査し、問題があれば problems に文言を入れ、ok を決める","引数":{"line":"記録の 1 行（str）"},"戻り値":{"ok":"問題がなければ True","problems":"問題の文言のリスト"},"エラー":{"TypeError":"str でない"}}
def neo_agent_trace_line_check(line):
    # 型が違えば TypeError にする
    if not isinstance(line, str):
        raise TypeError("line は str である必要があります")
    problems = []
    # 空白だけの行は記録として意味がないので問題にする
    if line.strip() == "":
        problems.append("記録の行が空です")
    # 上限を超える行は問題にする
    if len(line) > _MAX_LENGTH:
        problems.append("記録の行が 2000 文字を超えています")
    return {"ok": len(problems) == 0, "problems": problems}
