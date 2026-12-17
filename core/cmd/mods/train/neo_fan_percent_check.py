# 判断: ファン速度は 0 以上 100 以下の百分率とする。範囲外は例外にせず problems で返す。型違い（bool を含む）は TypeError とする。
MIN_PERCENT = 0
MAX_PERCENT = 100


# {"責務": "ファン速度の百分率が範囲内か判定する", "処理": "速度が 0 以上 100 以下なら正常、外れていれば「範囲外」の問題を problems に入れる", "引数": {"percent": "ファン速度（％）。int"}, "戻り値": "ok と problems を持つ辞書（problems は文字列のリスト）", "エラー": {"TypeError": "percent が int でない（bool を含む）"}}
def check_fan_percent(percent: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(percent, bool) or not isinstance(percent, int):
        raise TypeError("percent は int で指定してください")
    # 範囲内なら正常、範囲外なら問題を返す
    if MIN_PERCENT <= percent <= MAX_PERCENT:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["範囲外"]}
