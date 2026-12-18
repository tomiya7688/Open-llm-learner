# 判断: 空き容量と必要量は同じ単位の数値として比べる。判定は True（ok）か False（不足）の bool で返し、NaN と無限大は比較できないため ValueError にする。
import math


# {"責務": "保存に必要な容量が空き容量に収まるかを判定する", "処理": "空き容量が必要量以上なら True、不足なら False を返す", "引数": {"free": "空き容量。0 以上の有限な数（bool は不可）", "need": "必要量。0 以上の有限な数（bool は不可）"}, "戻り値": "空き容量が必要量以上なら True、そうでなければ False", "エラー": {"TypeError": "free または need が数値でない、または bool", "ValueError": "free または need が負、または有限でない"}}
def neo_storage_free_check(free: float, need: float) -> bool:
    # 2 つの引数の型を先に確認する（bool は数値として扱わない）
    for name, value in (("free", free), ("need", need)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} は数値で指定してください")
    # 値の範囲を確認する（比較できない NaN と無限大は拒否する）
    for name, value in (("free", free), ("need", need)):
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError(f"{name} は有限な値である必要があります")
        if value < 0:
            raise ValueError(f"{name} は 0 以上である必要があります")
    # 空き容量が必要量以上かどうかを返す
    return free >= need
