# 判断: 範囲外は ValueError ではなく problems に「拡大率の範囲外」を入れて返す。型違いのみ TypeError とする（bool は整数として扱わない）。


# {"責務": "拡大率が 50 以上 200 以下かを判定する", "処理": "zoom が 50 以上 200 以下なら ok、範囲外なら problems に「拡大率の範囲外」を入れて返す", "引数": {"zoom": "拡大率（int）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "zoom が int でない（bool を含む）"}}
def neo_zoom_range_check(zoom: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(zoom, bool) or not isinstance(zoom, int):
        raise TypeError("zoom は int で指定してください")
    # 範囲内なら ok、範囲外なら理由を返す
    if 50 <= zoom <= 200:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["拡大率の範囲外"]}
