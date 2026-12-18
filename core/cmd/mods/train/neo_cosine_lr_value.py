# 判断: 学習率はコサイン減衰で求め、小数 6 桁に丸める。step は total で頭打ちにする。型違い（bool を含む）は TypeError、範囲外は ValueError とする。
import math


# {"責務": "コサイン減衰の学習率を求める", "処理": "進み具合 min(step, total)/total の cos で 0.5×base×(1+cos(π×進み具合)) を計算し、小数 6 桁に丸めて返す", "引数": {"base": "基準学習率。0 より大きい float（int も可、bool は不可）", "step": "現在のステップ数。0 以上の int（bool は不可）", "total": "全体のステップ数。1 以上の int（bool は不可）"}, "戻り値": "小数 6 桁に丸めた学習率（float）", "エラー": {"TypeError": "引数の型が違う、または bool", "ValueError": "base が 0 以下または有限でない、step が負、total が 1 未満"}}
def neo_cosine_lr_value(base: float, step: int, total: int) -> float:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(base, bool) or not isinstance(base, (int, float)):
        raise TypeError("base は数値で指定してください")
    if isinstance(step, bool) or not isinstance(step, int):
        raise TypeError("step は int で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(base):
        raise ValueError("base は有限な値である必要があります")
    if base <= 0:
        raise ValueError("base は 0 より大きい必要があります")
    if step < 0:
        raise ValueError("step は 0 以上である必要があります")
    if total < 1:
        raise ValueError("total は 1 以上である必要があります")
    # step が total を超えた場合は total で頭打ちにする
    progress = min(step, total) / total
    # コサインで 基準学習率 から 0 へ滑らかに減衰させる
    value = 0.5 * base * (1 + math.cos(math.pi * progress))
    return round(value, 6)
