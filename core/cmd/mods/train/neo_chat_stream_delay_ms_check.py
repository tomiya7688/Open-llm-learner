# 判断: 純粋関数。副作用なし。


# {"責務": "表示の間隔が許される範囲にあるかを確かめる", "処理": "int を確かめ、0 以上 500 以下なら ok、外れたら問題の文を入れる", "引数": {"ms": "表示の間隔（int、ミリ秒）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]}", "エラー": {"TypeError": "int 以外、bool を含む"}}
def neo_chat_stream_delay_ms_check(ms: int) -> dict:
    # bool は int の一種だが、間隔の値として扱わないため型エラーにする
    if not isinstance(ms, int) or isinstance(ms, bool):
        raise TypeError("ms は int で指定してください")
    # 範囲は両端を含む 0〜500 ミリ秒
    if 0 <= ms <= 500:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["間隔が範囲外"]}
