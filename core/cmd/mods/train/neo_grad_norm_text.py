# 判断: 表示は小数第3位の四捨五入（Python の書式指定）に任せる。負と有限でない値は ValueError、型違い（bool を含む）は TypeError とする。
import math


# {"責務": "勾配ノルムを表示用の一行にする", "処理": "norm を小数第3位で整形し「勾配 0.123」の形で返す", "引数": {"norm": "勾配ノルム。0 以上の有限な float"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "norm が数値でない（bool を含む）", "ValueError": "norm が負または有限でない"}}
def grad_norm_line(norm: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(norm, bool) or not isinstance(norm, (int, float)):
        raise TypeError("norm は数値で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(norm) or norm < 0:
        raise ValueError("norm は 0 以上の有限な値である必要があります")
    return f"勾配 {norm:.3f}"
