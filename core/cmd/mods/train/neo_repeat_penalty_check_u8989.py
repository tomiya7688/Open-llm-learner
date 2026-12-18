# 判断: 純粋関数。副作用なし。
# 繰り返しの罰の範囲は 1.0 以上 2.0 以下とする。int も数値として受け付け、bool は数値として扱わない。


# {"責務": "繰り返しの罰が 1.0 以上 2.0 以下かを確かめる", "処理": "penalty が範囲内なら ok、範囲外なら problems に「繰り返しの罰が範囲外」を入れて返す", "引数": {"penalty": "繰り返しの罰（float）。int も可"}, "戻り値": "ok（bool）と problems（list[str]）を持つ辞書", "エラー": {"TypeError": "penalty が数値でない、または bool"}}
def neo_repeat_penalty_check_u8989(penalty: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(penalty, bool) or not isinstance(penalty, (int, float)):
        raise TypeError("penalty は数値で指定してください")
    # 両端を含む範囲で確かめる。NaN は比較が偽になるため範囲外として扱う
    if 1.0 <= penalty <= 2.0:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["繰り返しの罰が範囲外"]}
