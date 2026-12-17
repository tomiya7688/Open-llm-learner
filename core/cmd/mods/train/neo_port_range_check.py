# 判断: ポート範囲は 1024 以上 65535 以下の閉区間とし、範囲外は例外にせず problems で返す。bool は int の部分型だが、ポート番号ではないため TypeError にする。
MIN_PORT = 1024
MAX_PORT = 65535


# {"責務": "ポート番号が利用可能な範囲に入るか検査する", "処理": "1024 以上 65535 以下なら ok、それ以外は「ポートが範囲外」を problems に入れて返す", "引数": {"port": "ポート番号。int（bool 不可）"}, "戻り値": "{ok: bool, problems: list[str]} の辞書", "エラー": {"TypeError": "port が int でない、または bool"}}
def neo_port_range_check(port: int) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(port, bool) or not isinstance(port, int):
        raise TypeError("port は int で指定してください")
    # 範囲内なら問題なしを返す
    if MIN_PORT <= port <= MAX_PORT:
        return {"ok": True, "problems": []}
    # 範囲外は問題として返す
    return {"ok": False, "problems": ["ポートが範囲外"]}
