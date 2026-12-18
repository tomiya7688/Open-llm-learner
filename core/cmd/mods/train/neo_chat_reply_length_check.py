# 判断: 純粋関数。副作用なし。
# 返答の長さとして許可する値の集合
_VALID = ("short", "normal", "long")


# {"責務":"返答の長さの値が許可された値か検査する","処理":"short・normal・long のいずれかなら ok、それ以外は problems に理由を入れる","引数":"value: 返答の長さ（str）","戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":"value が str でない場合は TypeError","副作用":"なし"}
def neo_chat_reply_length_check(value):
    # 型の確認（str 以外は拒否）
    if not isinstance(value, str):
        raise TypeError("value は str である必要があります")
    # 許可された値なら問題なし
    if value in _VALID:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": [f"返答の長さが不正です: {value!r}"]}
