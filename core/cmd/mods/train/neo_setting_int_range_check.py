# 判断: 下限・上限・設定値はいずれも bool を含めず int のみ受け付ける。下限が上限より大きい場合は範囲が空のため ValueError とする。範囲外の問題文は「設定値が範囲外」の一語に固定する。


# {"責務": "int の設定値が下限以上上限以下かを確認する", "処理": "型と範囲の前提を確認し、範囲内なら ok、範囲外なら problems に「設定値が範囲外」を入れて返す", "引数": {"value": "設定値。int", "low": "下限。int", "high": "上限。int で low 以上"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "value・low・high のいずれかが int でない（bool を含む）", "ValueError": "low が high より大きい"}}
def neo_setting_int_range_check(value: int, low: int, high: int) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("value は int で指定してください")
    if isinstance(low, bool) or not isinstance(low, int):
        raise TypeError("low は int で指定してください")
    if isinstance(high, bool) or not isinstance(high, int):
        raise TypeError("high は int で指定してください")
    # 範囲が空になる指定は呼び出し側の誤りとして扱う
    if low > high:
        raise ValueError("low は high 以下である必要があります")
    # 範囲内なら ok、範囲外なら問題を一つ入れる
    if low <= value <= high:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["設定値が範囲外"]}
