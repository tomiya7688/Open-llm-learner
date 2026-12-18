# 判断: 検証の割合は 0.05 以上 0.3 以下を ok とする。範囲外（有限でない値を含む）は ValueError にせず problems に記録する。bool は数値として扱わず TypeError とする。


# {"責務": "検証データの割合が許容範囲内かを確かめる", "処理": "割合が 0.05 以上 0.3 以下なら ok に true を返す。範囲外なら problems に「検証の割合が範囲外」を入れて false を返す", "引数": {"ratio": "検証データの割合（float）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "ratio が数値でない（bool を含む）"}}
def neo_holdout_ratio_check(ratio: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio は数値で指定してください")
    # 範囲内なら ok、範囲外（NaN を含む）は問題として記録する
    if 0.05 <= ratio <= 0.3:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["検証の割合が範囲外"]}
