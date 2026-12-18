# 判断: 経過分と上限分は int のみ受け付ける。経過は 0 以上、上限は 1 以上とし、範囲外は ValueError にする。上限以下なら ok、超えたら problems に「再開の猶予切れ」を入れる。bool は数値として扱わない。


# {"責務": "中断から再開までの経過が猶予の上限以内かを判定する", "処理": "gap_minutes が limit_minutes 以下なら ok、超えたら problems に「再開の猶予切れ」を入れて返す", "引数": {"gap_minutes": "中断から再開までの経過（分）。0 以上の int", "limit_minutes": "再開の猶予の上限（分）。1 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "引数が int でない（bool を含む）", "ValueError": "gap_minutes が負、または limit_minutes が 1 未満"}}
def neo_resume_gap_check(gap_minutes: int, limit_minutes: int) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(gap_minutes, bool) or not isinstance(gap_minutes, int):
        raise TypeError("gap_minutes は int で指定してください")
    if isinstance(limit_minutes, bool) or not isinstance(limit_minutes, int):
        raise TypeError("limit_minutes は int で指定してください")
    # 範囲を確認する
    if gap_minutes < 0:
        raise ValueError("gap_minutes は 0 以上である必要があります")
    if limit_minutes < 1:
        raise ValueError("limit_minutes は 1 以上である必要があります")
    # 上限以下なら ok、超えたら問題を一つ入れる
    if gap_minutes <= limit_minutes:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["再開の猶予切れ"]}
