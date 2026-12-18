# 判断: 純粋関数。副作用なし。


# {"責務": "Strata の待ち受けポート番号が許される範囲にあるかを確かめる", "処理": "int 型を確認し、1024 以上 65535 以下なら ok、範囲外なら problems に理由を入れる", "引数": {"port": "ポート番号（int）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "port が int でない（bool を含む）"}}
def neo_strata_port_check(port: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(port, bool) or not isinstance(port, int):
        raise TypeError("port は int で指定してください")
    # 1024 以上 65535 以下を許可する
    if 1024 <= port <= 65535:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["ポートが範囲外"]}
