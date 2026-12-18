# 判断: 実行回数が上限未満なら ok とする。範囲外（負の回数、1 未満の上限）は ValueError、型違いと bool は TypeError にする。
# {"責務": "エージェントの実行回数が上限に達していないかを判定する", "処理": "count が limit 未満なら ok、以上なら problems に「上限到達」を入れて返す", "引数": {"count": "実行回数（int、0 以上）", "limit": "上限（int、1 以上）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書", "エラー": {"TypeError": "count または limit が int でない場合、または bool の場合", "ValueError": "count が負、または limit が 1 未満の場合"}}
def neo_agent_step_check(count: int, limit: int) -> dict:
    # 型を先に確認する（bool は int の一種だが拒否する）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 上限未満なら ok、以上なら上限到達を問題として返す
    if count < limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["上限到達"]}
