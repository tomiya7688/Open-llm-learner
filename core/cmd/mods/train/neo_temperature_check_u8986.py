# 判断: 純粋関数。副作用なし。
# 温度（float）の範囲は 0.0 以上 2.0 以下とする。int も数値として受け付け、bool は数値として扱わない。


# {"責務": "生成の温度が 0.0 以上 2.0 以下かを確かめる", "処理": "temperature が範囲内なら ok、範囲外なら problems に「温度が範囲外」を入れて返す", "引数": {"temperature": "生成の温度（float）。int も可"}, "戻り値": "ok（bool）と problems（list[str]）を持つ辞書", "エラー": {"TypeError": "temperature が数値でない、または bool"}}
def neo_temperature_check_u8986(temperature: float) -> dict:
    # 型を先に確認する（bool は int の一種だが数値として扱わない）
    if isinstance(temperature, bool) or not isinstance(temperature, (int, float)):
        raise TypeError("temperature は数値で指定してください")
    # 範囲は両端を含む。NaN は比較が偽になるため範囲外として扱う
    if 0.0 <= temperature <= 2.0:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["温度が範囲外"]}
