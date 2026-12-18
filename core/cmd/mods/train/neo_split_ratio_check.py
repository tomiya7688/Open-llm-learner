# 判断: 割合が負または有限でない場合は ValueError、型違い（bool を含む）は TypeError とする。合計の判定結果は {"ok": ..., "problems": [...]} で返す。
import math


# {"責務": "学習・検証・評価の割合の合計が 1.0 になるかを判定する", "処理": "3 つの割合を足し、1.0 との差が 1e-6 以下なら ok、超えるなら理由を problems に入れて返す", "引数": {"train": "学習の割合。0 以上の有限な数", "valid": "検証の割合。0 以上の有限な数", "test": "評価の割合。0 以上の有限な数"}, "戻り値": "{\"ok\": 合計が 1.0 ±1e-6 なら True, \"problems\": 問題の一覧}", "エラー": {"TypeError": "引数が数値でない（bool を含む）", "ValueError": "割合が負または有限でない"}}
def neo_split_ratio_check(train: float, valid: float, test: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    for name, value in (("train", train), ("valid", valid), ("test", test)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} は数値で指定してください")
    # 値の範囲を確認する
    for name, value in (("train", train), ("valid", valid), ("test", test)):
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError(f"{name} は有限な値である必要があります")
        if value < 0:
            raise ValueError(f"{name} は 0 以上である必要があります")
    # 合計が 1.0 からずれていないかを確認する
    total = train + valid + test
    if abs(total - 1.0) <= 1e-6:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": [f"割合の合計 {total:.6f} が 1.0 ±1e-6 の範囲外です"]}
