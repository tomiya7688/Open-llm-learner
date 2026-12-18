# 判断: bool 以外（int の 1 や 0 を含む）は設定値として扱わず TypeError とする。表示は「有効」「無効」の二語のみ。


# {"責務": "bool の設定値を「有効」または「無効」の表示語にする", "処理": "True なら「有効」、False なら「無効」を返す", "引数": {"value": "設定値。bool"}, "戻り値": "「有効」または「無効」", "エラー": {"TypeError": "value が bool でない"}}
def neo_setting_bool_label(value: bool) -> str:
    # 型を先に確認する（int の 1 や 0 は bool として扱わない）
    if not isinstance(value, bool):
        raise TypeError("value は bool で指定してください")
    # True は有効、False は無効として表示する
    if value:
        return "有効"
    return "無効"
