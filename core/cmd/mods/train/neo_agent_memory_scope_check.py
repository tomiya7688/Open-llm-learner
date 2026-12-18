# 判断: 純粋関数。副作用なし。

# 記憶の範囲として許す値
_SCOPES = frozenset({"session", "project", "global"})


# {"責務":"記憶の範囲が session・project・global のいずれかかを確認する","処理":"型を確認し、許す値の集合に含まれるかを調べ、合えば ok、違えば問題を返す","引数":{"scope":"記憶の範囲（str）"},"戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":{"TypeError":"scope が str でない時"}}
def neo_agent_memory_scope_check(scope: str) -> dict:
    # 型を先に確認する
    if not isinstance(scope, str):
        raise TypeError("scope は str で指定してください")
    # 集合に含まれるかで確かめる（前後の空白や大文字は許さない）
    if scope in _SCOPES:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["記憶の範囲が不正"]}
