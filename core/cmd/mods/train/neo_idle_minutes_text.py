# 判断: 空き時間は 0 分も有効な値として扱う。負の値は ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "空き時間の分数を日本語の一行にする", "処理": "minutes をそのまま使い「N 分間の空き」の形で返す", "引数": {"minutes": "空き時間（分）。0 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "minutes が int でない（bool を含む）", "ValueError": "minutes が負"}}
def neo_idle_minutes_text(minutes: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(minutes, bool) or not isinstance(minutes, int):
        raise TypeError("minutes は int で指定してください")
    # 値の範囲を確認する
    if minutes < 0:
        raise ValueError("minutes は 0 以上である必要があります")
    return f"{minutes} 分間の空き"
