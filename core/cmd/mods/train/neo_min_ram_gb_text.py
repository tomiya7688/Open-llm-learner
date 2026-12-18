# 判断: 必要 RAM は params×bits÷8÷1000（GB）を整数演算で求め、小数 1 桁の四捨五入は .5 を切り上げる。浮動小数の誤差を避けるため float は使わない。型違い（bool を含む）は TypeError、範囲外は ValueError とする。


# {"責務": "パラメータ数とビット数から必要 RAM の目安を日本語の一行にする", "処理": "params_m×bits÷8÷1000 GB を整数演算で小数 1 桁に四捨五入し、「必要 RAM 約 N.N GB」の形で返す", "引数": {"params_m": "パラメータ数（百万単位）。1 以上の int", "bits": "ビット数。4・8・16 のいずれかの int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "params_m または bits が int でない（bool を含む）", "ValueError": "params_m が 1 未満、または bits が 4・8・16 以外"}}
def neo_min_ram_gb_text(params_m: int, bits: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(params_m, bool) or not isinstance(params_m, int):
        raise TypeError("params_m は int で指定してください")
    if isinstance(bits, bool) or not isinstance(bits, int):
        raise TypeError("bits は int で指定してください")
    # 値の範囲を確認する
    if params_m < 1:
        raise ValueError("params_m は 1 以上である必要があります")
    if bits not in (4, 8, 16):
        raise ValueError("bits は 4・8・16 のいずれかである必要があります")
    # GB の 10 倍（小数 1 桁の整数）を 2×params_m×bits÷1600 の切り上げ相当で求める
    tenths = (2 * params_m * bits + 800) // 1600
    return f"必要 RAM 約 {tenths // 10}.{tenths % 10} GB"
