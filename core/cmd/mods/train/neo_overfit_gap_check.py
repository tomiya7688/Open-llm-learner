# 判断: 過学習の判定は検証損失から学習損失を引いた差で行い、差が 0.5 以上なら問題とする。差の計算は Decimal で行い、誤差で境界を外さないようにする。
import math
from decimal import Decimal


# {"責務": "学習損失と検証損失の差から過学習の疑いを判定する", "処理": "両引数の型と有限性を確認し、検証損失から学習損失を引いた差が 0.5 以上なら problems に「過学習の疑い」を入れる", "引数": {"train_loss": "学習損失。有限な数（int または float、bool は不可）", "val_loss": "検証損失。有限な数（int または float、bool は不可）"}, "戻り値": "{\"ok\": 問題がなければ True, \"problems\": 問題の文字列のリスト}", "エラー": {"TypeError": "どちらかが数値でない（bool を含む）", "ValueError": "どちらかが有限でない（NaN や無限大）"}}
def neo_overfit_gap_check(train_loss: float, val_loss: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(train_loss, bool) or not isinstance(train_loss, (int, float)):
        raise TypeError("train_loss は数値で指定してください")
    if isinstance(val_loss, bool) or not isinstance(val_loss, (int, float)):
        raise TypeError("val_loss は数値で指定してください")
    # 有限でない値は差を判定できないので拒否する
    if not math.isfinite(float(train_loss)) or not math.isfinite(float(val_loss)):
        raise ValueError("損失は有限な値である必要があります")
    # 検証損失から学習損失を引いた差を Decimal で求める
    gap = Decimal(repr(float(val_loss))) - Decimal(repr(float(train_loss)))
    problems = []
    # 差が 0.5 以上なら過学習の疑いとする
    if gap >= Decimal("0.5"):
        problems.append("過学習の疑い")
    return {"ok": not problems, "problems": problems}
