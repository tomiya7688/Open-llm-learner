# 判断: 余力の割合は 0 以上 90 以下の int を正とする。範囲外は ValueError ではなく {ok: false} で返す。型違い（bool を含む）は TypeError とする。


# {"責務": "計算資源の余力を残す割合が許容範囲にあるかを検査する", "処理": "percent の型を確認し、0 以上 90 以下なら ok を返し、外れていれば問題文を添えて返す", "引数": {"percent": "余力を残す割合（%）。int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "percent が int でない、または bool である"}}
def neo_idle_percent_check(percent: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(percent, bool) or not isinstance(percent, int):
        raise TypeError("percent は int で指定してください")
    # 0 以上 90 以下を正常とする
    if 0 <= percent <= 90:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["余力の割合が範囲外"]}
