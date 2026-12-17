# 判断: 表示幅は 20 以上 120 以下を正常とし、外れた時は問題を一件だけ返す。bool は int として扱わず TypeError とする。
MIN_WIDTH = 20  # 表示幅の下限（含む）
MAX_WIDTH = 120  # 表示幅の上限（含む）


# {"責務": "発話の表示幅が許容範囲にあるかを検査する", "処理": "bool と int 以外を型で弾き、20 以上 120 以下なら問題なし、外れていれば範囲外を一件返す", "引数": {"width": "発話の表示幅。int"}, "戻り値": "ok（真偽値）と problems（問題の文字列の一覧）を持つ辞書", "エラー": {"TypeError": "width が int でない、または bool"}}
def check_bubble_width(width: int) -> dict:
    # 型を先に確認する（bool は int の一種だが表示幅としては扱わない）
    if isinstance(width, bool) or not isinstance(width, int):
        raise TypeError("width は int で指定してください")
    if MIN_WIDTH <= width <= MAX_WIDTH:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["範囲外"]}
