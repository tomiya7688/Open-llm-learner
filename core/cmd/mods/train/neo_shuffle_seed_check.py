# 判断: 純粋関数。副作用なし。範囲外は ValueError ではなく problems に理由を入れて返す（仕様どおり）。


# {"責務": "並び替えのシードが許容範囲内かを確認する", "処理": "シードが 0 以上 2147483647 以下なら ok、範囲外なら problems に「シードの範囲外」を入れて返す", "引数": {"seed": "並び替えのシード（int）"}, "戻り値": "{\"ok\": bool, \"problems\": [str] の辞書}", "エラー": {"TypeError": "seed が int でない（bool を含む）"}}
def neo_shuffle_seed_check(seed: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed は int で指定してください")
    # 範囲内なら問題なし、範囲外なら理由を一つ入れる
    if 0 <= seed <= 2147483647:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["シードの範囲外"]}
