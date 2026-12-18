# 判断: 純粋関数。副作用なし。

# 記憶の範囲の英語の値と表示名の対応
_SCOPE_LABELS = {
    "session": "セッション",
    "project": "プロジェクト",
    "global": "全体",
}


# {"責務":"記憶の範囲（session・project・global）を表示名に変える","処理":"型を確認し、対応表から表示名を探して返す。対応表にない値は拒否する","引数":{"scope":"記憶の範囲（str: session・project・global のいずれか）"},"戻り値":"表示名の文字列（セッション・プロジェクト・全体のいずれか）","エラー":{"TypeError":"scope が str でない時","ValueError":"session・project・global 以外の値の時"}}
def neo_agent_memory_scope_label(scope: str) -> str:
    # 型を先に確認する
    if not isinstance(scope, str):
        raise TypeError("scope は str で指定してください")
    # 対応表にない値は推測せずに拒否する
    if scope not in _SCOPE_LABELS:
        raise ValueError("記憶の範囲は session・project・global のいずれかです")
    return _SCOPE_LABELS[scope]
