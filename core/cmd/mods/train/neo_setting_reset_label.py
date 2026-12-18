# 判断: bool 以外（int の 1 や 0 を含む）は設定の初期化指定として扱わず TypeError とする。表示は二語のみ。


# {"責務": "設定の初期化指定を表示語にする", "処理": "True なら「初期値に戻しました」、False なら「変更はそのまま」を返す", "引数": {"reset": "初期化するかどうか。bool"}, "戻り値": "「初期値に戻しました」または「変更はそのまま」", "エラー": {"TypeError": "reset が bool でない"}}
def neo_setting_reset_label(reset: bool) -> str:
    # 型を先に確認する（int の 1 や 0 は bool として扱わない）
    if not isinstance(reset, bool):
        raise TypeError("reset は bool で指定してください")
    # True は初期化の表示、False は変更なしの表示にする
    if reset:
        return "初期値に戻しました"
    return "変更はそのまま"
