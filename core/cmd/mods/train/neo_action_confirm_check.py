# 判断: read と write は確認不要で ok、delete と network は「確認が必要」を problems に入れて ok を False にする。知らない操作は仕様どおり ValueError、型違いは TypeError とする。
# {"責務": "操作の種類を見て、実行前に利用者の確認が必要かを判定する", "処理": "action が read・write なら ok、delete・network なら problems に「確認が必要」を入れた結果を返す", "引数": {"action": "操作の種類。read・write・delete・network のいずれかの str"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の dict", "エラー": {"TypeError": "action が str でない", "ValueError": "action が read・write・delete・network のどれでもない"}}
def neo_action_confirm_check(action: str) -> dict:
    # 型を先に確認する
    if not isinstance(action, str):
        raise TypeError("action は str で指定してください")
    # 確認が不要な操作は ok にする
    if action in ("read", "write"):
        return {"ok": True, "problems": []}
    # 確認が必要な操作は problems に入れる
    if action in ("delete", "network"):
        return {"ok": False, "problems": ["確認が必要"]}
    raise ValueError("action は read・write・delete・network のいずれかである必要があります")
