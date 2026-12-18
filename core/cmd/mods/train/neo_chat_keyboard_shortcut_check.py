# 判断: 純粋関数。副作用なし。
# ショートカット文字列の最大文字数
_MAX_LENGTH = 32


# {"責務":"キーボードショートカットの文字列が空でなく、長すぎないか検査する","処理":"空でなく 32 文字以下なら ok、空や超過は problems に理由を入れる","引数":"shortcut: ショートカットの文字列（str）","戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":"str 以外は TypeError","副作用":"なし"}
def neo_chat_keyboard_shortcut_check(shortcut):
    # 文字列以外は型違いとして拒否する
    if not isinstance(shortcut, str):
        raise TypeError("shortcut は str である必要があります")
    # 問題を集める
    problems = []
    if shortcut == "":
        problems.append("ショートカットが空です")
    if len(shortcut) > _MAX_LENGTH:
        problems.append(f"ショートカットは {_MAX_LENGTH} 文字以下にしてください: {len(shortcut)} 文字")
    return {"ok": not problems, "problems": problems}
