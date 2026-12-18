# 判断: 差は絶対値で測る。学習損失の 0.2 倍以下なら「過学習なし」、超えたら「過学習の疑い」とする。学習損失と検証損失は 0 以上の有限な数に限る。
import math


# {"責務": "学習損失と検証損失の差から過学習の有無を日本語のラベルにする", "処理": "差の絶対値を求め、学習損失の 0.2 倍以下なら「過学習なし」、超えるなら「過学習の疑い」を返す", "引数": {"train_loss": "学習損失。0 以上の有限な数", "val_loss": "検証損失。0 以上の有限な数"}, "戻り値": "「過学習なし」または「過学習の疑い」", "エラー": {"TypeError": "train_loss または val_loss が数値でない（bool を含む）", "ValueError": "train_loss または val_loss が負または有限でない"}}
def neo_val_loss_gap_label(train_loss: float, val_loss: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(train_loss, bool) or not isinstance(train_loss, (int, float)):
        raise TypeError("train_loss は数値で指定してください")
    if isinstance(val_loss, bool) or not isinstance(val_loss, (int, float)):
        raise TypeError("val_loss は数値で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(train_loss) or train_loss < 0:
        raise ValueError("train_loss は 0 以上の有限な値である必要があります")
    if not math.isfinite(val_loss) or val_loss < 0:
        raise ValueError("val_loss は 0 以上の有限な値である必要があります")
    # 差が学習損失の 0.2 倍以下かどうかで判定する
    gap = abs(val_loss - train_loss)
    if gap <= 0.2 * train_loss:
        return "過学習なし"
    return "過学習の疑い"
