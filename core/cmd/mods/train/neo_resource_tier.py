# VRAM・RAM・GPU の有無から、実行の区分（cpu_only・gpu_low・gpu_mid・gpu_high）を決める純粋な関数。読み込みやファイル I/O はしない。標準ライブラリのみ。
# 判断: VRAM が 16 以上なら gpu_high、8 以上なら gpu_mid、0 より大きく 8 未満なら gpu_low とする
# 判断: VRAM が 0 の時は使える VRAM が無いとみなし、cpu_only にする（仕様の「正の値は gpu_low」に合わせる）
# 判断: RAM が 8 未満なら 1 段下げる。cpu_only はこれ以上下げず、そのまま cpu_only にする
# 判断: vram_gb と ram_gb は int または float（bool は不可）。NaN と無限大は ValueError にする
# 判断: has_gpu が False の時は、VRAM と RAM の値に関係なく cpu_only にする


# {"責務":{"classify_tier":"VRAM・RAM・GPU の有無から実行の区分の文字列を返す"},
#  "処理":["vram_gb と ram_gb が数値か確かめる","値が負、NaN、無限大でないか確かめる","has_gpu が bool か確かめる","has_gpu が False なら cpu_only を返す","VRAM から基本の区分を決める","RAM が 8 未満なら区分を 1 段下げる"],
#  "引数":{"vram_gb":"GPU の VRAM の量（GB）。0 以上","ram_gb":"システム RAM の量（GB）。0 以上","has_gpu":"GPU が使えるかどうか"},
#  "戻り値":{"tier":"\"cpu_only\"・\"gpu_low\"・\"gpu_mid\"・\"gpu_high\" のいずれか"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"vram_gb か ram_gb が数値でない（bool を含む）時、has_gpu が bool でない時","ValueError":"vram_gb か ram_gb が負、NaN、無限大の時"},
#  "補足":["区分の下げ方は gpu_high → gpu_mid → gpu_low → cpu_only の順"]}
def classify_tier(vram_gb: float, ram_gb: float, has_gpu: bool) -> str:
    # 型を確かめる（bool は数値として扱わない）
    if isinstance(vram_gb, bool) or not isinstance(vram_gb, (int, float)):
        raise TypeError("vram_gb は数値で指定してください")
    if isinstance(ram_gb, bool) or not isinstance(ram_gb, (int, float)):
        raise TypeError("ram_gb は数値で指定してください")
    if not isinstance(has_gpu, bool):
        raise TypeError("has_gpu は bool で指定してください")

    # 値を確かめる（NaN と無限大は比較が崩れるので止める）
    for name, value in (("vram_gb", vram_gb), ("ram_gb", ram_gb)):
        if value != value or value in (float("inf"), float("-inf")):
            raise ValueError(name + " は有限の数値で指定してください")
        if value < 0:
            raise ValueError(name + " は 0 以上で指定してください")

    # GPU が無い時は、RAM に関係なく cpu_only
    if not has_gpu:
        return "cpu_only"

    # VRAM から基本の区分を決める。0 は使える VRAM が無いとみなす
    if vram_gb >= 16:
        tier = "gpu_high"
    elif vram_gb >= 8:
        tier = "gpu_mid"
    elif vram_gb > 0:
        tier = "gpu_low"
    else:
        tier = "cpu_only"

    # RAM が 8 未満なら 1 段下げる
    if ram_gb < 8:
        downgrade = {"gpu_high": "gpu_mid", "gpu_mid": "gpu_low", "gpu_low": "cpu_only", "cpu_only": "cpu_only"}
        tier = downgrade[tier]

    return tier
