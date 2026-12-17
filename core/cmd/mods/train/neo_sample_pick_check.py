# 判断: 件数は 1 以上かつ母数以下を有効とする。範囲外は例外にせず problems に記録する。型違いだけは TypeError にする。


# {"責務": "抽出件数が母数の範囲に収まるかを検査する", "処理": "両引数の型を確認し、件数が 1 以上かつ母数以下なら ok にする。外れていれば problems に範囲外の理由を入れる", "引数": {"pick_count": "抽出件数（int）", "population": "母数（int）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "pick_count または population が int でない（bool を含む）"}}
def sample_pick_check(pick_count: int, population: int) -> dict:
    # 両引数の型を先に確認する（bool は int ではなく扱う）
    if isinstance(pick_count, bool) or not isinstance(pick_count, int):
        raise TypeError("pick_count は int で指定してください")
    if isinstance(population, bool) or not isinstance(population, int):
        raise TypeError("population は int で指定してください")
    # 件数は 1 以上かつ母数以下であることを確認する
    problems = []
    if not (1 <= pick_count <= population):
        problems.append("件数が範囲外")
    return {"ok": not problems, "problems": problems}
