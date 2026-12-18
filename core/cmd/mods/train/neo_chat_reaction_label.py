# 判断: 純粋関数。副作用なし。
_表示名 = {"good": "良い", "bad": "悪い", "none": "なし"}


# {"責務":"反応の英字コードを表示名に変える","処理":"good・bad・none を対応する表示名へ写像し、他は ValueError にする","引数":"reaction 反応（str）","戻り値":"表示名（str）","エラー":"str 以外は TypeError、good・bad・none 以外は ValueError"}
def neo_chat_reaction_label(reaction):
    # 型を先に検査し、bool などの誤入力を弾く
    if type(reaction) is not str:
        raise TypeError("reaction は str である必要があります")
    if reaction not in _表示名:
        raise ValueError("reaction は good・bad・none のいずれかです")
    return _表示名[reaction]
