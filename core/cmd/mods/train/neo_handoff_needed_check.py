# 判断: 引き継ぎの基準は 150000 トークン以上とする。bool・非 int は拒否する。
# 基準未満は ok、基準以上は problems に「引き継ぎが必要」を入れる。


# {"責務": "文脈の使用量が引き継ぎの基準に達したかを判定する", "処理": "used が 150000 以上なら problems に「引き継ぎが必要」を入れ、未満なら ok として返す", "引数": {"used": "文脈の使用量（トークン）。0 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "used が int でない（bool を含む）", "ValueError": "used が負"}}
def neo_handoff_needed_check(used: int) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(used, bool) or not isinstance(used, int):
        raise TypeError("used は int で指定してください")
    # 範囲を確認する
    if used < 0:
        raise ValueError("used は 0 以上である必要があります")
    # 基準の 150000 トークン以上なら引き継ぎを促す
    if used >= 150000:
        return {"ok": False, "problems": ["引き継ぎが必要"]}
    return {"ok": True, "problems": []}
