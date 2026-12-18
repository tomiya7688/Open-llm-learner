# 判断: 純粋関数。副作用なし。
# 補足: 学習・検証・試験の割合の合計が 1.0 から 1e-6 以内なら ok とする。割合は数値（bool を除く）で、負や有限でない値は ValueError とする。

import math

# 合計が 1.0 とみなせる誤差の上限
_TOLERANCE = 1e-6


# {"責務":"学習・検証・試験の割合の合計が 1.0 かを検査する","処理":"三つの型と範囲を確かめ、合計が 1.0 から 1e-6 以内なら ok、違えば割合の合計の問題を入れて返す","引数":{"train":"学習の割合。0 以上の数値（bool 不可）","valid":"検証の割合。0 以上の数値（bool 不可）","test":"試験の割合。0 以上の数値（bool 不可）"},"戻り値":{"ok":"合計が 1.0 なら true","problems":"違う時だけ「割合の合計が 1 ではない」を入れた list"},"エラー":"数値でない（bool を含む）時は TypeError、負・非有限の時は ValueError"}
def neo_data_split_check(train: float, valid: float, test: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    for name, value in (("train", train), ("valid", valid), ("test", test)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} は数値で指定してください")
    # 負や無限大、NaN は割合として扱わない
    for name, value in (("train", train), ("valid", valid), ("test", test)):
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"{name} は 0 以上の有限な数で指定してください")

    # 合計と 1.0 の差が許容誤差以内なら ok
    total = train + valid + test
    if abs(total - 1.0) <= _TOLERANCE:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["割合の合計が 1 ではない"]}
