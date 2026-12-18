# 判断: 純粋関数。副作用なし。

# 発言者の内部名と表示名の対応表（あなた・アシスタント・システム）
_CHAT_ROLE_LABELS_U9229 = {
    "user": "あなた",
    "assistant": "アシスタント",
    "system": "システム",
}


# {"責務": "発言者を表示名（あなた・アシスタント・システム）に変える", "処理": "role が str か確かめ、user・assistant・system なら対応する表示名を返し、それ以外は ValueError にする", "引数": {"role": "発言者の str（user・assistant・system のいずれか）"}, "戻り値": "表示名の str", "エラー": {"TypeError": "role が str でない", "ValueError": "role が user・assistant・system のどれでもない"}}
def neo_chat_role_label_u9229(role: str) -> str:
    # 型を先に確認する（str 以外は型の誤り）
    if not isinstance(role, str):
        raise TypeError("role は str で指定してください")
    # 対応表に無い値は範囲外として扱う
    if role not in _CHAT_ROLE_LABELS_U9229:
        raise ValueError("role は user・assistant・system のいずれかである必要があります")
    return _CHAT_ROLE_LABELS_U9229[role]
