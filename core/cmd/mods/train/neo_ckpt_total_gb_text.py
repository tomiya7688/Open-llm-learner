# 判断: 合計は浮動小数の誤差を避けるため math.fsum で足し、小数第 1 位の四捨五入は .5 を切り上げる（組み込みの round は偶数丸めのため使わない）。
import math
from decimal import Decimal, ROUND_HALF_UP


# {"責務": "チェックポイントのサイズ一覧の合計を「合計 X.X GB」の表示文字列にする", "処理": "各要素の型と範囲を確認し、math.fsum で合計してから小数第 1 位を .5 切り上げで丸める。空の一覧は合計 0.0 とする", "引数": {"sizes": "各チェックポイントのサイズ（GB）の list。要素は 0 以上の有限な int または float（bool は不可）"}, "戻り値": "例 「合計 3.8 GB」の形式の文字列", "エラー": {"TypeError": "sizes が list でない、または要素が数値でない、または bool", "ValueError": "要素が負、または有限でない"}}
def neo_ckpt_total_gb_text(sizes: list[float]) -> str:
    # 一覧そのものが list であることを確認する
    if not isinstance(sizes, list):
        raise TypeError("sizes は list で指定してください")
    # 要素ごとに型と値の範囲を確認する
    for size in sizes:
        if isinstance(size, bool) or not isinstance(size, (int, float)):
            raise TypeError("sizes の要素は数値で指定してください")
        if isinstance(size, float) and not math.isfinite(size):
            raise ValueError("sizes の要素は有限な値である必要があります")
        if size < 0:
            raise ValueError("sizes の要素は 0 以上である必要があります")
    # 空の一覧は合計 0.0 として扱う
    if not sizes:
        return "合計 0.0 GB"
    # 誤差を抑えて合計し、小数第 1 位を .5 切り上げで丸める
    total = math.fsum(sizes)
    rounded = Decimal(repr(total)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return f"合計 {rounded} GB"
