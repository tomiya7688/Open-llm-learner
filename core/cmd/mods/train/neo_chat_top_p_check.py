# 判断: 純粋関数。副作用なし。0 より大きく 1 以下なら ok。外れたら問題を 1 件返す。


# {"責務": "top_p（核サンプリングの確率の累積）が使える範囲かを確認する", "処理": "型を確認し、0 より大きく 1 以下なら ok、外れたら「top_p が範囲外」を problems に入れる", "引数": {"top_p": "top_p（float。int も可、bool は不可）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書", "エラー": {"TypeError": "top_p が数値でない（bool を含む）"}}
def neo_chat_top_p_check(top_p: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(top_p, bool) or not isinstance(top_p, (int, float)):
        raise TypeError("top_p は float で指定してください")
    # NaN は比較が偽になるため、範囲の肯定形で一緒に弾く
    if 0 < top_p <= 1:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["top_p が範囲外"]}
