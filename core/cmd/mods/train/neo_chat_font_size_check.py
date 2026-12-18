# 判断: 純粋関数。副作用なし。
# 文字の大きさの下限と上限（点）
_MIN_PT = 10
_MAX_PT = 28


# {"責務":"文字の大きさが許可された範囲か検査する","処理":"10〜28 の整数なら ok、範囲外は problems に理由を入れる","引数":"value: 文字の大きさ（int）","戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":"bool または int 以外は TypeError","副作用":"なし"}
def neo_chat_font_size_check(value):
    # bool は int の部分型だが、型違いとして拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("value は int である必要があります（bool は不可）")
    # 範囲内なら問題なし
    if _MIN_PT <= value <= _MAX_PT:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": [f"文字の大きさは {_MIN_PT}〜{_MAX_PT} の範囲です: {value}"]}
