# 判断: 純粋関数。副作用なし。


# {"責務":"編集後の発言を検査する","処理":"両方が str か確かめ、編集後が空でなく元と違う時だけ ok にする","引数":"original は元の発言（str）、edited は編集後の発言（str）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"str 以外は TypeError"}
def neo_chat_edit_check(original: str, edited: str) -> dict:
    # bool は str ではないが、型の判定を明示するため両方を個別に確かめる
    if not isinstance(original, str) or not isinstance(edited, str):
        raise TypeError("original と edited は str で指定してください")
    problems = []
    # 空白だけの発言も空として扱う
    if edited.strip() == "":
        problems.append("空の発言")
    # 元の発言と同じなら、編集の意味がないので問題にする
    if edited == original:
        problems.append("変更がない")
    return {"ok": not problems, "problems": problems}
