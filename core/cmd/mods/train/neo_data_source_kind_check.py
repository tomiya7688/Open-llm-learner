# 判断: 純粋関数。副作用なし。
"""データの出どころ（種別）が許可された値か検査する。"""

# 許可された出どころ種別
_KINDS = ("manual", "import", "generated", "shared")


# {"責務":"データの出どころの種別を検査する","処理":"種別が str か確かめ、許可値に含まれるかを調べて結果と問題の一覧を返す","引数":"kind: str 検査する種別","戻り値":"dict ok（bool）と problems（str の list）を持つ辞書","エラー":"str 以外は TypeError。許可されない値は ValueError ではなく problems に入れる"}
def neo_data_source_kind_check(kind):
    if not isinstance(kind, str):
        raise TypeError("種別は str で指定してください")
    problems = []
    if kind not in _KINDS:
        problems.append(f"出どころ種別が不正です: {kind}")
    return {"ok": not problems, "problems": problems}
