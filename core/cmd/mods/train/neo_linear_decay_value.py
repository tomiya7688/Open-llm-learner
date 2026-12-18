# 判断: 線形減衰の値は base×(1−min(step,total)/total) を小数 6 桁に丸める。step が total を超えた分は total に揃え、値は 0 で止める。


import math


# {"責務": "線形減衰の学習率などの値を求める", "処理": "step を total で頭打ちにし、base×(1−step/total) を小数 6 桁に丸めて返す", "引数": {"base": "初期値。0 より大きい有限な数", "step": "現在のステップ番号。0 以上の int", "total": "減衰の総ステップ数。1 以上の int"}, "戻り値": "減衰後の値（float、小数 6 桁）", "エラー": {"TypeError": "base が数値でない、または step・total が int でない（bool を含む）", "ValueError": "base が 0 以下または有限でない、step が負、または total が 1 未満"}}
def neo_linear_decay_value(base: float, step: int, total: int) -> float:
    # 型を先に確認する（bool は数値・整数として扱わない）
    if isinstance(base, bool) or not isinstance(base, (int, float)):
        raise TypeError("base は数値で指定してください")
    if isinstance(step, bool) or not isinstance(step, int):
        raise TypeError("step は int で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(base) or base <= 0:
        raise ValueError("base は 0 より大きい有限な値である必要があります")
    if step < 0:
        raise ValueError("step は 0 以上である必要があります")
    if total < 1:
        raise ValueError("total は 1 以上である必要があります")
    # step が total を超えても減衰は 0 で止まる
    progressed = min(step, total)
    value = base * (1 - progressed / total)
    return round(value, 6)
