# 判断: 使用量が予算以下なら ok とし、超えたら problems に「予算を超えた」を入れる。使用量は 0 以上、予算は 1 以上の int とし、範囲外は ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "使用量が予算に収まるかを判定する", "処理": "used が budget 以下なら ok を True にし、超えたら problems に「予算を超えた」を入れる", "引数": {"used": "使用量。0 以上の int", "budget": "予算。1 以上の int"}, "戻り値": "ok（bool）と problems（文字列の一覧）を持つ dict", "エラー": {"TypeError": "used または budget が int でない、または bool である", "ValueError": "used が負、または budget が 1 未満"}}
def neo_budget_check(used: int, budget: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(used, bool) or not isinstance(used, int):
        raise TypeError("used は int で指定してください")
    if isinstance(budget, bool) or not isinstance(budget, int):
        raise TypeError("budget は int で指定してください")
    # 値の範囲を確認する
    if used < 0:
        raise ValueError("used は 0 以上である必要があります")
    if budget < 1:
        raise ValueError("budget は 1 以上である必要があります")
    # 予算以下なら問題なし、超えたら問題を一件入れる
    if used <= budget:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["予算を超えた"]}
