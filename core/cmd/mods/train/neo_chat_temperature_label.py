# 判断: 純粋関数。副作用なし。0.0〜2.0 を 3 段階の表示名にする。境界は 0.45 と 1.05 で切る。


# 温度の下限と上限（両端を含む）
_TEMP_MIN = 0.0
_TEMP_MAX = 2.0
# 「正確」と「ふつう」の境目（0.41〜0.49 の隙間は近い方へ寄せる）
_PRECISE_UPPER = 0.45
# 「ふつう」と「自由」の境目（1.01〜1.09 の隙間は近い方へ寄せる）
_NORMAL_UPPER = 1.05


# {"責務": "生成の温度を利用者向けの 3 段階の表示名にする", "処理": "型を確認し、0.0〜2.0 の範囲を確認してから、0.45 未満は「正確（0.0〜0.4）」、1.05 未満は「ふつう（0.5〜1.0）」、それ以外は「自由（1.1〜2.0）」にする", "引数": {"temperature": "温度（float。int も可、bool は不可）"}, "戻り値": "段階の表示名（str）", "エラー": {"TypeError": "temperature が数値でない（bool を含む）", "ValueError": "0.0〜2.0 の範囲外、または NaN"}}
def neo_chat_temperature_label(temperature: float) -> str:
    # 型を先に確認する（bool は int の一種だが数値として扱わない）
    if isinstance(temperature, bool) or not isinstance(temperature, (int, float)):
        raise TypeError("temperature は float で指定してください")
    value = float(temperature)
    # NaN は比較が偽になるため、範囲の否定形で一緒に弾く
    if not (_TEMP_MIN <= value <= _TEMP_MAX):
        raise ValueError("temperature は 0.0〜2.0 の範囲で指定してください")
    if value < _PRECISE_UPPER:
        return "正確（0.0〜0.4）"
    if value < _NORMAL_UPPER:
        return "ふつう（0.5〜1.0）"
    return "自由（1.1〜2.0）"
