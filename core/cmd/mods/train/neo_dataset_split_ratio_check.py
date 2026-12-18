# 判断: 純粋関数。副作用なし。割合が負または有限でない場合は仕様の problems ではなく ValueError とする（「合計が 1 でない」と報告すると誤解を招くため）。許容差は 1e-6 とする。
import math


# {"責務": "学習・検証・試験の割合の合計が 1.0 かを検査する", "処理": "3 つの割合をそれぞれ数値として確かめ、合計が 1.0 の ±1e-6 以内なら ok を返す。外れたら problems に「割合の合計が 1 でない」を入れて返す", "引数": {"train": "学習の割合。0 以上の有限な数", "valid": "検証の割合。0 以上の有限な数", "test": "試験の割合。0 以上の有限な数"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書", "エラー": {"TypeError": "いずれかが数値でない（bool を含む）", "ValueError": "いずれかが負または有限でない"}}
def neo_dataset_split_ratio_check(train: float, valid: float, test: float) -> dict:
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
    # 合計が 1.0 から許容差 1e-6 以内なら問題なし
    total = train + valid + test
    if abs(total - 1.0) <= 1e-6:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["割合の合計が 1 でない"]}
