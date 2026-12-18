# 判断: 純粋関数。副作用なし。

# 発言者として使える内部名の一覧
_CHAT_ROLES_ALLOWED = ("user", "assistant", "system")


# {"責務": "発言者が user・assistant・system のいずれかかを確かめる", "処理": "role が str か確かめ、許可された値なら ok、それ以外は problems に理由を入れる", "引数": {"role": "発言者の str"}, "戻り値": "ok（bool）と problems（str の list）を持つ dict", "エラー": {"TypeError": "role が str でない"}}
def neo_chat_role_check(role: str) -> dict:
    # 型を先に確認する（str 以外は型の誤り）
    if not isinstance(role, str):
        raise TypeError("role は str で指定してください")
    # 許可された値なら問題なし、それ以外は理由を一つ入れる
    if role in _CHAT_ROLES_ALLOWED:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["発言者は user・assistant・system のいずれかである必要があります"]}
