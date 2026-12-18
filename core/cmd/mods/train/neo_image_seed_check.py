# 判断: シードの範囲外は例外にせず problems で返す（仕様どおり）。型違い（bool を含む）だけ TypeError とする。


# {"責務": "画像生成のシードが許容範囲内かを確認する", "処理": "seed が 0〜2147483647 なら ok、範囲外なら problems に「シードの範囲外」を入れる", "引数": {"seed": "シード値。int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "seed が int でない（bool を含む）"}}
def neo_image_seed_check(seed: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed は int で指定してください")
    # 許容範囲を確認する
    if 0 <= seed <= 2147483647:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["シードの範囲外"]}
