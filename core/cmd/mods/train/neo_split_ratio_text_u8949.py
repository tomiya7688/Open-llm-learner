# 判断: 純粋関数。副作用なし。学習と検証はそれぞれ独立に整数の百分率へ四捨五入する（合計は 100 にならない場合がある）。合計が 1.0 に近いとみなす許容差は 1e-6 とする。
import math


# {"責務": "学習と検証の分割比を日本語の表示文字列にする", "処理": "合計が 1.0 に近いことを確かめ、それぞれを整数の百分率に四捨五入して「学習 N% / 検証 N%」の形で返す", "引数": {"train": "学習の比率（float または int）。0 以上の有限な値", "valid": "検証の比率（float または int）。0 以上の有限な値"}, "戻り値": "「学習 N% / 検証 N%」の形の文字列", "エラー": {"TypeError": "train または valid が数値でない（bool を含む）", "ValueError": "どちらかが有限でない、または負、または合計が 1.0 から外れている"}}
def neo_split_ratio_text_u8949(train: float, valid: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(train, bool) or not isinstance(train, (int, float)):
        raise TypeError("train は数値で指定してください")
    if isinstance(valid, bool) or not isinstance(valid, (int, float)):
        raise TypeError("valid は数値で指定してください")
    # 値の範囲を確認する
    if isinstance(train, float) and not math.isfinite(train):
        raise ValueError("train は有限な値である必要があります")
    if isinstance(valid, float) and not math.isfinite(valid):
        raise ValueError("valid は有限な値である必要があります")
    if train < 0 or valid < 0:
        raise ValueError("train と valid は 0 以上である必要があります")
    # 合計が 1.0 に近いことを確認する（許容差 1e-6）
    if abs(train + valid - 1.0) > 1e-6:
        raise ValueError("train と valid の合計は 1.0 である必要があります")
    # 各値を百分率にして、.5 を切り上げて整数にする
    train_pct = math.floor(train * 100 + 0.5)
    valid_pct = math.floor(valid * 100 + 0.5)
    return f"学習 {train_pct}% / 検証 {valid_pct}%"
