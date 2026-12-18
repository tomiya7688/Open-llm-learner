# 判断: 割合の百分率は四捨五入（.5 は切り上げ）の整数にする。割合は有限な 0 以上の数だけ受け付け、合計が 1.0 から 1e-6 を超えて外れたら ValueError にする。型違い（bool を含む）は TypeError とする。
import math


# {"責務": "学習・検証・試験の割合を日本語の一行にする", "処理": "各割合を百分率の整数にし、「学習 N% / 検証 N% / 試験 N%」の形で返す。合計が 1.0 に近くなければ ValueError", "引数": {"train": "学習の割合。0 以上の有限な数", "valid": "検証の割合。0 以上の有限な数", "test": "試験の割合。0 以上の有限な数"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "いずれかの割合が数値でない（bool を含む）", "ValueError": "割合が負または有限でない、または合計が 1.0 から 1e-6 を超えて外れている"}}
def neo_dataset_split_text(train: float, valid: float, test: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    for name, value in (("train", train), ("valid", valid), ("test", test)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} は数値で指定してください")
    # 値の範囲を確認する
    for name, value in (("train", train), ("valid", valid), ("test", test)):
        if not math.isfinite(value):
            raise ValueError(f"{name} は有限な値である必要があります")
        if value < 0:
            raise ValueError(f"{name} は 0 以上である必要があります")
    # 合計が 1.0 に近いことを確認する
    if abs((train + valid + test) - 1.0) > 1e-6:
        raise ValueError("割合の合計は 1.0 である必要があります")
    # 百分率にして四捨五入する（組み込みの round は偶数丸めのため使わない）
    pct_train = math.floor(train * 100 + 0.5)
    pct_valid = math.floor(valid * 100 + 0.5)
    pct_test = math.floor(test * 100 + 0.5)
    return f"学習 {pct_train}% / 検証 {pct_valid}% / 試験 {pct_test}%"
