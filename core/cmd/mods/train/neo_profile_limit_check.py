# 判断: 件数が上限に達したら ok を偽にして問題を一つ返す。範囲外の値（件数が負、上限が 1 未満）は ValueError にする。

# {"責務": "プロフィール件数が上限に達していないかを検査する", "処理": "件数が上限より小さければ ok とし、上限以上なら「上限に達した」を問題に入れる", "引数": {"count": "現在のプロフィール件数。0 以上の int", "limit": "上限件数。1 以上の int"}, "戻り値": "ok（真偽値）と problems（問題の文字列の一覧）を持つ dict", "エラー": {"TypeError": "count か limit が int でない（bool を含む）", "ValueError": "count が負、または limit が 1 未満"}}
def neo_profile_limit_check(count: int, limit: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    problems = []
    # 件数が上限以上なら上限に達したとみなす
    if count >= limit:
        problems.append("上限に達した")
    return {"ok": not problems, "problems": problems}
