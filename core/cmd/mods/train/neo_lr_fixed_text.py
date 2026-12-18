# 判断: 学習率は小数 6 桁で表示する。0 以下・非有限は ValueError、型違い（bool を含む）は TypeError とする。
import math


# {"責務": "学習率を小数 6 桁の日本語の一行にする", "処理": "lr が正の有限な数であることを確かめ、「学習率 0.000100」の形に整形する", "引数": {"lr": "学習率。0 より大きい float（int も可、bool は不可）"}, "戻り値": "「学習率 X.XXXXXX」の形の文字列", "エラー": {"TypeError": "lr が数値でない、または bool", "ValueError": "lr が 0 以下、または有限でない"}}
def neo_lr_fixed_text(lr: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(lr, bool) or not isinstance(lr, (int, float)):
        raise TypeError("lr は数値で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(lr):
        raise ValueError("lr は有限な値である必要があります")
    if lr <= 0:
        raise ValueError("lr は 0 より大きい必要があります")
    # 小数 6 桁で整形する
    return f"学習率 {lr:.6f}"
