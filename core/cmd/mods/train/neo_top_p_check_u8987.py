# 判断: 純粋関数。副作用なし。
# top_p の範囲は 0 より大きく 1.0 以下とする。int も数値として受け付け、bool は数値として扱わない。


# {"責務": "top_p が 0 より大きく 1.0 以下かを確かめる", "処理": "top_p が範囲内なら ok、範囲外なら problems に「top_p が範囲外」を入れて返す", "引数": {"top_p": "核サンプリングの確率質量（float）。int も可"}, "戻り値": "ok（bool）と problems（list[str]）を持つ辞書", "エラー": {"TypeError": "top_p が数値でない、または bool"}}
def neo_top_p_check_u8987(top_p: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(top_p, bool) or not isinstance(top_p, (int, float)):
        raise TypeError("top_p は数値で指定してください")
    # 下端は含まず、上端は含む。NaN は比較が偽になるため範囲外として扱う
    if 0 < top_p <= 1.0:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["top_p が範囲外"]}
