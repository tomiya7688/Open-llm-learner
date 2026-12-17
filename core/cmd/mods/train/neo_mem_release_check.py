# 判断: メモリ解放の方針は "never" "idle" "always" の 3 種を正とする。未知の方針は ValueError ではなく {ok: false} で返す。型違いは TypeError とする。


# {"責務": "メモリを解放する方針が既知の値かを検査する", "処理": "policy の型を確認し、\"never\" \"idle\" \"always\" のいずれかなら ok を返し、他なら問題文を添えて返す", "引数": {"policy": "メモリ解放の方針（str）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "policy が str でない"}}
def neo_mem_release_check(policy: str) -> dict:
    # 型を先に確認する
    if not isinstance(policy, str):
        raise TypeError("policy は str で指定してください")
    # 既知の方針だけを正常とする
    if policy in ("never", "idle", "always"):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["未知の解放方針"]}
