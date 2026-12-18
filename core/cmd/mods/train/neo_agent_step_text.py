# 判断: 純粋関数。副作用なし。手数と上限から「N/M 手目」の文字列を作る。


# {"責務": "実行の手数を「N/M 手目」の表示文字列にする", "処理": "int 型を確認し、手数が 0 以上、上限が 1 以上、手数が上限以下かを確かめてから、「手数/上限 手目」を作る", "引数": {"steps": "実行の手数（int、0 以上）", "limit": "手数の上限（int、1 以上）"}, "戻り値": "「N/M 手目」の形の文字列（str）", "エラー": {"TypeError": "引数が int でない（bool を含む）", "ValueError": "手数が負、上限が 1 未満、または手数が上限を超える"}}
def neo_agent_step_text(steps: int, limit: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    for name, value in (("steps", steps), ("limit", limit)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(name + " は int で指定してください")
    if steps < 0:
        raise ValueError("steps は 0 以上で指定してください")
    if limit < 1:
        raise ValueError("limit は 1 以上で指定してください")
    # 手数が上限を超えた表示は作らない
    if steps > limit:
        raise ValueError("steps は limit 以下で指定してください")
    return f"{steps}/{limit} 手目"
