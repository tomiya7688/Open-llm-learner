# 判断: 純粋関数。副作用なし。

# 発言の役割と日本語表示の対応表（利用者・モデル・設定の順に並べる）
_CHAT_ROLE_LABELS = {
    "user": "利用者",
    "assistant": "モデル",
    "system": "設定",
}


# {"責務": "発言の役割を日本語の表示名にする", "処理": "role が user・assistant・system なら対応する表示名を返し、それ以外は ValueError にする", "引数": {"role": "発言の役割。user・assistant・system のいずれかの str"}, "戻り値": "表示名の str（user は「利用者」、assistant は「モデル」、system は「設定」）", "エラー": {"TypeError": "role が str でない", "ValueError": "role が user・assistant・system のどれでもない"}}
def neo_chat_role_label(role: str) -> str:
    # 型を先に確認する（str 以外は型の誤り）
    if not isinstance(role, str):
        raise TypeError("role は str で指定してください")
    # 対応表に無い値は範囲外として扱う
    if role not in _CHAT_ROLE_LABELS:
        raise ValueError("role は user・assistant・system のいずれかである必要があります")
    return _CHAT_ROLE_LABELS[role]
