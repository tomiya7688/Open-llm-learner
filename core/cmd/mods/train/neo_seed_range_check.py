# 判断: 範囲外の種別は例外にせず problems に理由を入れて返す。範囲は 32 ビット符号なし整数の 0 から 4294967295 までとする。
# {"責務": "乱数の種が 32 ビット符号なし整数の範囲にあるか確認する", "処理": "seed の型を確認し、0 以上 4294967295 以下なら ok、範囲外なら problems に理由を入れて返す", "引数": {"seed": "乱数の種。int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "seed が int でない（bool を含む）"}}
def neo_seed_range_check(seed: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed は int で指定してください")
    # 範囲外なら理由を記録する
    problems: list[str] = []
    if seed < 0 or seed > 4294967295:
        problems.append(f"乱数の種 {seed} は 0 以上 4294967295 以下である必要があります")
    return {"ok": not problems, "problems": problems}
