# 判断: フォーカス枠の幅は 1 以上 4 以下の int を ok とし、範囲外は ValueError にせず problems で返す。bool は整数として扱わず TypeError とする。


# {"責務": "フォーカス枠の幅が許容範囲にあるかを検査する", "処理": "width が 1 以上 4 以下なら ok、範囲外なら problems に「フォーカス枠の幅が範囲外」を入れて返す", "引数": {"width": "フォーカス枠の幅（px 相当）。int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "width が int でない（bool を含む）"}}
def neo_focus_ring_check(width: int) -> dict:
    # 型を先に確認する（bool は int の一種だが枠の幅としては扱わない）
    if isinstance(width, bool) or not isinstance(width, int):
        raise TypeError("width は int で指定してください")
    # 1 以上 4 以下を許容する
    if 1 <= width <= 4:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["フォーカス枠の幅が範囲外"]}
