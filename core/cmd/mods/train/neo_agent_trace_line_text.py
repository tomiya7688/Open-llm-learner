# 判断: 純粋関数。副作用なし。


# {"責務":"記録の 1 行を「[記録] 本文」にする","処理":"型を検査し、空白だけなら拒否し、接頭辞を付けて返す","引数":{"line":"記録の 1 行（str）"},"戻り値":"str","エラー":{"TypeError":"str でない","ValueError":"空、または空白だけ"}}
def neo_agent_trace_line_text(line):
    # 型が違えば TypeError にする
    if not isinstance(line, str):
        raise TypeError("line は str である必要があります")
    # 空白だけの行は記録として意味がないので拒否する
    if line.strip() == "":
        raise ValueError("line は空でない必要があります")
    return "[記録] " + line
