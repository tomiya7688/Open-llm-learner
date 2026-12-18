# 判断: 今日の通知数は 0 以上、上限は 1 以上の int とする。通知数が上限に達したら（上限と同じ値も）問題ありとする。int でない・bool は TypeError、範囲外は ValueError とする。
# {"責務": "今日の通知数が上限に達していないかを判定する", "処理": "sent_today が limit 未満なら ok、以上なら problems に「通知の上限」を入れる", "引数": {"sent_today": "今日の通知数。0 以上の int", "limit": "通知の上限。1 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "どちらかが int でない（bool を含む）", "ValueError": "sent_today が負、または limit が 1 未満"}}
def neo_notify_quota_check(sent_today: int, limit: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(sent_today, bool) or not isinstance(sent_today, int):
        raise TypeError("sent_today は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if sent_today < 0:
        raise ValueError("sent_today は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 上限未満なら ok、上限に達していれば問題を 1 件入れる
    if sent_today < limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["通知の上限"]}
