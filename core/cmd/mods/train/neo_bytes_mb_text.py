# 判断: MB への換算は float を使わず Decimal で行い、小数 1 桁の四捨五入は .5 を切り上げる（ROUND_HALF_UP）。
from decimal import Decimal, ROUND_HALF_UP


# {"責務": "バイト数を「N.N MB」の一行にする", "処理": "バイト数の型と範囲を確認し、1024 × 1024 で割って小数 1 桁に四捨五入した文字列にする", "引数": {"n_bytes": "バイト数。0 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "n_bytes が int でない、または bool である", "ValueError": "n_bytes が負である"}}
def neo_bytes_mb_text(n_bytes: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(n_bytes, bool) or not isinstance(n_bytes, int):
        raise TypeError("n_bytes は int で指定してください")
    # 負のバイト数は表示できないので拒否する
    if n_bytes < 0:
        raise ValueError("n_bytes は 0 以上である必要があります")
    # 1 MB = 1024 × 1024 バイトとして Decimal で割り、小数 1 桁に丸める
    mb = Decimal(n_bytes) / Decimal(1024 * 1024)
    rounded = mb.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return f"{rounded} MB"
