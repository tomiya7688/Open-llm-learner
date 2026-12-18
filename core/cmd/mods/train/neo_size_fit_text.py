# 判断: 境界値（サイズと空き容量が等しい）は「入る」とする。負または有限でない値は ValueError、型違い（bool を含む）は TypeError とする。
import math


# {"責務": "モデルのサイズが空き容量に入るかを「入る」「入らない」で返す", "処理": "size_gb が free_gb 以下なら「入る」、超えたら「入らない」を返す", "引数": {"size_gb": "モデルのサイズ（GB）。0 以上の有限な数", "free_gb": "空き容量（GB）。0 以上の有限な数"}, "戻り値": "「入る」または「入らない」", "エラー": {"TypeError": "size_gb または free_gb が数値でない（bool を含む）", "ValueError": "size_gb または free_gb が負または有限でない"}}
def neo_size_fit_text(size_gb: float, free_gb: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(size_gb, bool) or not isinstance(size_gb, (int, float)):
        raise TypeError("size_gb は数値で指定してください")
    if isinstance(free_gb, bool) or not isinstance(free_gb, (int, float)):
        raise TypeError("free_gb は数値で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(size_gb) or size_gb < 0:
        raise ValueError("size_gb は 0 以上の有限な値である必要があります")
    if not math.isfinite(free_gb) or free_gb < 0:
        raise ValueError("free_gb は 0 以上の有限な値である必要があります")
    # 空き容量以下なら入る
    if size_gb <= free_gb:
        return "入る"
    return "入らない"
