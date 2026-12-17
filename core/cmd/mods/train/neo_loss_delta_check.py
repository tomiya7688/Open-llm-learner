# 判断: 損失の急変は差の絶対値が 0.5 を超えた時とする。境界の 0.5 ちょうどは正常とみなす。型違い（bool を含む）は TypeError とする。


# {"責務": "直前と直後の損失の急変を判定する", "処理": "後の損失から前の損失を引いた差の絶対値が 0.5 以下なら正常、超えたら急変として problems に問題を入れる", "引数": {"before": "直前の損失。int または float", "after": "直後の損失。int または float"}, "戻り値": "ok と problems を持つ辞書（problems は文字列のリスト）", "エラー": {"TypeError": "before または after が数値でない（bool を含む）"}}
def check_loss_delta(before: float, after: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    for name, value in (("before", before), ("after", after)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} は数値で指定してください")
    # 差の絶対値が 0.5 以下なら正常（NaN は比較が偽になるため急変扱いになる）
    if abs(after - before) <= 0.5:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["損失の急変"]}
