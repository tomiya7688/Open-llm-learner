# 判断: 道具名は完全一致で照合する（大文字小文字や前後の空白は区別する）。許可の一覧が空なら、どの道具も許可されていないとして problems を返す。型違いは TypeError とする。
# {"責務": "呼び出す道具名が許可の一覧に含まれるかを確認する", "処理": "tool_name が allowed に含まれていれば ok を True にし、含まれていなければ problems に「許可されていない道具」を入れる", "引数": {"tool_name": "呼び出す道具名（str）", "allowed": "許可された道具名の一覧（list[str]）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "tool_name が str でない、または allowed が list でない、または allowed の要素が str でない"}, "副作用": "なし"}
def neo_tool_call_pick_check(tool_name: str, allowed: list[str]) -> dict:
    # 型を先に確認する
    if not isinstance(tool_name, str):
        raise TypeError("tool_name は str で指定してください")
    if not isinstance(allowed, list):
        raise TypeError("allowed は list で指定してください")
    for item in allowed:
        if not isinstance(item, str):
            raise TypeError("allowed の要素は str で指定してください")
    # 一覧に含まれていれば ok、無ければ問題として記録する
    if tool_name in allowed:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["許可されていない道具"]}
