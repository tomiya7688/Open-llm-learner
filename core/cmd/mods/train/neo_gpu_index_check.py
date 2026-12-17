# 判断: GPU 番号は int の 0〜15 のみ有効とする。範囲外は例外にせず problems に理由を入れて返す。bool と int 以外は TypeError にする（True を 1 番として扱わないため）。
# 有効な番号の下限と上限（上限 15 は想定する GPU の最大数に合わせた値）
MIN_GPU_INDEX = 0
MAX_GPU_INDEX = 15


# {"責務": "GPU 番号が 0〜15 の範囲の整数かを検査する", "処理": "型を確認したうえで範囲を調べ、範囲外なら理由を problems に入れる", "引数": {"index": "GPU 番号（int）"}, "戻り値": "{\"ok\": bool, \"problems\": list} の辞書。ok が True の時 problems は空のリスト", "エラー": {"TypeError": "index が int でない場合（bool を含む）"}}
def check_gpu_index(index: int) -> dict:
    # 型を先に確認する（bool は int の一種だが、番号としては扱わない）
    if isinstance(index, bool) or not isinstance(index, int):
        raise TypeError("index は int で指定してください")
    problems = []
    # 範囲の両端は有効な番号に含める（0 と 15 はどちらも正しい番号）
    if index < MIN_GPU_INDEX or index > MAX_GPU_INDEX:
        problems.append(f"GPU 番号は {MIN_GPU_INDEX}〜{MAX_GPU_INDEX} の範囲で指定してください: {index}")
    # 範囲外は入力の誤りとして扱うため、例外ではなく検査結果で返す
    return {"ok": not problems, "problems": problems}
