# 判断: 文字の大きさは int の 10 以上 28 以下を ok とする。範囲外は ValueError にせず problems に載せる。型違い（bool を含む）は TypeError とする。


# {"責務": "文字の大きさが表示可能な範囲か確認する", "処理": "size が int で 10 以上 28 以下なら ok を True にする。範囲外なら problems に「文字の大きさが範囲外」を入れる", "引数": {"size": "文字の大きさ（int）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "size が int でない、または bool である"}}
def neo_font_size_check_u8846(size: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(size, bool) or not isinstance(size, int):
        raise TypeError("size は int で指定してください")
    # 範囲内なら ok、範囲外なら問題を一件入れる
    if 10 <= size <= 28:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["文字の大きさが範囲外"]}
